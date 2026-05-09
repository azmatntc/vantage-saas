-- Vantage SaaS — PostgreSQL initialization
-- Run on first DB startup via docker-entrypoint-initdb.d

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable GIN index support (for JSONB)
-- GIN indexes are created per-table in Django migrations, but
-- this ensures the btree_gin extension is available for composite GIN indexes
CREATE EXTENSION IF NOT EXISTS btree_gin;

-- Row-Level Security (RLS) policies
-- Applied AFTER Django migrations run (see README for order of operations)
-- These are secondary safety nets — the ORM always filters by org_id first

-- NOTE: RLS policies must be applied after tables are created by migrations.
-- Run this script manually after `manage.py migrate`:
--
--   ALTER TABLE ingestion_rawdataevent ENABLE ROW LEVEL SECURITY;
--   CREATE POLICY tenant_isolation ON ingestion_rawdataevent
--     USING (org_id = current_setting('app.current_org_id')::UUID);
--
--   ALTER TABLE analytics_dashboard ENABLE ROW LEVEL SECURITY;
--   CREATE POLICY tenant_isolation ON analytics_dashboard
--     USING (org_id = current_setting('app.current_org_id')::UUID);
--
-- Set the org context per request in middleware:
--   SET LOCAL app.current_org_id = '<uuid>';

-- Performance indexes (also created in Django migrations, duplicated here for direct DB setups)
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_raw_events_org_gin
--     ON ingestion_rawdataevent USING GIN (org_id, data);

-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_query_cache_hash
--     ON analytics_querycache (hash_key);

-- Seed a default organization for development
-- Uncomment and run after migrations:
-- INSERT INTO core_organization (id, name, slug, tier, is_active, created_at)
-- VALUES (
--     uuid_generate_v4(),
--     'Demo Organization',
--     'demo-org',
--     'growth',
--     TRUE,
--     NOW()
-- ) ON CONFLICT DO NOTHING;
