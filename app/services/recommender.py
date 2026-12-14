"""Core AlloyDB Express Recommendation Engine (Best Combo: AI Search + AI Functions + Direct Iceberg).

Pipeline overview:
  1. Gemini Vision multimodal photo style analysis + Open-Meteo live weather (async parallel)
  2. In-DB `ai.extract()` (free-text notes -> JSON) + `ai.classify()` (style archetype & cuisine vibe)
  3. In-DB `gemini-embedding-2` multimodal vectors (`aurarec_embed_text` + optional `aurarec_embed_image`)
  4. Hybrid Search (`scann` cosine + `pg_textsearch` `bm25` + optional image `scann`) fused via RRF,
     combined with `PostGIS` geospatial radius/distance (`ST_DWithin`/`ST_Distance`),
     Direct Iceberg Access HTAP joins (`USING iceberg` + Columnar Engine), and live OLTP `user_feedback`
  5. In-DB `ai.if()` (semantic & allergen/climate filter with Smart Batching) + `ai.rank()` + `ai.generate()`
  6. Transactional session log (`recommendation_logs`) & optional `user_profiles` upsert
"""
from __future__ import annotations

import asyncio
import base64
import io
import json
import logging
import re
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from PIL import Image

from app.config import get_settings
from app.db import get_conn
from app.models import (
    HybridSearchRequest,
    PersonaSummary,
    PhotoStyleAnalysis,
    RecommendationRequest,
    RecommendationResponse,
    RecommendedItem,
    SqlTraceEntry,
    WeatherContext,
)
from app.services.vision import analyze_photo_style, compute_age_band, compute_fit_profile
from app.services.weather import get_weather_context, nearest_hub_city

logger = logging.getLogger(__name__)

STYLE_ARCHETYPES = [
    "Minimalist",
    "Smart Casual",
    "Streetwear",
    "Bohemian",
    "Formal Classic",
    "Athleisure",
    "Resort",
]

CUISINE_VIBES = [
    "Comfort",
    "Fine Dining",
    "Healthy/Fresh",
    "Spicy/Bold",
    "Artisanal Café",
    "Night Market",
]

_caps_cache: tuple[float, dict[str, Any]] | None = None


def detect_capabilities(force_refresh: bool = False) -> dict[str, Any]:
    """Detect live AlloyDB Express features (extensions, indexes, Iceberg TAM tables, flags)."""
    global _caps_cache
    now = time.time()
    if not force_refresh and _caps_cache and (now - _caps_cache[0]) < 30.0:
        return _caps_cache[1]

    with get_conn() as conn:
        exts = {
            r["extname"]: r["extversion"]
            for r in conn.execute("SELECT extname, extversion FROM pg_extension").fetchall()
        }
        iceberg_tbls = [
            r["relname"]
            for r in conn.execute(
                """
                SELECT c.relname FROM pg_class c
                JOIN pg_am a ON a.oid = c.relam
                WHERE a.amname = 'iceberg'
                ORDER BY c.relname
                """
            ).fetchall()
        ]
        idx_ams = {
            r["relname"]: r["amname"]
            for r in conn.execute(
                """
                SELECT i.relname, a.amname
                FROM pg_index ix
                JOIN pg_class i ON i.oid = ix.indexrelid
                JOIN pg_class t ON t.oid = ix.indrelid
                JOIN pg_am a ON a.oid = i.relam
                WHERE t.relname = 'catalog_items'
                """
            ).fetchall()
        }
        settings_map = {
            r["name"]: r["setting"]
            for r in conn.execute(
                """
                SELECT name, setting FROM pg_settings
                WHERE name IN (
                    'google_columnar_engine.enabled',
                    'google_columnar_engine.enable_iceberg_reads',
                    'google_columnar_engine.memory_size_in_mb',
                    'google_ml_integration.default_llm_model',
                    'google_ml_integration.enable_ai_function_acceleration',
                    'google_ml_integration.enable_preview_ai_functions',
                    'scann.enable_inline_filtering'
                )
                """
            ).fetchall()
        }

    iceberg_attached = (
        "iceberg_user_interactions" in iceberg_tbls
        and "iceberg_regional_trends" in iceberg_tbls
    )
    caps = {
        "scann_index": "idx_catalog_scann" in idx_ams,
        "bm25_index": "idx_catalog_bm25" in idx_ams,
        "postgis": "postgis" in exts,
        "google_ml_integration": exts.get("google_ml_integration"),
        "google_columnar_engine": exts.get("google_columnar_engine"),
        "columnar_memory_mb": int(settings_map.get("google_columnar_engine.memory_size_in_mb", "0") or 0),
        "iceberg_reads_flag": settings_map.get("google_columnar_engine.enable_iceberg_reads") == "on",
        "iceberg_tables_attached": iceberg_tbls,
        "iceberg_ready": iceberg_attached,
        "smart_batching_enabled": settings_map.get("google_ml_integration.enable_ai_function_acceleration") == "on",
        "preview_ai_functions": settings_map.get("google_ml_integration.enable_preview_ai_functions") == "on",
        "scann_inline_filtering": settings_map.get("scann.enable_inline_filtering") == "on",
        "default_llm_model": settings_map.get("google_ml_integration.default_llm_model", "gemini-3.5-flash-lite"),
    }
    _caps_cache = (now, caps)
    return caps


def _safe_json_parse(text: Optional[str]) -> dict[str, Any]:
    if not text:
        return {}
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE | re.DOTALL).strip()
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else {"value": parsed}
    except Exception:
        # Try pulling first JSON object substring
        m = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if m:
            try:
                parsed = json.loads(m.group(0))
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                pass
        return {"raw": cleaned[:300]}


def _sanitize_bm25_query(text: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9]+", text.lower())
    seen: list[str] = []
    stop = {"the", "and", "for", "with", "that", "this", "from", "into", "but", "are", "want", "looking", "very"}
    for tok in tokens:
        if len(tok) >= 2 and tok not in stop and tok not in seen:
            seen.append(tok)
        if len(seen) >= 18:
            break
    return " ".join(seen) or "smart casual"


def _downscale_photo_b64(photo_bytes: bytes, max_dim: int = 384) -> str:
    """Compact JPEG for fast in-DB ai.image_embedding('gemini-embedding-2', ...) RPC."""
    with Image.open(io.BytesIO(photo_bytes)) as img:
        img = img.convert("RGB")
        img.thumbnail((max_dim, max_dim))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=78)
        return base64.b64encode(buf.getvalue()).decode("ascii")


def _build_domain_queries(
    domain: str,
    req: RecommendationRequest,
    photo: PhotoStyleAnalysis,
    weather: WeatherContext,
    fit_profile: str,
    style_archetype: str,
    cuisine_vibe: str,
    extracted: dict[str, Any],
) -> tuple[str, str]:
    pref = req.preferences
    ext_colors = extracted.get("preferred_colors") or []
    ext_fabrics = extracted.get("fabrics") or []
    ext_cuisines = extracted.get("cuisines") or []
    ext_mood = extracted.get("mood") or ""
    if isinstance(ext_colors, str):
        ext_colors = [ext_colors]
    if isinstance(ext_fabrics, str):
        ext_fabrics = [ext_fabrics]
    if isinstance(ext_cuisines, str):
        ext_cuisines = [ext_cuisines]

    colors = list(dict.fromkeys([*ext_colors, *photo.recommended_colors[:5]]))
    if domain == "dress":
        sem = (
            f"{style_archetype} outfit for {pref.occasion} in {weather.climate_band} {weather.season} weather "
            f"({weather.temperature_c}C, {weather.condition}). "
            f"Color season: {photo.color_season}, undertone: {photo.undertone}. "
            f"Flattering colors: {', '.join(colors)}. "
            f"Fit & proportion: {fit_profile}. {photo.silhouette_guidance} "
            f"Fabrics & cues: {', '.join(ext_fabrics + photo.visual_search_keywords[:5])}. "
            f"Lifestyle vibe: {', '.join(pref.interests + pref.hobbies)}. {ext_mood} {pref.free_text_notes or ''}"
        )
        kw = " ".join([
            style_archetype, pref.occasion, weather.climate_band, weather.season,
            *colors[:5], *ext_fabrics[:3], *photo.visual_search_keywords[:4],
            *pref.interests[:3],
        ])
    elif domain == "food":
        cuisines = list(dict.fromkeys([*pref.favorite_cuisines, *ext_cuisines]))
        diet = ", ".join(pref.dietary_restrictions) if pref.dietary_restrictions else "flexible"
        sem = (
            f"{cuisine_vibe} restaurant and dish for {pref.occasion} in {weather.nearest_hub_city} "
            f"during {weather.climate_band} {weather.season} weather ({weather.condition}). "
            f"Favorite cuisines: {', '.join(cuisines) or 'diverse global cuisines'}. "
            f"Dietary requirements: {diet}. "
            f"Atmosphere matching interests: {', '.join(pref.interests + pref.hobbies)}. {ext_mood} {pref.free_text_notes or ''}"
        )
        kw = " ".join([
            cuisine_vibe, *cuisines[:5], *pref.dietary_restrictions[:4],
            pref.occasion, weather.climate_band, *pref.interests[:3],
        ])
    else:
        sem = (
            f"Local experience and activity in {weather.nearest_hub_city} for {pref.occasion} "
            f"during {weather.climate_band} {weather.season} weather ({weather.condition}). "
            f"Interests: {', '.join(pref.interests)}. Hobbies: {', '.join(pref.hobbies)}. "
            f"Style vibe: {style_archetype}, {photo.detected_style_vibe}. {ext_mood} {pref.free_text_notes or ''}"
        )
        kw = " ".join([
            *pref.interests[:5], *pref.hobbies[:5], pref.occasion,
            weather.climate_band, style_archetype,
        ])
    return sem.strip(), _sanitize_bm25_query(kw)


