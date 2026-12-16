#!/bin/sh
set -eu
[ "$RESQ_MIGRATION_PASSWORD" != "$RESQ_RUNTIME_PASSWORD" ]
[ "$RESQ_MIGRATION_PASSWORD" != "$POSTGRES_PASSWORD" ]
[ "$RESQ_RUNTIME_PASSWORD" != "$POSTGRES_PASSWORD" ]
case "$POSTGRES_DB" in
  resq_dev|resq_test|resq_demo|resq_sim) ;;
  *) exit 1 ;;
esac
export RESQ_MIGRATION_ROLE="${POSTGRES_DB}_migration"
export RESQ_RUNTIME_ROLE="${POSTGRES_DB}_runtime"
psql -X --set ON_ERROR_STOP=1 --dbname "$POSTGRES_DB" --username "$POSTGRES_USER" <<'SQL'
\getenv migration_role RESQ_MIGRATION_ROLE
\getenv runtime_role RESQ_RUNTIME_ROLE
\getenv migration_password RESQ_MIGRATION_PASSWORD
\getenv runtime_password RESQ_RUNTIME_PASSWORD
\getenv target_db POSTGRES_DB
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE ROLE :"migration_role" LOGIN PASSWORD :'migration_password';
CREATE ROLE :"runtime_role" LOGIN PASSWORD :'runtime_password';
REVOKE CONNECT ON DATABASE postgres FROM PUBLIC;
REVOKE CONNECT ON DATABASE template1 FROM PUBLIC;
REVOKE ALL ON DATABASE :"target_db" FROM PUBLIC;
GRANT CONNECT ON DATABASE :"target_db" TO :"migration_role", :"runtime_role";
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO :"migration_role";
GRANT USAGE ON SCHEMA public TO :"runtime_role";
ALTER DEFAULT PRIVILEGES FOR ROLE :"migration_role" IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE ON TABLES TO :"runtime_role";
SQL
