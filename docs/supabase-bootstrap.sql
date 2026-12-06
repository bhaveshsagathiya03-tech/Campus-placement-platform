-- Run ONCE in the Supabase SQL Editor (as the default postgres user).
-- Before running: replace CHANGE_ME_STRONG_PASSWORD with a new password you invent.
-- Use letters and numbers only (no quotes). Keep it; it goes in .env.supabase as APP_DB_PASSWORD.

-- 1. The restricted role the application connects as.
CREATE ROLE app_runtime LOGIN PASSWORD 'CHANGE_ME_STRONG_PASSWORD'
  NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
GRANT USAGE ON SCHEMA public TO app_runtime;

-- 2. Keep our tables out of Supabase's public Data API.
--    Our app reads data only through Django; the browser never queries tables directly.
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON SEQUENCES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON FUNCTIONS FROM anon, authenticated;
