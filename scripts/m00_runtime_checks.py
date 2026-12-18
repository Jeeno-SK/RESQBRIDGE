"""Acceptance checks for locally provisioned, synthetic-only M00 Compose projects."""

import argparse
import json
import subprocess
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

ENVIRONMENTS = ("development", "test", "demonstration", "simulation")
PORTS = {"test": 5173, "development": 5174, "demonstration": 5175, "simulation": 5176}


def docker(*args, check=True):
    return subprocess.run(
        ["docker", *args], check=check, capture_output=True, text=True, timeout=125
    )


def compose(env, *args, check=True):
    result = docker("compose", "--env-file", f".venv/m00-{env}.env", *args, check=False)
    if check and result.returncode:
        raise RuntimeError(f"{env} command {args[0]} failed: {result.stderr[-1800:]}")
    return result


def health(port, name="ready", expected=200):
    for _ in range(20):
        try:
            with urlopen(f"http://127.0.0.1:{port}/api/v1/health/{name}/", timeout=2) as response:
                if response.status == expected:
                    return json.load(response)
        except HTTPError as error:
            if error.code == expected:
                return json.load(error)
        except OSError:
            pass
        time.sleep(1)
    raise AssertionError(f"{name} did not return {expected} on {port}")


def sentinel(env):
    query = """
SELECT current_database(), count(*),
       md5(coalesce(string_agg(id::text, ',' ORDER BY id), ''))
FROM outbox_events;
"""
    return compose(env, "exec", "-T", "db", "sh", "-ec",
                   'psql -X -Atq -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "$1"',
                   "m00", query).stdout.strip()


def exercise(skip_start=False):
    if not skip_start:
        for env in ENVIRONMENTS:
            compose(env, "up", "-d", "--no-build", "--wait", "--wait-timeout", "90")
    for port in PORTS.values():
        assert health(port) == {"status": "ok"}
    before = {env: sentinel(env) for env in ENVIRONMENTS}
    assert len({rec.split("|")[0] for rec in before.values()}) == 4
    print("PASS: four separately provisioned database identities and frontend/API readiness")

    for name, value in (("RESQ_DB_NAME", "resq_demo"), ("RESQ_DELIVERY_MODE", "real")):
        result = compose("test", "run", "--rm", "--no-deps", "-e", f"{name}={value}",
                         "api", ".venv/bin/python", "manage.py", "check", check=False)
        assert result.returncode and "settings are unsafe" in result.stderr, result.stderr
    network = json.loads(docker("network", "inspect", "resqbridge-test_isolated").stdout)[0]
    assert network["Internal"]
    demo_container = compose("demonstration", "ps", "-q", "db").stdout.strip()
    demo = json.loads(docker("inspect", demo_container).stdout)[0]
    addr = demo["NetworkSettings"]["Networks"]["resqbridge-demonstration_isolated"]["IPAddress"]
    probe = """
import socket, sys
try:
    socket.create_connection((sys.argv[1], 5432), 2).close()
except OSError:
    print("Cross-environment sentinel unreachable")
else:
    raise SystemExit("Unexpected cross-environment connection")
"""
    print(compose("test", "exec", "-T", "api", ".venv/bin/python", "-c", probe, addr).stdout.strip())
    print("PASS: unsafe settings fail closed and Docker denies cross-environment egress")

    restart = False
    try:
        compose("test", "stop", "db")
        restart = True
        assert health(PORTS["test"], "live") == {"status": "ok"}
        error = health(PORTS["test"], "ready", 503)
        assert error["code"] == "dependency_unavailable" and error["retryable"]
    finally:
        if restart:
            compose("test", "start", "db")
    assert health(PORTS["test"]) == {"status": "ok"}
    print("PASS: dependency failure preserves liveness, readiness returns 503, restart recovers")
    restore_script = r"""
[ "$POSTGRES_DB" = resq_test ]
sandbox="resq_test_restore_$$"
dump=$(mktemp)
seed=$(psql -X -Atq -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "
INSERT INTO outbox_events
(id, created_at, event_type, schema_version, aggregate_type, aggregate_id, correlation_id, payload, required_consumers, attempts, state, version)
VALUES (gen_random_uuid(), now(), 'SyntheticBackupFixture', 1, 'fixture', gen_random_uuid(),
        gen_random_uuid(), '{}', '[]', 0, 'pending', 1) RETURNING id")
cleanup() {
    dropdb --if-exists -U "$POSTGRES_USER" "$sandbox" >/dev/null 2>&1 || true
    psql -X -q -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c       "DELETE FROM outbox_events WHERE id = '$seed'" >/dev/null
    rm -f -- "$dump"
}
trap cleanup EXIT
pg_dump -Fc -U "$POSTGRES_USER" --no-acl --no-owner     -t outbox_events -t consumer_receipts -f "$dump" "$POSTGRES_DB"
createdb -T template0 -U "$POSTGRES_USER" "$sandbox"
psql -X -Atq -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
    -c "SELECT pg_get_functiondef('public.outbox_lock_consumer_obligations()'::regprocedure)" \
    | psql -X -q -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$sandbox"
pg_restore -e -U "$POSTGRES_USER" -d "$sandbox" "$dump"
query="SELECT count(*), md5(coalesce(string_agg(id::text || payload::text || required_consumers::text, ',' ORDER BY id), '')) FROM outbox_events"
source=$(psql -X -Atq -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "$query")
clone=$(psql -X -Atq -U "$POSTGRES_USER" -d "$sandbox" -c "$query")
[ "$source" = "$clone" ]
printf 'PASS: isolated synthetic restore counts/checksum match %s\n' "$clone"
"""
    print(compose("test", "exec", "-T", "db", "sh", "-ec", restore_script).stdout.strip())
    assert {env: sentinel(env) for env in ENVIRONMENTS} == before
    print("PASS: source cleanup and all other environment sentinels unchanged")

    good_api = compose("test", "ps", "-q", "api").stdout.strip()
    good_image = docker("inspect", "--format", "{{.Image}}", good_api).stdout.strip()
    override = Path(".venv/m00-invalid-release.yaml")
    with override.open("x", encoding="utf-8") as output:
        output.write("services:\n  api:\n    environment:\n      RESQ_DELIVERY_MODE: real\n")
    try:
        candidate = docker(
            "compose", "--env-file", ".venv/m00-test.env",
            "-f", "compose.yaml", "-f", str(override),
            "up", "-d", "--no-build", "--no-deps", "--force-recreate", "api",
            check=False,
        )
        bad_api = compose("test", "ps", "-aq", "api").stdout.strip()
        assert bad_api and bad_api != good_api, candidate.stderr
        assert docker("wait", bad_api).stdout.strip() != "0"
        assert "settings are unsafe" in compose("test", "logs", "--no-color", "api").stdout
    finally:
        override.unlink()
        compose("test", "up", "-d", "--no-build", "--no-deps", "--force-recreate", "api")
    assert health(PORTS["test"]) == {"status": "ok"}
    recovered = compose("test", "ps", "-q", "api").stdout.strip()
    assert docker("inspect", "--format", "{{.Image}}", recovered).stdout.strip() == good_image
    assert {env: sentinel(env) for env in ENVIRONMENTS} == before
    print("PASS: rejected unsafe release and restored known-good API image and data")



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-start", action="store_true")
    exercise(parser.parse_args().skip_start)
