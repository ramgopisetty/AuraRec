-- =============================================================================
-- AuraRec — Step 2: Operational Schema, Hybrid AI Search & PostGIS Indexes
-- =============================================================================
-- AlloyDB Express (PostgreSQL 18.4)
-- Features:
--   * Unified multimodal embedding space: vector(768) via Matryoshka L2-norm
--     of Vertex AI `gemini-embedding-2` (supports both text AND raw photo queries!)
--   * `scann` vector index with `cosine` opclass + inline filtering enabled
--   * `bm25` native full-text index via `pg_textsearch` (operator `<@>`)
--   * `PostGIS` GEOGRAPHY(POINT, 4326) with GiST spatial index for lat/lon venues
--   * `GIN` indexes on structured style/dietary/occasion arrays + `tsvector`
-- =============================================================================

-- Helper: In-DB text embedding -> unit-normalized 768-dim vector (MRL-safe whether
-- Vertex AI returns 3072 or 768 dims from gemini-embedding-2).
CREATE OR REPLACE FUNCTION aurarec_embed_text(p_content TEXT)
RETURNS vector(768)
LANGUAGE sql
STABLE
AS $$
    SELECT l2_normalize(
        subvector(
            ai.text_embedding(
                model_id       => 'gemini-embedding-2',
                content        => p_content,
                out_dimensions => 768
            )::vector,
            1, 768
        )
    );
$$;

-- Helper: In-DB raw photo embedding -> SAME 768-dim multimodal vector space!
CREATE OR REPLACE FUNCTION aurarec_embed_image(p_image_b64 TEXT, p_mime TEXT DEFAULT 'image/jpeg')
RETURNS vector(768)
LANGUAGE sql
STABLE
AS $$
    SELECT l2_normalize(
        subvector(
            ai.image_embedding(
                model_id       => 'gemini-embedding-2',
                image          => p_image_b64,
                mimetype       => p_mime,
                out_dimensions => 768
            )::vector,
            1, 768
        )
    );
$$;