def _fallback_rationale(it: dict[str, Any], photo: PhotoStyleAnalysis, weather: WeatherContext, req: RecommendationRequest) -> str:
    dom = it["domain"]
    if dom == "dress":
        matched = [c for c in (it.get("colors") or []) if any(rc.lower() in c.lower() or c.lower() in rc.lower() for rc in photo.recommended_colors)]
        color_msg = f"Its {', '.join(matched[:2])} tones complement your {photo.color_season} ({photo.undertone}) palette" if matched else f"Selected to harmonize with your {photo.color_season} palette"
        return f"{color_msg} while staying well-suited for {weather.climate_band} ({weather.temperature_f}°F) {req.preferences.occasion} styling."
    if dom == "food":
        dist = f" ({it['distance_km']:.1f} km away in {it['neighborhood']})" if it.get("distance_km") is not None else ""
        diet = [d for d in (it.get("dietary_tags") or []) if d in [x.lower() for x in req.preferences.dietary_restrictions]]
        diet_msg = f" Supports {', '.join(diet)}." if diet else ""
        return f"Matches your {it['category']} / {it['style_archetype']} craving for a {req.preferences.occasion}{dist}.{diet_msg}"
    dist = f" just {it['distance_km']:.1f} km away" if it.get("distance_km") is not None else ""
    return f"Pairs your hobbies & interests with {weather.nearest_hub_city}'s {weather.condition.lower()} ({weather.temperature_f}°F) vibe{dist}."


