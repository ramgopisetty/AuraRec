-- =============================================================================
-- AuraRec — Showcase Queries for AlloyDB Studio & Hackathon Demo Video
-- =============================================================================
-- Copy & run any block directly in AlloyDB Studio (database: aurarec).
-- Demonstrates all 4 prize pillars:
--   1. AI Search (ScaNN + BM25 RRF + PostGIS + Inline Filtering)
--   2. AI Functions (ai.extract, ai.classify, ai.if, ai.rank, ai.generate,
--      ai.analyze_sentiment, ai.summarize) + Smart Batching EXPLAIN
--   3. Direct Iceberg Access + Columnar Engine HTAP Join
--   4. Best Combo — Unified End-to-End Recommendation Query
-- =============================================================================

-- -----------------------------------------------------------------------------
-- DEMO 1: AI Search — Hybrid ScaNN Vector + Native BM25 (RRF) + PostGIS Geo
-- -----------------------------------------------------------------------------
WITH q AS (
    SELECT aurarec_embed_text(
        'Spicy bold Thai or Indian rooftop dinner, gluten-free and peanut-free, lively Austin evening'
    ) AS qvec
),
vec AS (
    SELECT
        c.item_id,
        1.0 - (c.embedding <=> q.qvec) AS vec_sim,
        ROW_NUMBER() OVER (ORDER BY c.embedding <=> q.qvec) AS r_vec
    FROM catalog_items c, q
    WHERE c.domain = 'food'
      AND ST_DWithin(c.location, ST_SetSRID(ST_MakePoint(-97.7431, 30.2672), 4326)::geography, 25000)
    ORDER BY c.embedding <=> q.qvec
    LIMIT 10
),
kw AS (
    SELECT
        c.item_id,
        -(c.search_document <@> to_bm25query('spicy Thai rooftop peanut-free gluten-free curry', 'idx_catalog_bm25')) AS bm25_score,
        ROW_NUMBER() OVER (
            ORDER BY c.search_document <@> to_bm25query('spicy Thai rooftop peanut-free gluten-free curry', 'idx_catalog_bm25') ASC
        ) AS r_kw
    FROM catalog_items c
    WHERE c.domain = 'food'
      AND ST_DWithin(c.location, ST_SetSRID(ST_MakePoint(-97.7431, 30.2672), 4326)::geography, 25000)
    ORDER BY c.search_document <@> to_bm25query('spicy Thai rooftop peanut-free gluten-free curry', 'idx_catalog_bm25') ASC
    LIMIT 10
)
SELECT
    c.item_id,
    c.title,
    c.neighborhood,
    ROUND((ST_Distance(c.location, ST_SetSRID(ST_MakePoint(-97.7431, 30.2672), 4326)::geography) / 1000.0)::numeric, 2) AS distance_km,
    ROUND(COALESCE(v.vec_sim, 0)::numeric, 3)    AS vector_sim,
    ROUND(COALESCE(k.bm25_score, 0)::numeric, 3) AS bm25_score,
    ROUND((COALESCE(1.0 / (60 + v.r_vec), 0) + COALESCE(1.0 / (60 + k.r_kw), 0))::numeric, 5) AS rrf_score
FROM catalog_items c
LEFT JOIN vec v ON v.item_id = c.item_id
LEFT JOIN kw  k ON k.item_id = c.item_id
WHERE v.item_id IS NOT NULL OR k.item_id IS NOT NULL
ORDER BY rrf_score DESC
LIMIT 5;

-- -----------------------------------------------------------------------------
-- DEMO 2: AI Functions — ai.extract() + ai.classify() on Free-Form User Profile
-- -----------------------------------------------------------------------------
SELECT
    ai.extract(
        input => 'Looking for breathable jewel-tone outfits that go from an afternoon gallery walk to a rooftop dinner. Love spicy Thai food but strictly avoid peanuts and gluten.',
        output_schema => 'preferred_colors (array of strings), fabrics (array of strings), cuisines (array of strings), avoid_allergens (array of strings), mood (string)'
    ) AS extracted_preferences_json,
    ai.classify(
        input => 'Loves architecture walks, espresso roasteries, breathable emerald linen tailoring, and live jazz evenings',
        categories => ARRAY['Minimalist','Smart Casual','Streetwear','Bohemian','Formal Classic','Athleisure','Resort']
    ) AS style_archetype,
    ai.classify(
        input => 'Craves fiery Southern Thai jungle curry, heirloom corn tacos, and South Indian chettinad spices',
        categories => ARRAY['Comfort','Fine Dining','Healthy/Fresh','Spicy/Bold','Artisanal Café','Night Market']
    ) AS cuisine_vibe;

