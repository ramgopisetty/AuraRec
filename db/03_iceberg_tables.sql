-- =============================================================================
-- AuraRec — Direct Apache Iceberg Access on AlloyDB Express (PostgreSQL 18)
-- =============================================================================
-- Prerequisites:
--   1. GCS bucket created in us-west1 (e.g., gs://pso-query-benchmark-aurarec-usw1)
--   2. AlloyDB service agent granted roles/storage.objectViewer on the bucket:
--        service-815285974600@gcp-sa-alloydb.iam.gserviceaccount.com
--   3. Instance flags enabled (already configured on aurarec-primary):
--        google_columnar_engine.enabled = on
--        google_columnar_engine.enable_iceberg_reads = on
--   4. Iceberg v2 tables published (Parquet + Avro/JSON metadata + version-hint.text,
--      zero delete files):
--        .venv/bin/python scripts/generate_iceberg.py --mode gcs --bucket <BUCKET>
--
-- Replace __GCS_BUCKET__ with your bucket name (scripts/attach_iceberg.py does
-- this automatically).
-- =============================================================================

-- 1. Historical User Interaction Lakehouse Table (50,000+ rows in GCS Parquet)
--    Note: AlloyDB strictly validates NOT NULL parity against Iceberg `required=true` fields.
DROP TABLE IF EXISTS iceberg_user_interactions CASCADE;
CREATE TABLE iceberg_user_interactions (
    event_id        BIGINT NOT NULL,
    item_id         TEXT NOT NULL,
    domain          TEXT NOT NULL,
    category        TEXT NOT NULL,
    style_archetype TEXT NOT NULL,
    city            TEXT NOT NULL,
    season          TEXT NOT NULL,
    climate_band    TEXT NOT NULL,
    age_band        TEXT NOT NULL,
    color_season    TEXT NOT NULL,
    occasion        TEXT NOT NULL,
    event_type      TEXT NOT NULL,
    rating          DOUBLE PRECISION,
    spend_usd       DOUBLE PRECISION NOT NULL,
    event_ts        TIMESTAMPTZ NOT NULL
)
USING iceberg
WITH (
    uri = 'gs://__GCS_BUCKET__/iceberg/user_interaction_history'
);

-- 2. Historical Regional & Seasonal Style/Cuisine Trends Table (1,560 rows in GCS Parquet)
DROP TABLE IF EXISTS iceberg_regional_trends CASCADE;
CREATE TABLE iceberg_regional_trends (
    trend_id            BIGINT NOT NULL,
    city                TEXT NOT NULL,
    season              TEXT NOT NULL,
    climate_band        TEXT NOT NULL,
    domain              TEXT NOT NULL,
    category            TEXT NOT NULL,
    style_archetype     TEXT NOT NULL,
    top_color           TEXT NOT NULL,
    age_band            TEXT NOT NULL,
    trend_lift_pct      DOUBLE PRECISION NOT NULL,
    demand_index        DOUBLE PRECISION NOT NULL,
    historical_sessions INTEGER NOT NULL,
    avg_rating          DOUBLE PRECISION NOT NULL,
    avg_spend_usd       DOUBLE PRECISION NOT NULL,
    trend_badge         TEXT NOT NULL
)
USING iceberg
WITH (
    uri = 'gs://__GCS_BUCKET__/iceberg/regional_style_cuisine_trends'
);

-- 3. Direct Iceberg queries scan GCS Parquet natively with predicate pushdown enabled
--    (`google_columnar_engine.enable_iceberg_predicate_pushdown = on`) inside AlloyDB's
--    Columnar Engine pipeline.
--    NOTE (Friction Log F14): Avoid calling `google_columnar_engine_add('<iceberg_table>',
--    force_foreground => true)` on 1-vCPU AlloyDB Express — parallel_population_utils
--    spawns 2 workers and can freeze the instance! Only use direct Iceberg reads or
--    optional `google_columnar_engine_add` on larger multi-vCPU standard instances.

-- 4. Verify live Direct Iceberg Access + HTAP join with operational catalog_items
SELECT
    i.city,
    i.domain,
    COUNT(*)                                                                  AS iceberg_events,
    ROUND(100.0 * COUNT(*) FILTER (WHERE i.event_type <> 'impression')
          / NULLIF(COUNT(*), 0), 1)                                           AS engagement_ctr_pct,
    COUNT(DISTINCT c.item_id)                                                 AS matched_live_items
FROM iceberg_user_interactions i
JOIN catalog_items c ON c.item_id = i.item_id
GROUP BY i.city, i.domain
ORDER BY i.city, i.domain;