-- -----------------------------------------------------------------------------
-- 1. Core Multi-Domain Recommendation Catalog (dress | food | activity)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS catalog_items (
    item_id          TEXT PRIMARY KEY,
    domain           TEXT NOT NULL CHECK (domain IN ('dress', 'food', 'activity')),
    title            TEXT NOT NULL,
    subtitle         TEXT NOT NULL,
    description      TEXT NOT NULL,
    category         TEXT NOT NULL,
    style_archetype  TEXT NOT NULL,
    price_tier       TEXT NOT NULL CHECK (price_tier IN ('budget', 'moderate', 'upscale', 'luxury')),
    price_usd        NUMERIC(10, 2),
    -- Dress / garment styling metadata
    style_fit        TEXT DEFAULT 'all',
    fit_types        TEXT[] NOT NULL DEFAULT '{}',
    colors           TEXT[] NOT NULL DEFAULT '{}',
    undertones       TEXT[] NOT NULL DEFAULT '{}',
    color_seasons    TEXT[] NOT NULL DEFAULT '{}',
    -- Context & preference metadata
    climate_bands    TEXT[] NOT NULL DEFAULT '{}',
    seasons          TEXT[] NOT NULL DEFAULT '{}',
    occasions        TEXT[] NOT NULL DEFAULT '{}',
    tags             TEXT[] NOT NULL DEFAULT '{}',
    dietary_tags     TEXT[] NOT NULL DEFAULT '{}',
    -- Geospatial metadata (PostGIS WGS84 geography for food & local activities)
    city             TEXT,
    neighborhood     TEXT,
    latitude         DOUBLE PRECISION,
    longitude        DOUBLE PRECISION,
    location         GEOGRAPHY(POINT, 4326),
    -- Display & quality
    rating           DOUBLE PRECISION NOT NULL DEFAULT 4.7,
    image_accent     TEXT DEFAULT '#0f766e',
    -- Denormalized search document indexed by BM25 (`pg_textsearch`) and embedded by ScaNN
    search_document  TEXT NOT NULL,
    embedding        vector(768),
    ai_enriched_meta JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Structured & geospatial indexes
CREATE INDEX IF NOT EXISTS idx_catalog_domain_price   ON catalog_items (domain, price_tier);
CREATE INDEX IF NOT EXISTS idx_catalog_city           ON catalog_items (city);
CREATE INDEX IF NOT EXISTS idx_catalog_style_fit      ON catalog_items (style_fit);
CREATE INDEX IF NOT EXISTS idx_catalog_location_gist  ON catalog_items USING gist (location);
CREATE INDEX IF NOT EXISTS idx_catalog_tags_gin       ON catalog_items USING gin (tags);
CREATE INDEX IF NOT EXISTS idx_catalog_dietary_gin    ON catalog_items USING gin (dietary_tags);
CREATE INDEX IF NOT EXISTS idx_catalog_colors_gin     ON catalog_items USING gin (colors);
CREATE INDEX IF NOT EXISTS idx_catalog_climate_gin    ON catalog_items USING gin (climate_bands);

-- Native BM25 full-text index via `pg_textsearch`
DROP INDEX IF EXISTS idx_catalog_bm25;
CREATE INDEX idx_catalog_bm25
    ON catalog_items USING bm25 (search_document)
    WITH (text_config = 'english');

-- Note: ScaNN index (`idx_catalog_scann`) is created AFTER populating embeddings
-- in scripts/init_db.py:
--   SET scann.enable_index_with_insufficient_data = on;
--   CREATE INDEX idx_catalog_scann
--       ON catalog_items USING scann (embedding cosine)
--       WITH (num_leaves = 8);

-- -----------------------------------------------------------------------------
-- 2. User Profiles (privacy-first: stores styling attributes, NOT raw selfies)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS user_profiles (
    user_id            TEXT PRIMARY KEY,
    age_band           TEXT,
    fit_profile        TEXT,
    style_fit          TEXT DEFAULT 'all',
    color_season       TEXT,
    undertone          TEXT,
    recommended_colors TEXT[] NOT NULL DEFAULT '{}',
    interests          TEXT[] NOT NULL DEFAULT '{}',
    hobbies            TEXT[] NOT NULL DEFAULT '{}',
    favorite_cuisines  TEXT[] NOT NULL DEFAULT '{}',
    dietary_tags       TEXT[] NOT NULL DEFAULT '{}',
    last_city          TEXT,
    last_location      GEOGRAPHY(POINT, 4326),
    classified_style   TEXT,
    classified_cuisine TEXT,
    extracted_prefs    JSONB NOT NULL DEFAULT '{}'::jsonb,
    profile_embedding  vector(768),
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- -----------------------------------------------------------------------------
-- 3. Recommendation Session Audit Log (for analytics & live demo history)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS recommendation_logs (
    request_id              TEXT PRIMARY KEY,
    user_id                 TEXT,
    city                    TEXT,
    latitude                DOUBLE PRECISION,
    longitude               DOUBLE PRECISION,
    occasion                TEXT,
    age_band                TEXT,
    color_season            TEXT,
    photo_source            TEXT,
    classified_style        TEXT,
    classified_cuisine_vibe TEXT,
    extracted_notes         JSONB NOT NULL DEFAULT '{}'::jsonb,
    weather_json            JSONB NOT NULL DEFAULT '{}'::jsonb,
    features_used           TEXT[] NOT NULL DEFAULT '{}',
    iceberg_status          TEXT NOT NULL,
    result_item_ids         TEXT[] NOT NULL DEFAULT '{}',
    result_count            INTEGER NOT NULL DEFAULT 0,
    total_elapsed_ms        DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_rec_logs_created ON recommendation_logs (created_at DESC);

-- -----------------------------------------------------------------------------
-- 4. Live Transactional User Feedback (OLTP + ai.analyze_sentiment())
--    Joined with historical Direct Iceberg Access tables during recommendations!
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS user_feedback (
    feedback_id   BIGSERIAL PRIMARY KEY,
    user_id       TEXT NOT NULL DEFAULT 'demo-user',
    request_id    TEXT,
    item_id       TEXT NOT NULL REFERENCES catalog_items(item_id) ON DELETE CASCADE,
    event_type    TEXT NOT NULL CHECK (event_type IN ('view', 'click', 'like', 'save', 'dismiss', 'purchase')),
    rating        INTEGER CHECK (rating BETWEEN 1 AND 5),
    comment       TEXT,
    ai_sentiment  TEXT,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_feedback_item ON user_feedback (item_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_feedback_user ON user_feedback (user_id, created_at DESC);