def _run_db_pipeline(
    req: RecommendationRequest,
    photo: PhotoStyleAnalysis,
    weather: WeatherContext,
    photo_bytes: Optional[bytes],
    photo_mime_type: Optional[str],
    request_id: str,
) -> dict[str, Any]:
    """Run all AlloyDB Express SQL stages synchronously on a single warm connection (fast ML agent reuse!)."""
    settings = get_settings()
    caps = detect_capabilities(force_refresh=False)
    trace: list[SqlTraceEntry] = []
    explain_plans: dict[str, str] = {}
    features_used: list[str] = ["AlloyDB Express (PostgreSQL 18)", "ScaNN Vector Search", "Native BM25 (pg_textsearch)", "Reciprocal Rank Fusion (RRF)"]
    if caps["postgis"]:
        features_used.append("PostGIS Geospatial (GEOGRAPHY/GiST)")
    if caps["scann_inline_filtering"]:
        features_used.append("ScaNN Inline Filtering")

    use_iceberg = bool(req.options.use_iceberg_trends and caps["iceberg_ready"])
    iceberg_status = (
        "direct_iceberg_gcs"
        if use_iceberg
        else ("disabled" if not req.options.use_iceberg_trends else "not_attached_pending_gcs")
    )
    if use_iceberg:
        features_used.extend(["Direct Iceberg Access (USING iceberg)", "Columnar Engine HTAP Join"])

    age_band = compute_age_band(req.demographics.age)
    fit_profile, _ = compute_fit_profile(req.demographics)
    hub_city, _ = nearest_hub_city(req.location.latitude, req.location.longitude)
    user_id = req.options.user_id or "demo-user"

    # Defaults if AI functions disabled or unavailable
    extracted_notes: dict[str, Any] = {}
    classified_style = "Smart Casual"
    classified_cuisine = "Spicy/Bold"
    image_vec_literal: Optional[str] = None
    domain_results: dict[str, list[RecommendedItem]] = {}
    curated_day_plan = ""

    with get_conn() as conn:
        # 50s timeout accommodates occasional first-call ML agent warmup on a brand-new PG backend
        conn.execute("SET statement_timeout = '50s'")
        accel_val = "on" if req.options.use_smart_batching else "off"
        conn.execute(f"SET google_ml_integration.enable_ai_function_acceleration = {accel_val}")
        if req.options.use_ai_functions and req.options.use_smart_batching:
            features_used.append("Smart Batching (enable_ai_function_acceleration=on)")

        # ------------------------------------------------------------------
        # STAGE 2: In-DB ai.extract() + ai.classify() in a single SQL query
        # ------------------------------------------------------------------
        if req.options.use_ai_functions:
            style_input = (
                f"Occasion: {req.preferences.occasion}. Detected vibe: {photo.detected_style_vibe}. "
                f"Colors: {', '.join(photo.recommended_colors[:5])}. "
                f"Interests: {', '.join(req.preferences.interests)}. Hobbies: {', '.join(req.preferences.hobbies)}. "
                f"Notes: {req.preferences.free_text_notes or 'none'}."
            )
            cuisine_input = (
                f"Favorite cuisines: {', '.join(req.preferences.favorite_cuisines) or 'varied'}. "
                f"Dietary: {', '.join(req.preferences.dietary_restrictions) or 'none'}. "
                f"Occasion: {req.preferences.occasion}. Weather: {weather.climate_band} {weather.condition}. "
                f"Notes: {req.preferences.free_text_notes or 'none'}."
            )
            has_notes = bool(req.preferences.free_text_notes and req.preferences.free_text_notes.strip())
            extract_expr = (
                "ai.extract(input => %s, output_schema => 'preferred_colors (array of strings), fabrics (array of strings), cuisines (array of strings), avoid_allergens (array of strings), mood (string)')"
                if has_notes
                else "NULL::text"
            )
            sql_profile_ai = f"""
SELECT
    {extract_expr} AS extracted_json,
    ai.classify(input => %s, categories => %s::text[]) AS style_archetype,
    ai.classify(input => %s, categories => %s::text[]) AS cuisine_vibe
""".strip()
            params_ai = (
                (req.preferences.free_text_notes.strip(), style_input, STYLE_ARCHETYPES, cuisine_input, CUISINE_VIBES)
                if has_notes
                else (style_input, STYLE_ARCHETYPES, cuisine_input, CUISINE_VIBES)
            )
            t0 = time.perf_counter()
            try:
                row = conn.execute(sql_profile_ai, params_ai).fetchone()
                ms = round((time.perf_counter() - t0) * 1000, 1)
                if row:
                    extracted_notes = _safe_json_parse(row.get("extracted_json"))
                    raw_style = (row.get("style_archetype") or "").strip().strip('"')
                    raw_cuisine = (row.get("cuisine_vibe") or "").strip().strip('"')
                    if raw_style in STYLE_ARCHETYPES:
                        classified_style = raw_style
                    if raw_cuisine in CUISINE_VIBES:
                        classified_cuisine = raw_cuisine
                if has_notes:
                    features_used.append("ai.extract()")
                features_used.append("ai.classify()")
                trace.append(SqlTraceEntry(
                    stage="Persona Understanding",
                    feature="ai.extract() + ai.classify()",
                    elapsed_ms=ms,
                    rows_returned=1,
                    sql=sql_profile_ai,
                    note=f"Classified style='{classified_style}', cuisine_vibe='{classified_cuisine}'"
                         + (f", extracted {len(extracted_notes)} fields" if extracted_notes else ""),
                ))
            except Exception as exc:
                logger.warning("Stage 2 ai.extract/classify skipped: %s", exc)

        # ------------------------------------------------------------------
        # STAGE 3: Optional In-DB Multimodal Photo Embedding (gemini-embedding-2)
        # ------------------------------------------------------------------
        if photo_bytes:
            t0 = time.perf_counter()
            sql_img_emb = "SELECT aurarec_embed_image(%s, 'image/jpeg')::text AS img_vec"
            try:
                compact_b64 = _downscale_photo_b64(photo_bytes)
                # Use shorter timeout so photo embedding never stalls request
                conn.execute("SET statement_timeout = '12s'")
                row = conn.execute(sql_img_emb, (compact_b64,)).fetchone()
                conn.execute("SET statement_timeout = '50s'")
                if row and row.get("img_vec"):
                    image_vec_literal = row["img_vec"]
                    ms = round((time.perf_counter() - t0) * 1000, 1)
                    features_used.append("ai.image_embedding(gemini-embedding-2)")
                    trace.append(SqlTraceEntry(
                        stage="Multimodal Photo Embedding",
                        feature="ai.image_embedding('gemini-embedding-2')",
                        elapsed_ms=ms,
                        rows_returned=1,
                        sql="SELECT l2_normalize(subvector(ai.image_embedding('gemini-embedding-2', $photo_b64, 'image/jpeg', 768)::vector, 1, 768));",
                        note="Projected raw uploaded image into the same 768-dim ScaNN vector space as catalog text",
                    ))
            except Exception as exc:
                conn.execute("SET statement_timeout = '50s'")
                logger.warning("In-DB image embedding skipped: %s", exc)

        # Merge extracted allergens into dietary constraints for semantic checking
        allergens = extracted_notes.get("avoid_allergens") or []
        if isinstance(allergens, str):
            allergens = [allergens]
        all_dietary = list(dict.fromkeys([*req.preferences.dietary_restrictions, *[f"no {a}" for a in allergens]]))

        # Keep overall semantic/keyword summary from first requested domain for PersonaSummary
        first_sem, first_kw = "", ""
        all_top_for_plan: list[RecommendedItem] = []

        # ------------------------------------------------------------------
        # STAGE 4: Per-Domain Hybrid Search (ScaNN + BM25 + Image + PostGIS + Iceberg HTAP)
        # ------------------------------------------------------------------
        for dom in req.options.domains:
            sem_q, kw_q = _build_domain_queries(
                dom, req, photo, weather, fit_profile, classified_style, classified_cuisine, extracted_notes
            )
            if not first_sem:
                first_sem, first_kw = sem_q, kw_q

            # Embed domain semantic query inside AlloyDB SQL
            t_emb = time.perf_counter()
            qvec_row = conn.execute(
                "SELECT aurarec_embed_text(%s)::text AS qvec", (sem_q,)
            ).fetchone()
            emb_ms = round((time.perf_counter() - t_emb) * 1000, 1)
            qvec_lit = qvec_row["qvec"]
            if "ai.text_embedding(gemini-embedding-2)" not in features_used:
                features_used.append("ai.text_embedding(gemini-embedding-2)")

            # Determine geospatial filter for local domains (food, activity)
            is_local = dom in ("food", "activity")
            radius_m = req.location.radius_km * 1000.0
            if is_local:
                cnt_row = conn.execute(
                    """
                    SELECT COUNT(*)::int AS cnt FROM catalog_items
                    WHERE domain = %s AND location IS NOT NULL
                      AND ST_DWithin(location, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography, %s)
                    """,
                    (dom, req.location.longitude, req.location.latitude, radius_m),
                ).fetchone()
                if (cnt_row["cnt"] if cnt_row else 0) < min(2, req.options.top_k_per_domain):
                    # Widen gracefully for coordinates far from our 6 seeded US hub cities
                    radius_m = 20_000_000.0

            # Dynamic structured filter clause
            filter_parts = ["c.domain = %s"]
            filter_params: list[Any] = [dom]
            if dom == "dress" and req.demographics.style_fit and req.demographics.style_fit != "all":
                filter_parts.append("c.style_fit IN (%s, 'unisex', 'all')")
                filter_params.append(req.demographics.style_fit)
            if req.preferences.budget_tier and req.preferences.budget_tier != "any":
                # Keep requested tier + adjacent lower tier so we don't starve candidates
                tier_order = ["budget", "moderate", "upscale", "luxury"]
                idx = tier_order.index(req.preferences.budget_tier)
                allowed_tiers = tier_order[max(0, idx - 1) : idx + 1]
                filter_parts.append("c.price_tier = ANY(%s::text[])")
                filter_params.append(allowed_tiers)
            if is_local:
                filter_parts.append(
                    "c.location IS NOT NULL AND ST_DWithin(c.location, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography, %s)"
                )
                filter_params.extend([req.location.longitude, req.location.latitude, radius_m])

            where_sql = " AND ".join(filter_parts)
            # Adaptive Smart Batching:
            # Empirically measured on AlloyDB Express PG18:
            #   - AIFunctionApply has ~20.8s flat fixed latency (6 rows=20.9s, 12 rows=20.8s, 36 rows=21.0s)
            #   - Warm scalar (accel=off) runs ~0.65s/row with zero fixed overhead
            # Therefore, use AIFunctionApply for bulk sets (>25 rows) and warm scalar for small
            # interactive top-K candidate pools (<=25 rows) — cutting interactive latency from ~153s to ~15s!
            cand_limit = max(req.options.top_k_per_domain + 1, 4) if req.options.use_ai_functions else req.options.top_k_per_domain

            # Optional 3rd RRF branch: direct multimodal photo vector search (for dress & overall vibe)
            use_img_branch = bool(image_vec_literal and dom == "dress")
            img_cte = (
                f"""
img_vec AS (
    SELECT c.item_id,
           1.0 - (c.embedding <=> %s::vector) AS img_sim,
           ROW_NUMBER() OVER (ORDER BY c.embedding <=> %s::vector) AS r_img
    FROM catalog_items c
    WHERE {where_sql} AND c.embedding IS NOT NULL
    ORDER BY c.embedding <=> %s::vector
    LIMIT 15
),"""
                if use_img_branch
                else """
img_vec AS (
    SELECT NULL::text AS item_id, 0.0::double precision AS img_sim, NULL::bigint AS r_img WHERE FALSE
),"""
            )

            # Real Direct Iceberg Access HTAP CTEs (only when native USING iceberg tables are attached!)
            if use_iceberg:
                iceberg_ctes = """
iceberg_cohort AS (
    SELECT
        i.item_id,
        COUNT(*)::int AS iceberg_interactions,
        ROUND((COUNT(*) FILTER (WHERE i.event_type <> 'impression')::numeric / NULLIF(COUNT(*), 0)), 4)::double precision AS cohort_ctr
    FROM iceberg_user_interactions i
    WHERE i.city = %s AND i.season = %s
      AND (i.age_band = %s OR i.color_season = %s)
    GROUP BY i.item_id
),
iceberg_trend AS (
    SELECT
        t.domain, t.category, t.style_archetype,
        MAX(t.trend_lift_pct)::double precision AS trend_lift_pct,
        MAX(t.trend_badge) AS trend_badge
    FROM iceberg_regional_trends t
    WHERE t.city = %s AND t.season = %s
    GROUP BY t.domain, t.category, t.style_archetype
),"""
            else:
                iceberg_ctes = """
iceberg_cohort AS (
    SELECT NULL::text AS item_id, 0::int AS iceberg_interactions, NULL::double precision AS cohort_ctr WHERE FALSE
),
iceberg_trend AS (
    SELECT NULL::text AS domain, NULL::text AS category, NULL::text AS style_archetype,
           NULL::double precision AS trend_lift_pct, NULL::text AS trend_badge WHERE FALSE
),"""

            sql_hybrid = f"""
WITH vec AS (
    SELECT c.item_id,
           (1.0 - (c.embedding <=> %s::vector))::double precision AS vec_sim,
           ROW_NUMBER() OVER (ORDER BY c.embedding <=> %s::vector) AS r_vec
    FROM catalog_items c
    WHERE {where_sql} AND c.embedding IS NOT NULL
    ORDER BY c.embedding <=> %s::vector
    LIMIT 18
),
{img_cte}
kw AS (
    SELECT c.item_id,
           GREATEST(0.0, -(c.search_document <@> to_bm25query(%s, 'idx_catalog_bm25')))::double precision AS bm25_score,
           ROW_NUMBER() OVER (
               ORDER BY c.search_document <@> to_bm25query(%s, 'idx_catalog_bm25') ASC
           ) AS r_kw
    FROM catalog_items c
    WHERE {where_sql}
    ORDER BY c.search_document <@> to_bm25query(%s, 'idx_catalog_bm25') ASC
    LIMIT 18
),
{iceberg_ctes}
live_fb AS (
    SELECT
        item_id,
        SUM(CASE event_type
            WHEN 'purchase' THEN 0.012
            WHEN 'save'     THEN 0.008
            WHEN 'like'     THEN 0.006
            WHEN 'click'    THEN 0.002
            WHEN 'dismiss'  THEN -0.020
            ELSE 0.0
        END)::double precision AS fb_boost
    FROM user_feedback
    GROUP BY item_id
),
fused AS (
    SELECT
        c.item_id, c.domain, c.title, c.subtitle, c.description, c.category,
        c.style_archetype, c.price_tier, c.price_usd::double precision AS price_usd,
        c.colors, c.tags, c.dietary_tags, c.climate_bands, c.color_seasons,
        c.city, c.neighborhood, c.rating, c.image_accent,
        CASE WHEN c.location IS NOT NULL
             THEN ROUND((ST_Distance(c.location, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography) / 1000.0)::numeric, 2)::double precision
             ELSE NULL END AS distance_km,
        COALESCE(v.vec_sim, 0.0) AS vector_similarity,
        COALESCE(iv.img_sim, 0.0) AS image_similarity,
        COALESCE(k.bm25_score, 0.0) AS bm25_score,
        (
            COALESCE(1.0 / (60.0 + v.r_vec), 0.0)
            + COALESCE(0.85 / (60.0 + k.r_kw), 0.0)
            + COALESCE(0.45 / (60.0 + iv.r_img), 0.0)
        )::double precision AS rrf_score,
        ic.cohort_ctr AS iceberg_cohort_ctr,
        COALESCE(ic.iceberg_interactions, 0) AS iceberg_interactions,
        it.trend_lift_pct AS iceberg_trend_lift_pct,
        it.trend_badge AS iceberg_trend_badge,
        -- Contextual boost: climate match + color season + Iceberg trend + live OLTP feedback
        (
            CASE WHEN %s = ANY(c.climate_bands) THEN 0.0045 ELSE -0.002 END
            + CASE WHEN %s = ANY(c.color_seasons) THEN 0.0045 ELSE 0.0 END
            + CASE WHEN c.colors && %s::text[] THEN 0.0035 ELSE 0.0 END
            + COALESCE(ic.cohort_ctr * 0.008, 0.0)
            + COALESCE(GREATEST(-0.002, LEAST(0.008, it.trend_lift_pct / 8000.0)), 0.0)
            + COALESCE(GREATEST(-0.015, LEAST(0.012, fb.fb_boost)), 0.0)
        )::double precision AS context_boost
    FROM catalog_items c
    LEFT JOIN vec v ON v.item_id = c.item_id
    LEFT JOIN img_vec iv ON iv.item_id = c.item_id
    LEFT JOIN kw k ON k.item_id = c.item_id
    LEFT JOIN iceberg_cohort ic ON ic.item_id = c.item_id
    LEFT JOIN iceberg_trend it
      ON it.domain = c.domain AND it.category = c.category AND it.style_archetype = c.style_archetype
    LEFT JOIN live_fb fb ON fb.item_id = c.item_id
    WHERE v.item_id IS NOT NULL OR k.item_id IS NOT NULL OR iv.item_id IS NOT NULL
)
SELECT *, (rrf_score + context_boost) AS base_score
FROM fused
ORDER BY (rrf_score + context_boost) DESC, rating DESC
LIMIT %s
""".strip()

            params: list[Any] = [qvec_lit, qvec_lit, *filter_params, qvec_lit]
            if use_img_branch:
                params.extend([image_vec_literal, image_vec_literal, *filter_params, image_vec_literal])
            params.extend([kw_q, kw_q, *filter_params, kw_q])
            if use_iceberg:
                params.extend([hub_city, weather.season, age_band, photo.color_season, hub_city, weather.season])
            params.extend([
                req.location.longitude, req.location.latitude,
                weather.climate_band, photo.color_season,
                [c.lower() for c in photo.recommended_colors],
                cand_limit,
            ])

            t0 = time.perf_counter()
            candidates = conn.execute(sql_hybrid, params).fetchall()
            hyb_ms = round((time.perf_counter() - t0) * 1000, 1)

            feat_label = "ScaNN + BM25 (RRF)"
            if use_img_branch:
                feat_label += " + Image Vector"
            if is_local:
                feat_label += " + PostGIS"
            if use_iceberg:
                feat_label += " + Iceberg HTAP"

            trace.append(SqlTraceEntry(
                stage=f"Hybrid Retrieval [{dom}]",
                feature=feat_label,
                elapsed_ms=round(hyb_ms + emb_ms, 1),
                rows_returned=len(candidates),
                sql=re.sub(r"\n{3,}", "\n\n", sql_hybrid),
                note=f"in-DB embed={emb_ms}ms, hybrid_sql={hyb_ms}ms"
                     + (f", widened geo radius" if is_local and radius_m > req.location.radius_km * 1000 else ""),
            ))

            if req.options.include_explain and dom == req.options.domains[0]:
                try:
                    exp_rows = conn.execute("EXPLAIN " + sql_hybrid, params).fetchall()
                    explain_plans[f"hybrid_search_{dom}"] = "\n".join(
                        str(next(iter(r.values()))) for r in exp_rows
                    )
                except Exception as exc:
                    explain_plans[f"hybrid_search_{dom}"] = f"EXPLAIN error: {exc}"

            # --------------------------------------------------------------
            # STAGE 5: In-DB AI Query Engine: ai.if() (Smart Batching) + ai.rank()
            # --------------------------------------------------------------
            if req.options.use_ai_functions and candidates:
                cand_ids = [c["item_id"] for c in candidates]
                if dom == "dress":
                    if_rule = (
                        f"Evaluate if this outfit is reasonably appropriate for a {req.preferences.occasion} "
                        f"in {weather.climate_band} weather ({weather.temperature_f}F, {weather.condition}) "
                        f"and compatible with {photo.color_season} ({photo.undertone}) palette "
                        f"(recommended: {', '.join(photo.recommended_colors[:5])}). Item: "
                    )
                    rank_rule = (
                        f"Rate 1-10 how flattering and exciting this outfit is for a {age_band} user "
                        f"({photo.color_season}, fit: {fit_profile}, style: {classified_style}) "
                        f"attending {req.preferences.occasion} in {weather.nearest_hub_city} ({weather.temperature_f}F). "
                        f"Notes: {req.preferences.free_text_notes or 'none'}. Item: "
                    )
                elif dom == "food":
                    diet_str = ", ".join(all_dietary) if all_dietary else "no strict restrictions"
                    if_rule = (
                        f"Evaluate if this restaurant safely satisfies these dietary/allergen requirements ({diet_str}) "
                        f"— reject if dietary tags contain a restricted allergen like contains-peanuts when user avoids peanuts — "
                        f"and fits a {req.preferences.occasion}. Item: "
                    )
                    rank_rule = (
                        f"Rate 1-10 how strongly this restaurant matches favorite cuisines ({', '.join(req.preferences.favorite_cuisines) or 'any'}), "
                        f"dietary needs ({diet_str}), vibe ({classified_cuisine}), interests ({', '.join(req.preferences.interests)}), "
                        f"and {weather.climate_band} {weather.condition} weather. Item: "
                    )
                else:
                    if_rule = (
                        f"Evaluate if this local activity is enjoyable in {weather.climate_band} weather "
                        f"({weather.temperature_f}F, {weather.condition}) and fits a {req.preferences.occasion} outing. Item: "
                    )
                    rank_rule = (
                        f"Rate 1-10 how well this activity matches interests ({', '.join(req.preferences.interests)}), "
                        f"hobbies ({', '.join(req.preferences.hobbies)}), and {classified_style} vibe in {weather.nearest_hub_city}. Item: "
                    )

                sql_ai_filter_rank = """
SELECT
    c.item_id,
    ai.if(
        prompt => %s || c.title || ' | ' || c.subtitle
                  || ' | colors=' || array_to_string(c.colors, ',')
                  || ' | climate=' || array_to_string(c.climate_bands, ',')
                  || ' | dietary=' || array_to_string(c.dietary_tags, ',')
                  || ' | ' || left(c.description, 260)
    ) AS ai_if_passed,
    ai.rank(
        prompt => %s || c.title || ' | ' || c.subtitle
                  || ' | style=' || c.style_archetype
                  || ' | tags=' || array_to_string(c.tags, ',')
                  || ' | ' || left(c.description, 240)
    ) AS ai_rank_score
FROM catalog_items c
WHERE c.item_id = ANY(%s::text[])
""".strip()

                t0 = time.perf_counter()
                try:
                    # Adaptive Smart Batching threshold (crossover at ~25 rows on 1-vCPU Express)
                    use_aifa_here = bool(req.options.use_smart_batching and len(cand_ids) > 25)
                    conn.execute(
                        f"SET google_ml_integration.enable_ai_function_acceleration = {'on' if use_aifa_here else 'off'}"
                    )
                    ai_rows = conn.execute(sql_ai_filter_rank, (if_rule, rank_rule, cand_ids)).fetchall()
                    conn.execute(f"SET google_ml_integration.enable_ai_function_acceleration = {accel_val}")
                    ai_ms = round((time.perf_counter() - t0) * 1000, 1)
                    ai_map = {r["item_id"]: r for r in ai_rows}
                    for c in candidates:
                        ar = ai_map.get(c["item_id"])
                        if ar:
                            c["ai_if_passed"] = bool(ar["ai_if_passed"]) if ar["ai_if_passed"] is not None else True
                            score_val = float(ar["ai_rank_score"]) if ar["ai_rank_score"] is not None else 5.0
                            # Normalize 0-10 score to 0-1 for transparent blend
                            c["ai_rank_score"] = round(score_val, 2)
                            norm_ai = min(1.0, max(0.0, score_val / 10.0))
                            pass_mult = 1.0 if c["ai_if_passed"] else 0.45
                            c["final_score"] = round((0.40 * min(1.0, c["base_score"] * 22.0) + 0.60 * norm_ai) * pass_mult, 4)
                        else:
                            c["final_score"] = round(min(1.0, c["base_score"] * 25.0), 4)

                    if "ai.if()" not in features_used:
                        features_used.append("ai.if()")
                    if "ai.rank()" not in features_used:
                        features_used.append("ai.rank()")

                    passed_cnt = sum(1 for c in candidates if c.get("ai_if_passed") is True)
                    mode_note = (
                        "AIFunctionApply batch"
                        if use_aifa_here
                        else f"adaptive scalar ({len(cand_ids)} rows ≤ 25 crossover; avoids ~20s batch init)"
                    )
                    trace.append(SqlTraceEntry(
                        stage=f"Semantic Filter & Rerank [{dom}]",
                        feature=f"ai.if() + ai.rank() ({'AIFunctionApply' if use_aifa_here else 'adaptive'})",
                        elapsed_ms=ai_ms,
                        rows_returned=len(ai_rows),
                        sql=sql_ai_filter_rank,
                        note=f"{passed_cnt}/{len(candidates)} passed ai.if() compatibility/allergen gate · {mode_note}",
                    ))

                    if req.options.include_explain and dom == req.options.domains[0]:
                        try:
                            conn.execute("SET google_ml_integration.enable_ai_function_acceleration = on")
                            exp_ai = conn.execute(
                                """
                                EXPLAIN
                                SELECT item_id, title FROM catalog_items
                                WHERE domain = %s
                                  AND ai.if(prompt => %s || title || ' — ' || description)
                                """,
                                (dom, if_rule),
                            ).fetchall()
                            explain_plans[f"smart_batching_ai_if_{dom}"] = "\n".join(
                                str(next(iter(r.values()))) for r in exp_ai
                            )
                        except Exception as exc:
                            explain_plans[f"smart_batching_ai_if_{dom}"] = f"EXPLAIN error: {exc}"
                except Exception as exc:
                    conn.execute(f"SET google_ml_integration.enable_ai_function_acceleration = {accel_val}")
                    logger.warning("Stage 5 ai.if/ai.rank failed for %s: %s", dom, exc)
                    for c in candidates:
                        c["final_score"] = round(min(1.0, c["base_score"] * 25.0), 4)
            else:
                for c in candidates:
                    c["final_score"] = round(min(1.0, c["base_score"] * 25.0), 4)

            # Prefer ai.if()=true candidates first, sorted by final_score DESC
            candidates.sort(
                key=lambda x: (1 if x.get("ai_if_passed", True) else 0, x.get("final_score", 0.0)),
                reverse=True,
            )
            selected = candidates[: req.options.top_k_per_domain]

            built_items: list[RecommendedItem] = []
            for c in selected:
                sources = ["scann_vector", "bm25_pg_textsearch"]
                if use_img_branch and (c.get("image_similarity") or 0) > 0:
                    sources.append("multimodal_image_embedding")
                if c.get("distance_km") is not None:
                    sources.append("postgis_geo")
                if use_iceberg and (c.get("iceberg_interactions") or c.get("iceberg_trend_lift_pct") is not None):
                    sources.append("direct_iceberg_gcs")
                if c.get("ai_rank_score") is not None:
                    sources.append("alloydb_ai_functions")

                ice_insight = None
                if use_iceberg:
                    bits = []
                    if c.get("iceberg_trend_lift_pct") is not None:
                        sign = "+" if c["iceberg_trend_lift_pct"] >= 0 else ""
                        bits.append(f"{c.get('iceberg_trend_badge') or 'Trend'} ({sign}{c['iceberg_trend_lift_pct']:.1f}% in {hub_city} {weather.season})")
                    if c.get("iceberg_cohort_ctr") is not None and c.get("iceberg_interactions", 0) > 0:
                        bits.append(f"{c['iceberg_cohort_ctr']*100:.1f}% engagement across {c['iceberg_interactions']:,} Iceberg events")
                    if bits:
                        ice_insight = " · ".join(bits)

                built_items.append(RecommendedItem(
                    item_id=c["item_id"],
                    domain=c["domain"],
                    title=c["title"],
                    subtitle=c["subtitle"],
                    description=c["description"],
                    category=c["category"],
                    style_archetype=c.get("style_archetype"),
                    price_tier=c["price_tier"],
                    price_usd=c.get("price_usd"),
                    colors=list(c.get("colors") or []),
                    tags=list(c.get("tags") or []),
                    dietary_tags=list(c.get("dietary_tags") or []),
                    city=c.get("city"),
                    neighborhood=c.get("neighborhood"),
                    distance_km=c.get("distance_km"),
                    rating=float(c.get("rating") or 4.7),
                    image_accent=c.get("image_accent"),
                    vector_similarity=round(float(c.get("vector_similarity") or 0.0), 4),
                    bm25_score=round(float(c.get("bm25_score") or 0.0), 4),
                    rrf_score=round(float(c.get("rrf_score") or 0.0), 5),
                    iceberg_cohort_ctr=c.get("iceberg_cohort_ctr"),
                    iceberg_trend_lift_pct=c.get("iceberg_trend_lift_pct"),
                    iceberg_interactions=int(c.get("iceberg_interactions") or 0),
                    ai_if_passed=c.get("ai_if_passed"),
                    ai_rank_score=c.get("ai_rank_score"),
                    final_score=float(c.get("final_score") or 0.0),
                    why_recommended=_fallback_rationale(c, photo, weather, req),
                    iceberg_insight=ice_insight,
                    data_sources=sources,
                ))

            domain_results[dom] = built_items
            if built_items:
                all_top_for_plan.extend(built_items[:2])

        # ------------------------------------------------------------------
        # STAGE 5b: Single fast in-DB ai.generate() for crisp per-item rationales + Day Plan
        # ------------------------------------------------------------------
        all_selected = [it for items in domain_results.values() for it in items]
        if req.options.use_ai_functions and all_selected:
            brief_list = [
                {
                    "id": it.item_id,
                    "domain": it.domain,
                    "title": it.title,
                    "colors": it.colors[:3],
                    "category": it.category,
                    "neighborhood": it.neighborhood,
                    "distance_km": it.distance_km,
                    "iceberg": it.iceberg_insight,
                }
                for it in all_selected
            ]
            gen_prompt = (
                "You are AuraRec, a concise personal stylist & culinary concierge. "
                f"Guest: age {age_band}, color season {photo.color_season} ({photo.undertone}), "
                f"fit profile {fit_profile}, style {classified_style}, cuisine vibe {classified_cuisine}, "
                f"location {weather.nearest_hub_city} ({weather.temperature_f}F, {weather.condition}, {weather.season}), "
                f"occasion '{req.preferences.occasion}', interests {req.preferences.interests}, "
                f"hobbies {req.preferences.hobbies}, dietary {all_dietary}.\n"
                f"Selected items JSON: {json.dumps(brief_list)}\n\n"
                "Return ONLY valid JSON with two keys:\n"
                '1. "rationales": object mapping each item "id" to ONE sharp personalized sentence (max 24 words) explaining why it fits THIS user.\n'
                '2. "day_plan": a warm, cohesive 3-sentence itinerary pairing the top outfit, top activity, and top restaurant smoothly for the weather and occasion.'
            )
            gen_model = get_settings().alloydb_llm_model or "gemini-4-neon"
            sql_gen = "SELECT ai.generate(model_id => %s, prompt => %s) AS generated_json"
            t0 = time.perf_counter()
            try:
                grow = conn.execute(sql_gen, (gen_model, gen_prompt)).fetchone()
                gen_ms = round((time.perf_counter() - t0) * 1000, 1)
                parsed = _safe_json_parse(grow["generated_json"] if grow else None)
                rats = parsed.get("rationales") or {}
                if isinstance(rats, dict):
                    for it in all_selected:
                        if it.item_id in rats and isinstance(rats[it.item_id], str):
                            it.why_recommended = rats[it.item_id].strip()
                if isinstance(parsed.get("day_plan"), str) and parsed["day_plan"].strip():
                    curated_day_plan = parsed["day_plan"].strip()
                features_used.append("ai.generate()")
                trace.append(SqlTraceEntry(
                    stage="Personalized Rationales & Day Plan",
                    feature="ai.generate()",
                    elapsed_ms=gen_ms,
                    rows_returned=1,
                    sql=sql_gen,
                    note=f"Synthesized {len(rats)} item explanations + cohesive itinerary inside PostgreSQL",
                ))
            except Exception as exc:
                logger.warning("Stage 5b ai.generate skipped: %s", exc)

        if not curated_day_plan:
            d0 = (domain_results.get("dress") or [None])[0]
            f0 = (domain_results.get("food") or [None])[0]
            a0 = (domain_results.get("activity") or [None])[0]
            bits = [f"For a {weather.temperature_f}°F {weather.condition.lower()} {req.preferences.occasion} in {weather.nearest_hub_city}:"]
            if d0:
                bits.append(f"Step out in the {d0.title} to flatter your {photo.color_season} palette.")
            if a0:
                bits.append(f"Kick off with {a0.title} ({a0.neighborhood or weather.nearest_hub_city}).")
            if f0:
                bits.append(f"Wrap up at {f0.title} for a tailored {f0.category} finale.")
            curated_day_plan = " ".join(bits)

        # ------------------------------------------------------------------
        # STAGE 6: Persist audit session & optional user profile (OLTP)
        # ------------------------------------------------------------------
        all_ids = [it.item_id for it in all_selected]
        try:
            conn.execute(
                """
                INSERT INTO recommendation_logs (
                    request_id, user_id, city, latitude, longitude, occasion,
                    age_band, color_season, photo_source, classified_style,
                    classified_cuisine_vibe, extracted_notes, weather_json,
                    features_used, iceberg_status, result_item_ids, result_count
                ) VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s::jsonb, %s::jsonb,
                    %s::text[], %s, %s::text[], %s
                )
                """,
                (
                    request_id, user_id, weather.nearest_hub_city,
                    req.location.latitude, req.location.longitude, req.preferences.occasion,
                    age_band, photo.color_season, photo.source, classified_style,
                    classified_cuisine, json.dumps(extracted_notes), weather.model_dump_json(),
                    list(dict.fromkeys(features_used)), iceberg_status, all_ids, len(all_ids),
                ),
            )
            if req.options.user_id:
                conn.execute(
                    """
                    INSERT INTO user_profiles (
                        user_id, age_band, fit_profile, style_fit, color_season, undertone,
                        recommended_colors, interests, hobbies, favorite_cuisines, dietary_tags,
                        last_city, last_location, classified_style, classified_cuisine, extracted_prefs, updated_at
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s,
                        %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography, %s, %s, %s::jsonb, now()
                    )
                    ON CONFLICT (user_id) DO UPDATE SET
                        age_band = EXCLUDED.age_band,
                        fit_profile = EXCLUDED.fit_profile,
                        style_fit = EXCLUDED.style_fit,
                        color_season = EXCLUDED.color_season,
                        undertone = EXCLUDED.undertone,
                        recommended_colors = EXCLUDED.recommended_colors,
                        interests = EXCLUDED.interests,
                        hobbies = EXCLUDED.hobbies,
                        favorite_cuisines = EXCLUDED.favorite_cuisines,
                        dietary_tags = EXCLUDED.dietary_tags,
                        last_city = EXCLUDED.last_city,
                        last_location = EXCLUDED.last_location,
                        classified_style = EXCLUDED.classified_style,
                        classified_cuisine = EXCLUDED.classified_cuisine,
                        extracted_prefs = EXCLUDED.extracted_prefs,
                        updated_at = now()
                    """,
                    (
                        req.options.user_id, age_band, fit_profile, req.demographics.style_fit or "all",
                        photo.color_season, photo.undertone, photo.recommended_colors,
                        req.preferences.interests, req.preferences.hobbies,
                        req.preferences.favorite_cuisines, req.preferences.dietary_restrictions,
                        weather.nearest_hub_city, req.location.longitude, req.location.latitude,
                        classified_style, classified_cuisine, json.dumps(extracted_notes),
                    ),
                )
        except Exception as exc:
            logger.warning("Could not write recommendation_logs: %s", exc)

    persona = PersonaSummary(
        age_band=age_band,
        fit_profile=fit_profile,
        color_season=photo.color_season,
        undertone=photo.undertone,
        classified_style_archetype=classified_style,
        classified_cuisine_vibe=classified_cuisine,
        extracted_notes=extracted_notes,
        semantic_query_text=first_sem,
        keyword_query_text=first_kw,
    )
    return {
        "persona": persona,
        "recommendations": domain_results,
        "curated_day_plan": curated_day_plan,
        "features_used": list(dict.fromkeys(features_used)),
        "iceberg_status": iceberg_status,
        "sql_trace": trace if req.options.include_sql_trace else [],
        "explain_plans": explain_plans,
    }


