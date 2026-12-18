-- Run in the target PostgreSQL database as a database administrator.
CREATE ROLE orchid_migrator LOGIN;
CREATE ROLE orchid_app LOGIN;
CREATE ROLE orchid_readonly LOGIN;

GRANT CONNECT ON DATABASE current_database() TO orchid_migrator, orchid_app, orchid_readonly;
GRANT USAGE, CREATE ON SCHEMA public TO orchid_migrator;
GRANT USAGE ON SCHEMA public TO orchid_app, orchid_readonly;

-- Migrator owns DDL and migration objects.
ALTER DEFAULT PRIVILEGES FOR ROLE orchid_migrator IN SCHEMA public
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO orchid_app;
ALTER DEFAULT PRIVILEGES FOR ROLE orchid_migrator IN SCHEMA public
GRANT USAGE, SELECT ON SEQUENCES TO orchid_app;
ALTER DEFAULT PRIVILEGES FOR ROLE orchid_migrator IN SCHEMA public
GRANT SELECT ON TABLES TO orchid_readonly;

GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO orchid_app;
REVOKE UPDATE, DELETE ON audit_log, login_attempts, revoked_tokens, analytics_events, product_price_history FROM orchid_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO orchid_app;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO orchid_readonly;

-- Reporting views must exclude customers.full_name, phone, email and order address/card message.
-- Create views in migrations, then grant only reporting views to orchid_readonly.
