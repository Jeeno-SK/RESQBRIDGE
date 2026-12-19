# Stage 3 local release

The `stage3` profile enables M00-M05, M07-M10, M12, M13 and M16. It runs the accepted MVP migrations followed by the additive M05, M08, M09 and M10 migrations. Compose passes the same profile to the migration job, the API and the mock communications worker, and builds the frontend with the same value. Delivery records continue to require actual consumer receipts. M15 remains deferred.

## Start in PowerShell

Use Docker Desktop in Linux-container mode and install mkcert. Run from the repository root. Use synthetic fixtures exclusively. If the port or subnets below are already allocated, choose unused values and keep the trusted proxy setting aligned with the web container address.

```powershell
$local = '.venv/stage3'
New-Item -ItemType Directory -Force $local | Out-Null
if (!(Test-Path "$local/demo.env")) {
    @(
        'RESQ_ENV=test'
        'RESQ_DB_NAME=resq_test'
        'RESQ_SYNTHETIC_ONLY=1'
        'RESQ_DELIVERY_MODE=mock'
        'RESQ_RELEASE_PROFILE=stage3'
        'RESQ_GUIDANCE_PUBLISHER_CODE=stage3-demo'
        'RESQ_WEB_PORT=5348'
        foreach ($key in 'SECRET_KEY','BOOTSTRAP_PASSWORD','MIGRATION_PASSWORD','RUNTIME_PASSWORD') {
            "RESQ_$key=$([guid]::NewGuid().ToString('N'))$([guid]::NewGuid().ToString('N'))"
        }
    ) | Set-Content -Encoding ascii "$local/demo.env"
}
mkcert -install
if (!(Test-Path "$local/cert.pem") -and !(Test-Path "$local/key.pem")) {
    mkcert -cert-file "$local/cert.pem" -key-file "$local/key.pem" 127.0.0.1 localhost
}
if (!(Test-Path "$local/https.yaml")) {
@'
services:
  api:
    image: resqbridge-stage3-backend:local
    environment:
      RESQ_TRUSTED_PROXIES: 10.246.151.20
  migrate:
    image: resqbridge-stage3-backend:local
  communications:
    image: resqbridge-stage3-backend:local
  web:
    image: resqbridge-stage3-frontend:local
    environment:
      RESQ_WEB_TLS_CERT: /tls/cert.pem
      RESQ_WEB_TLS_KEY: /tls/key.pem
      NODE_EXTRA_CA_CERTS: /tls/rootCA.pem
    volumes:
      - ./.venv/stage3:/tls:ro
    networks:
      isolated:
        ipv4_address: 10.246.151.20
      ingress: {}
    healthcheck:
      test: ["CMD", "node", "-e", "fetch('https://127.0.0.1:4173/api/v1/health/ready/').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"]
networks:
  isolated:
    ipam:
      config:
        - subnet: 10.246.151.0/24
  ingress:
    ipam:
      config:
        - subnet: 10.246.152.0/24
'@ | Set-Content -Encoding ascii "$local/https.yaml"
}
if (!(Test-Path "$local/rootCA.pem")) {
    Copy-Item (Join-Path (mkcert -CAROOT) 'rootCA.pem') "$local/rootCA.pem"
}
$stage3 = @('compose','-p','resq-stage3-demo','--env-file',"$local/demo.env",'-f','compose.yaml','-f',"$local/https.yaml",'--profile','communications')
docker @stage3 up --build -d --wait
docker @stage3 ps -a
```

Open [RESQBRIDGE over HTTPS](https://127.0.0.1:5348/).

## Provision demo accounts

Set a local password interactively. The command creates accounts and assigns roles only in the synthetic demo organization. Reruns preserve existing account passwords.

```powershell
$env:RESQ_STAGE3_DEMO_PASSWORD = (Get-Credential -UserName 'stage3-demo' -Message 'Choose a synthetic demo password').GetNetworkCredential().Password
try {
@'
import os
from apps.identity.models import Membership, Organization, User
org, _ = Organization.objects.get_or_create(
    code="stage3-demo", defaults={"display_name": "Synthetic Stage 3", "intake": True}
)
for role in ("admin", "auditor", "dispatcher", "reporter", "responder"):
    user, created = User.objects.get_or_create(login=f"stage3-{role}")
    if created:
        user.set_password(os.environ["RESQ_STAGE3_DEMO_PASSWORD"])
        user.save(update_fields=["password"])
    membership, _ = Membership.objects.get_or_create(
        org=org, user=user, role=role, defaults={"state": "active"}
    )
    if role == "responder":
        print(f"Responder membership ID {membership.pk}")
'@ | docker @stage3 run --rm -T --no-deps -e RESQ_STAGE3_DEMO_PASSWORD migrate .venv/bin/python manage.py shell
} finally {
    Remove-Item Env:RESQ_STAGE3_DEMO_PASSWORD
}
```

1. Submit a synthetic witness report. Warm the page online, go offline, queue a nearby report, reload, then reconnect. Check for server confirmation.
2. As `stage3-dispatcher`, review location evidence, create or open an incident, and reconcile duplicate reports. In **Dispatch**, record and review a hazard and maintain two separate synthetic victim records.
3. As `stage3-admin`, open **Message & assignment access**, save and approve a synthetic guidance version, then publish it. Open **First-response guidance** to verify the public version.
4. Review a dispatcher decision, send a simulated message, and reserve a synthetic resource using the responder membership. In another session, use `stage3-responder` to accept, start and complete the assignment. Confirm that incident closure is blocked while the assignment is open, then close it.

```powershell
docker @stage3 stop
docker @stage3 up -d --wait
```