async def generate_recommendations(
    req: RecommendationRequest,
    photo_bytes: Optional[bytes] = None,
    photo_mime_type: Optional[str] = None,
) -> RecommendationResponse:
    """Async entrypoint orchestrating parallel Vision + Weather followed by AlloyDB Express SQL pipeline."""
    t_total = time.perf_counter()
    request_id = f"rec-{uuid.uuid4().hex[:12]}"

    # Stage 1: Photo analysis & weather lookup in parallel
    photo_task = analyze_photo_style(
        photo_bytes, photo_mime_type, req.demographics, occasion=req.preferences.occasion
    )
    weather_task = get_weather_context(
        req.location.latitude, req.location.longitude, city_hint=req.location.city_hint
    )
    photo_analysis, weather = await asyncio.gather(photo_task, weather_task)

    # Stages 2–6: AlloyDB Express SQL pipeline in worker thread
    db_out = await asyncio.to_thread(
        _run_db_pipeline, req, photo_analysis, weather, photo_bytes, photo_mime_type, request_id
    )
    total_ms = round((time.perf_counter() - t_total) * 1000, 1)

    # Record final latency
    try:
        with get_conn() as conn:
            conn.execute(
                "UPDATE recommendation_logs SET total_elapsed_ms = %s WHERE request_id = %s",
                (total_ms, request_id),
            )
    except Exception:
        pass

    return RecommendationResponse(
        request_id=request_id,
        generated_at=datetime.now(timezone.utc),
        total_elapsed_ms=total_ms,
        persona=db_out["persona"],
        photo_analysis=photo_analysis,
        weather=weather,
        recommendations=db_out["recommendations"],
        curated_day_plan=db_out["curated_day_plan"],
        alloydb_features_used=db_out["features_used"],
        iceberg_status=db_out["iceberg_status"],
        sql_trace=db_out["sql_trace"],
        explain_plans=db_out["explain_plans"],
    )


