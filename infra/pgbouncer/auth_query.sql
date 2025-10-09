-- PgBouncer authentication query
-- This function provides secure user lookup for PgBouncer authentication

CREATE SCHEMA IF NOT EXISTS pgbouncer;

-- Create the lookup function with SECURITY DEFINER
CREATE OR REPLACE FUNCTION pgbouncer.lookup_user(_username text)
RETURNS TABLE(username text, password text)
LANGUAGE plpgsql SECURITY DEFINER AS $$
BEGIN
  RETURN QUERY
  SELECT u.rolname::text, u.rolpassword::text
  FROM pg_authid u
  WHERE u.rolname = _username;
END;
$$;

-- Revoke public access and grant to pgbouncer_auth user
REVOKE ALL ON FUNCTION pgbouncer.lookup_user(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION pgbouncer.lookup_user(text) TO pgbouncer_auth;

-- Create pgbouncer_auth user if it doesn't exist
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'pgbouncer_auth') THEN
    CREATE ROLE pgbouncer_auth WITH LOGIN PASSWORD 'pgbouncer123';
  END IF;
END
$$;

-- Create pgbouncer_admin user if it doesn't exist
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'pgbouncer_admin') THEN
    CREATE ROLE pgbouncer_admin WITH LOGIN PASSWORD 'pgbouncer123';
  END IF;
END
$$;
