"""Create ignored, local-only M00 credentials without printing secret values."""

from pathlib import Path
from secrets import token_urlsafe

ROOT = Path(".venv")
ENVIRONMENTS = {
    "test": ("resq_test", 5173),
    "development": ("resq_dev", 5174),
    "demonstration": ("resq_demo", 5175),
    "simulation": ("resq_sim", 5176),
}
SECRETS = (
    "RESQ_SECRET_KEY",
    "RESQ_BOOTSTRAP_PASSWORD",
    "RESQ_MIGRATION_PASSWORD",
    "RESQ_RUNTIME_PASSWORD",
)


def main():
    ROOT.mkdir(exist_ok=True)
    for env, (database, port) in ENVIRONMENTS.items():
        path = ROOT / f"m00-{env}.env"
        try:
            with path.open("x", encoding="ascii") as output:
                output.write(
                    f"RESQ_ENV={env}\nRESQ_DB_NAME={database}\n"
                    "RESQ_DELIVERY_MODE=mock\nRESQ_SYNTHETIC_ONLY=1\n"
                    f"RESQ_WEB_PORT={port}\n"
                )
                for key in SECRETS:
                    output.write(f"{key}={token_urlsafe(36)}\n")
        except FileExistsError:
            print(f"{path} already exists")
        else:
            print(f"Created {path}")


if __name__ == "__main__":
    main()