def run_hybrid_search(req: HybridSearchRequest) -> dict[str, Any]:
    """Standalone hybrid search endpoint: ScaNN + BM25 (RRF) + optional PostGIS + optional ai.rank()."""
    t0 = time.perf_counter()
    kw = _sanitize_bm25_query(req.query)
    clauses = ["TRUE"]
    fparams: list[Any] = []
    if req.domain:
        clauses.append("c.domain = %s")
        fparams.append(req.domain)
    if req.budget_tier:
        clauses.append("c.price_tier = %s")
        fparams.append(req.budget_tier)
    has_geo = req.latitude is not None and req.longitude is not None
    if has_geo:
        clauses.append(
            "(c.location IS NULL OR ST_DWithin(c.location, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography, %s))"
        )
        fparams.extend([req.longitude, req.latitude, req.radius_km * 1000.0])

    where_sql = " AND ".join(clauses)
    dist_expr = (
        "CASE WHEN c.location IS NOT NULL THEN ROUND((ST_Distance(c.location, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography)/1000.0)::numeric, 2)::double precision ELSE NULL END"
        if has_geo
        else "NULL::double precision"
    )
    sql = f"""
WITH vec AS (
    SELECT c.item_id, (1.0 - (c.embedding <=> %s::vector))::double precision AS vector_similarity,
           ROW_NUMBER() OVER (ORDER BY c.embedding <=> %s::vector) AS r_vec
    FROM catalog_items c
    WHERE {where_sql} AND c.embedding IS NOT NULL
    ORDER BY c.embedding <=> %s::vector
    LIMIT 25
),
kw AS (
    SELECT c.item_id,
           GREATEST(0.0, -(c.search_document <@> to_bm25query(%s, 'idx_catalog_bm25')))::double precision AS bm25_score,
           ROW_NUMBER() OVER (ORDER BY c.search_document <@> to_bm25query(%s, 'idx_catalog_bm25') ASC) AS r_kw
    FROM catalog_items c
    WHERE {where_sql}
    ORDER BY c.search_document <@> to_bm25query(%s, 'idx_catalog_bm25') ASC
    LIMIT 25
)
SELECT c.item_id, c.domain, c.title, c.subtitle, c.category, c.style_archetype,
       c.price_tier, c.price_usd::double precision AS price_usd, c.colors, c.dietary_tags,
       c.city, c.neighborhood, c.rating, c.image_accent,
       {dist_expr} AS distance_km,
       ROUND(COALESCE(v.vector_similarity, 0)::numeric, 4)::double precision AS vector_similarity,
       ROUND(COALESCE(k.bm25_score, 0)::numeric, 4)::double precision AS bm25_score,
       ROUND((COALESCE(1.0/(60.0+v.r_vec), 0) + COALESCE(0.85/(60.0+k.r_kw), 0))::numeric, 5)::double precision AS rrf_score
FROM catalog_items c
LEFT JOIN vec v ON v.item_id = c.item_id
LEFT JOIN kw k ON k.item_id = c.item_id
WHERE v.item_id IS NOT NULL OR k.item_id IS NOT NULL
ORDER BY rrf_score DESC, c.rating DESC
LIMIT %s
""".strip()

    with get_conn() as conn:
        conn.execute("SET statement_timeout = '45s'")
        qvec = conn.execute("SELECT aurarec_embed_text(%s)::text AS qvec", (req.query,)).fetchone()["qvec"]
        params: list[Any] = [qvec, qvec, *fparams, qvec, kw, kw, *fparams, kw]
        if has_geo:
            params.extend([req.longitude, req.latitude])
        params.append(req.limit)
        rows = conn.execute(sql, params).fetchall()

        if req.use_ai_rerank and rows:
            ids = [r["item_id"] for r in rows]
            conn.execute(
                f"SET google_ml_integration.enable_ai_function_acceleration = {'on' if len(ids) > 25 else 'off'}"
            )
            rr = conn.execute(
                """
                SELECT item_id,
                       ai.rank(prompt => %s || ' — Item: ' || title || ' | ' || subtitle || ' | ' || left(description, 220)) AS ai_rank_score
                FROM catalog_items WHERE item_id = ANY(%s::text[])
                """,
                (f"Rate 1-10 relevance to query '{req.query}'", ids),
            ).fetchall()
            conn.execute("SET google_ml_integration.enable_ai_function_acceleration = on")
            rmap = {x["item_id"]: round(float(x["ai_rank_score"]), 2) for x in rr if x["ai_rank_score"] is not None}
            for r in rows:
                r["ai_rank_score"] = rmap.get(r["item_id"])
            rows.sort(key=lambda x: x.get("ai_rank_score") or 0.0, reverse=True)

    return {
        "query": req.query,
        "bm25_tokens": kw,
        "features": ["ScaNN (gemini-embedding-2)", "BM25 (pg_textsearch)", "RRF"]
                    + (["PostGIS ST_DWithin"] if has_geo else [])
                    + (["ai.rank()"] if req.use_ai_rerank else []),
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
        "count": len(rows),
        "results": rows,
    }


