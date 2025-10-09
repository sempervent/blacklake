-- Initialize database users and roles for Blacklake
-- This script runs after Patroni bootstrap

-- Create application user
CREATE ROLE app_user WITH LOGIN PASSWORD 'app123' CREATEDB;
GRANT CONNECT ON DATABASE blacklake TO app_user;
GRANT USAGE ON SCHEMA public TO app_user;
GRANT CREATE ON SCHEMA public TO app_user;

-- Create PgBouncer authentication user
CREATE ROLE pgbouncer_auth WITH LOGIN PASSWORD 'pgbouncer123';
GRANT CONNECT ON DATABASE blacklake TO pgbouncer_auth;

-- Create PgBouncer admin user
CREATE ROLE pgbouncer_admin WITH LOGIN PASSWORD 'pgbouncer123';
GRANT CONNECT ON DATABASE blacklake TO pgbouncer_admin;

-- Create replication user
CREATE ROLE repl WITH LOGIN PASSWORD 'repl123' REPLICATION;
GRANT CONNECT ON DATABASE blacklake TO repl;

-- Create exporter user for metrics
CREATE ROLE exporter WITH LOGIN PASSWORD 'exporter123';
GRANT CONNECT ON DATABASE blacklake TO exporter;
GRANT pg_monitor TO exporter;

-- Create database if it doesn't exist
CREATE DATABASE blacklake OWNER app_user;

-- Connect to blacklake database and set up schema
\c blacklake;

-- Grant permissions to app_user
GRANT ALL PRIVILEGES ON DATABASE blacklake TO app_user;
GRANT ALL PRIVILEGES ON SCHEMA public TO app_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO app_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO app_user;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Set up PgBouncer authentication function
CREATE SCHEMA IF NOT EXISTS pgbouncer;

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

-- Grant permissions for PgBouncer authentication
REVOKE ALL ON FUNCTION pgbouncer.lookup_user(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION pgbouncer.lookup_user(text) TO pgbouncer_auth;
GRANT EXECUTE ON FUNCTION pgbouncer.lookup_user(text) TO pgbouncer_admin;
