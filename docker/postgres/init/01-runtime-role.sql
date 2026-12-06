-- Runs once, when the local database volume is first created (dev only).
-- The application connects as app_runtime: not a superuser, no BYPASSRLS, owns no tables.
-- Schema changes run as the owner role (POSTGRES_USER) through the "migrator" connection.
CREATE ROLE app_runtime LOGIN PASSWORD 'app_runtime_dev_password'
  NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;

DO $$
BEGIN
  EXECUTE format('GRANT CONNECT ON DATABASE %I TO app_runtime', current_database());
END
$$;

GRANT USAGE ON SCHEMA public TO app_runtime;