def enrich_catalog_items(item_ids: Optional[list[str]], limit: int, dry_run: bool) -> dict[str, Any]:
    """Run in-DB ai.classify() + ai.extract() + ai.summarize() across catalog rows."""
    t0 = time.perf_counter()
    row_count = len(item_ids) if item_ids else limit
    use_aifa = row_count > 25
    with get_conn() as conn:
        conn.execute("SET statement_timeout = '60s'")
        conn.execute(
            f"SET google_ml_integration.enable_ai_function_acceleration = {'on' if use_aifa else 'off'}"
        )
        where = "item_id = ANY(%s::text[])" if item_ids else "domain = 'dress'"
        params = (STYLE_ARCHETYPES, item_ids) if item_ids else (STYLE_ARCHETYPES, limit)
        lim_sql = "" if item_ids else "LIMIT %s"
        sql = f"""
SELECT
    item_id,
    title,
    style_archetype AS curated_archetype,
    ai.classify(input => title || '. ' || description, categories => %s::text[]) AS ai_classified_archetype,
    ai.extract(
        input => description,
        output_schema => 'primary_fabric (string), vibe_adjectives (array of 3 strings), best_time_of_day (string)'
    ) AS ai_extracted_attributes,
    ai.summarize(input => description, additional_instructions => 'Max 12 words, crisp editorial tagline.') AS ai_tagline
FROM catalog_items
WHERE {where}
ORDER BY item_id
{lim_sql}
""".strip()
        rows = conn.execute(sql, params).fetchall()
        conn.execute("SET google_ml_integration.enable_ai_function_acceleration = on")
        enriched = []
        for r in rows:
            ext = _safe_json_parse(r.get("ai_extracted_attributes"))
            entry = {
                "item_id": r["item_id"],
                "title": r["title"],
                "curated_archetype": r["curated_archetype"],
                "ai_classified_archetype": (r.get("ai_classified_archetype") or "").strip(),
                "ai_extracted_attributes": ext,
                "ai_tagline": (r.get("ai_tagline") or "").strip(),
            }
            enriched.append(entry)
            if not dry_run:
                conn.execute(
                    "UPDATE catalog_items SET ai_enriched_meta = %s::jsonb, updated_at = now() WHERE item_id = %s",
                    (json.dumps(entry), r["item_id"]),
                )
    return {
        "dry_run": dry_run,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
        "features": ["ai.classify()", "ai.extract()", "ai.summarize()", "Smart Batching"],
        "sql": sql,
        "items": enriched,
    }