-- -----------------------------------------------------------------------------
-- DEMO 3: Smart Batching — Inspect EXPLAIN Plan for `AIFunctionApply`!
-- -----------------------------------------------------------------------------
SET google_ml_integration.enable_ai_function_acceleration = on;
EXPLAIN
SELECT item_id, title, category
FROM catalog_items
WHERE domain = 'dress'
  AND ai.if(
      prompt => 'Does this garment work for a warm-olive Deep Autumn complexion attending a rooftop dinner in mild weather? '
                || title || ' — ' || description
  );

-- Run it live (and compare with `SET google_ml_integration.enable_ai_function_acceleration = off;`)
SELECT item_id, title, colors, price_usd
FROM catalog_items
WHERE domain = 'dress'
  AND ai.if(
      prompt => 'Is this outfit breathable, jewel-toned or earthy warm, and suitable for a smart-casual rooftop dinner? '
                || title || ' (colors: ' || array_to_string(colors, ', ') || ') — ' || subtitle
  )
LIMIT 8;

-- -----------------------------------------------------------------------------
-- DEMO 4: Semantic Reranking (`ai.rank`) + In-DB Styling Rationale (`ai.generate`)
-- -----------------------------------------------------------------------------
WITH top_dresses AS (
    SELECT item_id, title, description, colors, price_usd
    FROM catalog_items
    WHERE domain = 'dress' AND 'warm-olive' = ANY(undertones)
    ORDER BY embedding <=> aurarec_embed_text('emerald terracotta breathable smart casual rooftop dinner gallery walk')
    LIMIT 4
)
SELECT
    item_id,
    title,
    price_usd,
    ai.rank(
        prompt => 'Score 1-10 how well this outfit matches a 31yo warm-olive Deep Autumn guest going from an East Austin art gallery walk to a rooftop Thai dinner: '
                  || title || ' — ' || description
    ) AS ai_rank_score,
    ai.generate(
        prompt => 'In one crisp stylist sentence (max 25 words), explain why ' || title
                  || ' flatters a warm-olive Deep Autumn complexion for an Austin gallery-to-rooftop evening.'
    ) AS stylist_rationale
FROM top_dresses
ORDER BY ai_rank_score DESC;

-- -----------------------------------------------------------------------------
-- DEMO 5: Direct Iceberg Access — Live HTAP Join (GCS Parquet + AlloyDB OLTP!)
-- (Requires db/03_iceberg_tables.sql after GCS bucket is attached)
-- -----------------------------------------------------------------------------
SELECT
    c.domain,
    c.item_id,
    c.title,
    t.trend_badge,
    t.trend_lift_pct                                                     AS iceberg_trend_lift_pct,
    COUNT(i.event_id)                                                    AS iceberg_hist_events,
    ROUND(100.0 * COUNT(i.event_id) FILTER (WHERE i.event_type <> 'impression')
          / NULLIF(COUNT(i.event_id), 0), 1)                             AS iceberg_cohort_ctr_pct,
    COUNT(DISTINCT f.feedback_id)                                        AS live_oltp_feedback_cnt
FROM catalog_items c
JOIN iceberg_user_interactions i
  ON i.item_id = c.item_id
 AND i.city = 'Austin, TX'
 AND i.season = 'winter'
 AND i.age_band = '25-34'
LEFT JOIN iceberg_regional_trends t
  ON t.city = 'Austin, TX'
 AND t.season = 'winter'
 AND t.domain = c.domain
 AND t.category = c.category
 AND t.style_archetype = c.style_archetype
LEFT JOIN user_feedback f
  ON f.item_id = c.item_id
GROUP BY c.domain, c.item_id, c.title, t.trend_badge, t.trend_lift_pct
ORDER BY iceberg_trend_lift_pct DESC NULLS LAST, iceberg_cohort_ctr_pct DESC
LIMIT 12;

-- Verify Columnar Engine memory usage (fixed 400 MB budget on AlloyDB Express)
SELECT database_name, schema_name, relation_name, status, size, block_count_in_cc, total_block_count
FROM g_columnar_relations;
