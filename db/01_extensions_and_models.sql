-- =============================================================================
-- AuraRec — Step 1: Enable AlloyDB Express (PostgreSQL 18) Extensions
-- =============================================================================
-- Verified live on PostgreSQL 18.4 (AlloyDB Express, us-west1):
--   vector                  0.8.7.google-1
--   alloydb_scann           0.1.4   (access method: scann, opclass: cosine)
--   google_ml_integration   1.6.5   (21 pre-registered Vertex AI models!)
--   google_columnar_engine  1.0     (400 MB Express cache + Direct Iceberg Access)
--   pg_textsearch           1.0.0   (access method: bm25, op: <@>, to_bm25query)
--   rum                     1.3
--   postgis                 3.6.4   (GEOGRAPHY(POINT, 4326) + GiST)
--   pg_trgm                 1.6
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS alloydb_scann;
CREATE EXTENSION IF NOT EXISTS google_ml_integration;
CREATE EXTENSION IF NOT EXISTS google_columnar_engine;
CREATE EXTENSION IF NOT EXISTS pg_textsearch;
CREATE EXTENSION IF NOT EXISTS rum;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Verify key pre-registered Vertex AI models (zero create_model boilerplate needed)
SELECT model_id, model_type, model_availability
FROM google_ml.model_info_view
WHERE model_id IN (
    'gemini-embedding-2',
    'gemini-embedding-001',
    'gemini-3.5-flash-lite',
    'gemini-3.5-flash'
)
ORDER BY model_type, model_id;

-- Verify active Smart Batching & Direct Iceberg Access flags
SELECT name, setting
FROM pg_settings
WHERE name IN (
    'google_columnar_engine.enabled',
    'google_columnar_engine.enable_iceberg_reads',
    'google_columnar_engine.enable_iceberg_predicate_pushdown',
    'google_columnar_engine.memory_size_in_mb',
    'google_ml_integration.default_llm_model',
    'google_ml_integration.enable_ai_function_acceleration',
    'google_ml_integration.enable_ai_query_engine',
    'google_ml_integration.enable_preview_ai_functions',
    'scann.enable_inline_filtering'
)
ORDER BY name;