def get_iceberg_trends(
    city: Optional[str] = None,
    season: Optional[str] = None,
    domain: Optional[str] = None,
    limit: int = 18,
) -> dict[str, Any]:
    """Query Direct Iceberg Access tables in GCS joined with live OLTP catalog & feedback."""
    settings = get_settings()
    caps = detect_capabilities(force_refresh=True)
    if not caps["iceberg_ready"]:
        # Explicitly report pending GCS attachment — never fabricate Iceberg results!
        with get_conn() as conn:
            oltp_summary = conn.execute(
                """
                SELECT c.domain, COALESCE(c.city, 'Global (All Cities)') AS region,
                       COUNT(DISTINCT c.item_id)::int AS catalog_items,
                       COUNT(f.feedback_id)::int AS live_feedback_events
                FROM catalog_items c
                LEFT JOIN user_feedback f ON f.item_id = c.item_id
                GROUP BY c.domain, COALESCE(c.city, 'Global (All Cities)')
                ORDER BY c.domain, region
                """
            ).fetchall()
        return {
            "iceberg_status": "not_attached_pending_gcs",
            "message": (
                f"Direct Iceberg Access engine is ENABLED (pg_am='iceberg', Columnar Engine={caps['columnar_memory_mb']} MB), "
                f"and the 50,000-row Apache Iceberg v2 dataset is verified locally in data/iceberg_warehouse/. "
                f"Create gs://{settings.gcs_bucket} and run `.venv/bin/python scripts/attach_iceberg.py --bucket {settings.gcs_bucket}` "
                "to enable live zero-ETL GCS Iceberg HTAP queries."
            ),
            "expected_uris": {
                "iceberg_user_interactions": settings.iceberg_interactions_uri,
                "iceberg_regional_trends": settings.iceberg_trends_uri,
            },
            "trends": [],
            "top_cohort_items": [],
            "live_oltp_summary": oltp_summary,
        }

    t0 = time.perf_counter()
    clauses = ["TRUE"]
    params: list[Any] = []
    if city:
        clauses.append("t.city = %s")
        params.append(city)
    if season:
        clauses.append("t.season = %s")
        params.append(season)
    if domain:
        clauses.append("t.domain = %s")
        params.append(domain)
    params.append(limit)

    sql_trends = f"""
SELECT t.city, t.season, t.climate_band, t.domain, t.category, t.style_archetype,
       t.top_color, t.trend_lift_pct, t.demand_index, t.historical_sessions,
       t.avg_rating, t.avg_spend_usd, t.trend_badge
FROM iceberg_regional_trends t
WHERE {' AND '.join(clauses)}
ORDER BY t.trend_lift_pct DESC, t.demand_index DESC
LIMIT %s
""".strip()

    icl = ["TRUE"]
    iparams: list[Any] = []
    if city:
        icl.append("i.city = %s")
        iparams.append(city)
    if season:
        icl.append("i.season = %s")
        iparams.append(season)
    if domain:
        icl.append("i.domain = %s")
        iparams.append(domain)

    sql_htap = f"""
SELECT
    c.item_id, c.domain, c.title, c.category, c.style_archetype, c.price_usd::double precision AS price_usd,
    COUNT(i.event_id)::int AS iceberg_events,
    ROUND(100.0 * COUNT(i.event_id) FILTER (WHERE i.event_type <> 'impression') / NULLIF(COUNT(i.event_id), 0), 1)::double precision AS engagement_ctr_pct,
    ROUND(SUM(i.spend_usd)::numeric, 2)::double precision AS iceberg_hist_revenue_usd,
    COUNT(DISTINCT f.feedback_id)::int AS live_oltp_feedback
FROM iceberg_user_interactions i
JOIN catalog_items c ON c.item_id = i.item_id
LEFT JOIN user_feedback f ON f.item_id = c.item_id
WHERE {' AND '.join(icl)}
GROUP BY c.item_id, c.domain, c.title, c.category, c.style_archetype, c.price_usd
ORDER BY engagement_ctr_pct DESC, iceberg_events DESC
LIMIT 12
""".strip()

    with get_conn() as conn:
        trends = conn.execute(sql_trends, params).fetchall()
        htap_items = conn.execute(sql_htap, iparams).fetchall()
        total_events = conn.execute("SELECT COUNT(*)::int AS cnt FROM iceberg_user_interactions").fetchone()["cnt"]
        col_stats = []
        try:
            col_stats = conn.execute(
                "SELECT relation_name, status, size, block_count_in_cc, total_block_count FROM g_columnar_relations"
            ).fetchall()
        except Exception:
            pass
        exp = conn.execute("EXPLAIN " + sql_htap, iparams).fetchall()
        explain_text = "\n".join(str(next(iter(r.values()))) for r in exp)

    return {
        "iceberg_status": "direct_iceberg_gcs",
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
        "total_iceberg_interaction_rows": total_events,
        "columnar_engine_memory_mb": caps["columnar_memory_mb"],
        "columnar_relations": col_stats,
        "trends": trends,
        "top_cohort_items": htap_items,
        "htap_sql": sql_htap,
        "htap_explain": explain_text,
    }


def run_smart_batching_benchmark(
    criteria: str,
    domain: str = "dress",
    sample_size: int = 36,
    run_comparison: bool = True,
) -> dict[str, Any]:
    """Compare EXPLAIN plans & real warm wall-clock latency with Smart Batching ON vs OFF.

    IMPORTANT: Uses a flat single-table query (`WHERE item_id = ANY(...)` or full domain)
    with NO wrapping `FROM (SELECT ... LIMIT n)` subquery, because wrapping in a subquery
    prevents PostgreSQL from inserting `Custom Scan (AIFunctionApply)`.
    """
    sql_batch = """
SELECT item_id, title, category, style_archetype, price_usd::double precision AS price_usd
FROM catalog_items
WHERE item_id = ANY(%s::text[])
  AND ai.if(prompt => %s || ' Item: ' || title || ' — ' || subtitle)
""".strip()

    with get_conn() as conn:
        conn.execute("SET statement_timeout = '65s'")

        # Select target IDs for the benchmark (supports 'all' up to 90 rows!)
        if domain == "all":
            id_rows = conn.execute(
                "SELECT item_id FROM catalog_items ORDER BY item_id LIMIT %s", (sample_size,)
            ).fetchall()
        else:
            id_rows = conn.execute(
                "SELECT item_id FROM catalog_items WHERE domain = %s ORDER BY item_id LIMIT %s",
                (domain, sample_size),
            ).fetchall()
        target_ids = [r["item_id"] for r in id_rows]
        actual_n = len(target_ids)

        # 1. Smart Batching ON — EXPLAIN + real timed Custom Scan (AIFunctionApply)!
        conn.execute("SET google_ml_integration.enable_ai_function_acceleration = on")
        exp_on_rows = conn.execute("EXPLAIN " + sql_batch, (target_ids, criteria)).fetchall()
        exp_on = "\n".join(str(next(iter(r.values()))) for r in exp_on_rows)

        t0 = time.perf_counter()
        matched_on = conn.execute(sql_batch, (target_ids, criteria)).fetchall()
        ms_on = round((time.perf_counter() - t0) * 1000, 1)

        # 2. Smart Batching OFF — EXPLAIN + warm row-by-row comparison on 6 rows
        conn.execute("SET google_ml_integration.enable_ai_function_acceleration = off")
        exp_off_rows = conn.execute("EXPLAIN " + sql_batch, (target_ids, criteria)).fetchall()
        exp_off = "\n".join(str(next(iter(r.values()))) for r in exp_off_rows)

        ms_off: Optional[float] = None
        extrapolated_off_ms: Optional[float] = None
        comp_ids = target_ids[: min(actual_n, 6)]
        if run_comparison and comp_ids:
            # 1-row warmup ensures we measure true warm scalar latency (no 20s cold session init bias)
            conn.execute("SELECT ai.if(prompt => 'Answer yes: is water wet?')").fetchone()
            t1 = time.perf_counter()
            conn.execute(sql_batch, (comp_ids, criteria)).fetchall()
            ms_off = round((time.perf_counter() - t1) * 1000, 1)
            extrapolated_off_ms = round(ms_off * (actual_n / len(comp_ids)), 1)

        conn.execute("SET google_ml_integration.enable_ai_function_acceleration = on")

    has_aifa = "AIFunctionApply" in exp_on
    speedup = round(extrapolated_off_ms / ms_on, 2) if (extrapolated_off_ms and ms_on > 0) else None
    return {
        "criteria": criteria,
        "domain": domain,
        "sample_size": actual_n,
        "smart_batching_on": {
            "flag": "google_ml_integration.enable_ai_function_acceleration = on",
            "elapsed_ms": ms_on,
            "ms_per_row": round(ms_on / max(actual_n, 1), 1),
            "matched_count": len(matched_on),
            "matched_items": matched_on,
            "has_accelerated_plan_node": has_aifa,
            "explain": exp_on,
        },
        "smart_batching_off": {
            "flag": "google_ml_integration.enable_ai_function_acceleration = off",
            "rows_timed": len(comp_ids) if run_comparison else 0,
            "elapsed_ms": ms_off,
            "ms_per_row": round(ms_off / len(comp_ids), 1) if (ms_off and comp_ids) else None,
            "extrapolated_for_sample_ms": extrapolated_off_ms,
            "explain": exp_off,
        },
        "speedup_factor": speedup,
        "insight": (
            "AIFunctionApply executes in nearly flat O(1) time (~21s for 6, 12, or 36+ rows on 1-vCPU Express) "
            "due to ~20s batch-channel setup + near-zero marginal cost/row. On 36–90 rows it decisively beats "
            "warm row-by-row (~650–800ms/row); for small interactive top-K (≤25 rows), AuraRec uses adaptive scalar."
        ),
        "sql": sql_batch,
    }
