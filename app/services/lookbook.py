"""Precomputed Top-100 Lookbook, Travel-Aware Batch Engine, Try-On Cache & Audit Service.

Architecture:
- Heavy work (ScaNN + BM25 RRF + PostGIS + 50K Direct Iceberg HTAP + optional
  100-row AlloyDB Smart Batching `ai.if()`) runs AHEAD OF TIME per
  `(user_id, location/travel_context)` and stores ranked #1..#100 recommendations
  in `user_precomputed_recommendations` + full run audit in `recommendation_batch_jobs`.
- Browsing, switching users, switching trips, and filtering by selections read
  indexed rows straight from AlloyDB Express in ~10-40 ms!
- Clicking any photo opens the Virtual Try-On Studio powered by Vertex AI
  `gemini-3.1-flash-lite-image` (plus `gemini-3.1-flash-image` / `gemini-nano-banana-3`), cached in `virtual_tryon_history` (+ GCS `tryon/`).
- Every outbound online purchase/booking link click and interaction is logged in
  `user_activity_events`.
"""
from __future__ import annotations

import asyncio
import base64
from collections import OrderedDict
import html as html_lib
import json
import logging
import re
import time
import uuid
from datetime import date, datetime
from typing import Any, Optional

from app.config import get_settings
from app.db import get_conn
from app.models import DemographicsInput
from app.services.recommender import _sanitize_bm25_query
from app.services.shopping import build_purchase_links, infer_brand
from app.services.tryon import (
    compute_photo_hash,
    generate_virtual_tryon,
    load_static_image_bytes,
)
from app.services.weather import (
    DESTINATION_CATALOG,
    get_travel_weather_context,
    nearest_hub_city,
)
from app.services.vision import (
    compute_age_band,
    compute_fit_profile,
    infer_style_from_demographics,
)

logger = logging.getLogger(__name__)

# Fast in-memory LRU cache for immutable Virtual Try-On JPEGs (<1ms repeat serve on Cloud Run)
_TRYON_IMG_CACHE: OrderedDict[str, tuple[bytes, str]] = OrderedDict()
_TRYON_IMG_CACHE_MAX = 48


def _cache_tryon_img(tryon_id: str, data: bytes, mime: str) -> None:
    _TRYON_IMG_CACHE[tryon_id] = (data, mime)
    _TRYON_IMG_CACHE.move_to_end(tryon_id)
    while len(_TRYON_IMG_CACHE) > _TRYON_IMG_CACHE_MAX:
        _TRYON_IMG_CACHE.popitem(last=False)

# Color name -> hex swatch map for dynamic SVG card artwork
COLOR_HEX = {
    "emerald": "#059669", "forest green": "#065f46", "terracotta": "#c2410c",
    "rust": "#9a3412", "camel": "#b45309", "espresso": "#451a03",
    "warm ivory": "#f5f0e6", "ivory": "#f8f5ee", "cream": "#f3ead8",
    "olive": "#4d7c0f", "navy": "#1e3a8a", "burgundy": "#881337",
    "warm gold": "#d97706", "cobalt": "#1d4ed8", "sapphire": "#1e40af",
    "slate blue": "#475569", "charcoal": "#1f2937", "coral": "#ea580c",
    "crisp white": "#f8fafc", "soft white": "#f1f5f9", "sage": "#5f7d65",
    "teal": "#0d9488", "warm teal": "#0f766e", "turquoise": "#06b6d4",
    "dusty rose": "#be7b84", "blush": "#e5a3ad", "plum": "#581c87",
    "saffron": "#d97706", "mustard": "#ca8a04", "amber": "#d97706",
    "crimson": "#be123c", "ruby": "#9f1239", "lavender": "#8b7fb8",
    "pewter": "#64748b", "chocolate": "#5c3317",
}


def _json_val(v: Any, default: Any) -> Any:
    if v is None:
        return default
    if isinstance(v, (dict, list)):
        return v
    if isinstance(v, str):
        try:
            return json.loads(v)
        except Exception:
            return default
    return default


def _iso(v: Any) -> Optional[str]:
    if v is None:
        return None
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    return str(v)


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "trip").lower()).strip("-")
    return (s or "trip")[:36]


def _check_iceberg_ready(conn: Any) -> bool:
    try:
        rows = conn.execute(
            """
            SELECT c.relname
            FROM pg_class c
            JOIN pg_am a ON a.oid = c.relam
            WHERE a.amname = 'iceberg'
              AND c.relname IN ('iceberg_user_interactions', 'iceberg_regional_trends')
            """
        ).fetchall()
        return len(rows) >= 2
    except Exception:
        return False


def _serialize_profile(row: dict[str, Any], plans: list[dict[str, Any]], stats: dict[str, Any] | None = None) -> dict[str, Any]:
    extracted = dict(_json_val(row.get("extracted_prefs"), {}))
    has_custom_avatar = bool(extracted.pop("_custom_avatar_b64", None))
    avatar_url = f"/api/v1/lookbook/profiles/{row['user_id']}/avatar" if has_custom_avatar else (
        row.get("avatar_url") or "/static/assets/lookbook/avatars/avatar_maya.jpg"
    )
    return {
        "user_id": row["user_id"],
        "display_name": row.get("display_name") or row["user_id"].replace("-", " ").title(),
        "tagline": row.get("tagline") or f"{row.get('color_season') or 'Personal'} · {row.get('classified_style') or 'Smart Casual'}",
        "avatar_url": avatar_url,
        "has_custom_avatar": has_custom_avatar,
        "age": row.get("age"),
        "age_band": row.get("age_band") or "25-34",
        "height_cm": float(row["height_cm"]) if row.get("height_cm") is not None else None,
        "weight_kg": float(row["weight_kg"]) if row.get("weight_kg") is not None else None,
        "complexion": row.get("complexion") or row.get("undertone") or "neutral",
        "undertone": row.get("undertone") or "neutral",
        "color_season": row.get("color_season") or "Warm Autumn",
        "style_fit": row.get("style_fit") or "all",
        "fit_preference": row.get("fit_preference") or "tailored",
        "fit_profile": row.get("fit_profile") or "",
        "recommended_colors": list(row.get("recommended_colors") or []),
        "interests": list(row.get("interests") or []),
        "hobbies": list(row.get("hobbies") or []),
        "favorite_cuisines": list(row.get("favorite_cuisines") or []),
        "dietary_tags": list(row.get("dietary_tags") or []),
        "budget_tier": row.get("budget_tier"),
        "default_occasion": row.get("default_occasion") or "smart-casual dinner",
        "classified_style": row.get("classified_style") or "Smart Casual",
        "classified_cuisine": row.get("classified_cuisine") or "Spicy/Bold",
        "free_text_note": row.get("free_text_note") or "",
        "extracted_prefs": extracted,
        "home_city": row.get("home_city") or row.get("last_city") or "Austin, TX",
        "home_latitude": float(row["home_latitude"]) if row.get("home_latitude") is not None else 30.2672,
        "home_longitude": float(row["home_longitude"]) if row.get("home_longitude") is not None else -97.7431,
        "active_context_key": row.get("active_context_key") or "home",
        "updated_at": _iso(row.get("updated_at")),
        "travel_plans": plans,
        "stats": stats or {"tryons": 0, "link_clicks": 0, "batch_jobs": 0, "likes": 0},
    }


def _serialize_plan(r: dict[str, Any]) -> dict[str, Any]:
    return {
        "plan_id": r["plan_id"],
        "user_id": r["user_id"],
        "context_key": r["context_key"],
        "label": r["label"],
        "is_home": bool(r.get("is_home")),
        "city": r["city"],
        "nearest_hub_city": r["nearest_hub_city"],
        "latitude": float(r["latitude"]),
        "longitude": float(r["longitude"]),
        "radius_km": float(r.get("radius_km") or 25.0),
        "travel_start_date": _iso(r.get("travel_start_date")),
        "travel_end_date": _iso(r.get("travel_end_date")),
        "occasion": r.get("occasion") or "smart-casual dinner",
        "budget_tier": r.get("budget_tier"),
        "trip_notes": r.get("trip_notes") or "",
        "season": r.get("season") or "winter",
        "climate_band": r.get("climate_band") or "mild",
        "temperature_f": float(r["temperature_f"]) if r.get("temperature_f") is not None else None,
        "weather": _json_val(r.get("weather_json"), {}),
        "is_active": bool(r.get("is_active")),
        "top_k_count": int(r.get("top_k_count") or 0),
        "last_computed_at": _iso(r.get("last_computed_at")),
    }


def _load_profile_row(conn: Any, user_id: str) -> dict[str, Any]:
    row = conn.execute(
        """
        SELECT user_id, display_name, tagline, avatar_url, age, age_band,
               height_cm, weight_kg, complexion, undertone, color_season,
               style_fit, fit_preference, fit_profile, recommended_colors,
               interests, hobbies, favorite_cuisines, dietary_tags,
               budget_tier, default_occasion, classified_style, classified_cuisine,
               free_text_note, extracted_prefs, home_city, home_latitude,
               home_longitude, last_city, active_context_key,
               profile_embedding::text AS profile_embedding_txt, updated_at
        FROM user_profiles
        WHERE user_id = %s
        """,
        (user_id,),
    ).fetchone()
    if not row:
        raise ValueError(f"Profile '{user_id}' not found")
    return row


def list_profiles() -> dict[str, Any]:
    """List all lookbook user profiles (those with display_name or travel plans) in one fast call."""
    t0 = time.perf_counter()
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT user_id, display_name, tagline, avatar_url, age, age_band,
                   height_cm, weight_kg, complexion, undertone, color_season,
                   style_fit, fit_preference, fit_profile, recommended_colors,
                   interests, hobbies, favorite_cuisines, dietary_tags,
                   budget_tier, default_occasion, classified_style, classified_cuisine,
                   free_text_note, extracted_prefs, home_city, home_latitude,
                   home_longitude, last_city, active_context_key, updated_at
            FROM user_profiles
            WHERE display_name IS NOT NULL
               OR EXISTS (SELECT 1 FROM user_travel_plans tp WHERE tp.user_id = user_profiles.user_id)
            ORDER BY CASE user_id
                WHEN 'maya-patel' THEN 1
                WHEN 'aarav-sharma' THEN 2
                WHEN 'priya-nair' THEN 3
                WHEN 'liam-chen' THEN 4
                ELSE 5
            END, created_at ASC
            """
        ).fetchall()

        plan_rows = conn.execute(
            """
            SELECT * FROM user_travel_plans
            ORDER BY is_home DESC, travel_start_date ASC NULLS LAST, created_at ASC
            """
        ).fetchall()

        tryon_cnts = {
            r["user_id"]: int(r["cnt"])
            for r in conn.execute("SELECT user_id, COUNT(*) AS cnt FROM virtual_tryon_history GROUP BY user_id").fetchall()
        }
        click_cnts = {
            r["user_id"]: int(r["cnt"])
            for r in conn.execute(
                "SELECT user_id, COUNT(*) AS cnt FROM user_activity_events WHERE event_type IN ('purchase_link_click','booking_link_click') GROUP BY user_id"
            ).fetchall()
        }
        job_cnts = {
            r["user_id"]: int(r["cnt"])
            for r in conn.execute("SELECT user_id, COUNT(*) AS cnt FROM recommendation_batch_jobs GROUP BY user_id").fetchall()
        }
        like_cnts = {
            r["user_id"]: int(r["cnt"])
            for r in conn.execute(
                "SELECT user_id, COUNT(*) AS cnt FROM user_feedback WHERE event_type IN ('like','save','purchase') GROUP BY user_id"
            ).fetchall()
        }
        cat_total = int(conn.execute("SELECT COUNT(*) AS c FROM catalog_items").fetchone()["c"])
        precomp_total = int(conn.execute("SELECT COUNT(*) AS c FROM user_precomputed_recommendations").fetchone()["c"])

    plans_by_user: dict[str, list[dict[str, Any]]] = {}
    for pr in plan_rows:
        plans_by_user.setdefault(pr["user_id"], []).append(_serialize_plan(pr))

    profiles = [
        _serialize_profile(
            r,
            plans_by_user.get(r["user_id"], []),
            stats={
                "tryons": tryon_cnts.get(r["user_id"], 0),
                "link_clicks": click_cnts.get(r["user_id"], 0),
                "batch_jobs": job_cnts.get(r["user_id"], 0),
                "likes": like_cnts.get(r["user_id"], 0),
            },
        )
        for r in rows
    ]
    return {
        "profiles": profiles,
        "destinations": [
            {"city": d["city"], "latitude": d["lat"], "longitude": d["lon"], "nearest_hub_city": d["hub"]}
            for d in DESTINATION_CATALOG
        ],
        "totals": {
            "catalog_items": cat_total,
            "stored_recommendations": precomp_total,
            "profiles": len(profiles),
            "travel_plans": len(plan_rows),
        },
        "db_query_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def _build_rationale(
    row: dict[str, Any],
    profile: dict[str, Any],
    city: str,
    season: str,
    climate_band: str,
    occasion: str,
    avoid_allergens: list[str],
) -> tuple[str, list[str], bool]:
    """Build crisp personalized explanation, selection tags, and deterministic weather/allergen gate."""
    domain = row["domain"]
    colors = list(row.get("colors") or [])
    rec_colors = {c.lower() for c in (profile.get("recommended_colors") or [])}
    item_colors_l = {c.lower() for c in colors}
    matched_colors = [c for c in colors if c.lower() in rec_colors]
    climate_bands = list(row.get("climate_bands") or [])
    occasions = [o.lower() for o in (row.get("occasions") or [])]
    color_seasons = list(row.get("color_seasons") or [])
    dietary = [d.lower() for d in (row.get("dietary_tags") or [])]
    user_diet = [d.lower() for d in (profile.get("dietary_tags") or [])]
    user_cuisines = {c.lower() for c in (profile.get("favorite_cuisines") or [])}
    user_cs = profile.get("color_season") or "your"

    tags: list[str] = []
    passed = True
    parts: list[str] = []

    if climate_band in climate_bands:
        tags.append("weather-fit")
    elif domain == "dress" and (
        (climate_band == "cold" and "cold" not in climate_bands and "cool" not in climate_bands)
        or (climate_band == "hot" and "hot" not in climate_bands and "warm" not in climate_bands)
    ):
        passed = False

    if occasion.lower() in occasions:
        tags.append("occasion-match")

    if row.get("is_local_venue") and domain in ("food", "activity"):
        tags.append("local-nearby")

    lift = row.get("iceberg_trend_lift_pct")
    if lift is not None and float(lift) >= 25.0:
        tags.append("iceberg-surging")

    if domain == "dress":
        if user_cs in color_seasons or matched_colors:
            tags.append("palette-match")
        if matched_colors:
            parts.append(f"{', '.join(matched_colors[:2]).capitalize()} harmonizes with your {user_cs} palette")
        elif user_cs in color_seasons:
            parts.append(f"Curated for your {user_cs} ({profile.get('undertone') or 'balanced'}) undertone")
        else:
            parts.append(f"{row.get('style_archetype', 'Versatile')} {row.get('category', 'piece').lower()} matched to your taste")

        if climate_band in climate_bands:
            parts.append(f"well-suited for {climate_band} {season} weather in {city}")
        else:
            parts.append(f"best layered for {climate_band} {city} weather")

        if occasion.lower() in occasions:
            parts.append(f"ideal for {occasion}")
    elif domain == "food":
        # Check allergen conflict
        for al in avoid_allergens:
            if f"contains-{al.lower().rstrip('s')}" in dietary or f"contains-{al.lower()}" in dietary:
                passed = False
        if any("peanut" in a.lower() for a in avoid_allergens) and "contains-peanuts" in dietary:
            passed = False
        matched_diet = [d for d in user_diet if d in dietary]
        if matched_diet or passed:
            tags.append("dietary-safe")
        if (row.get("category") or "").lower() in user_cuisines:
            tags.append("favorite-cuisine")
            parts.append(f"Matches your favorite {row['category']} cuisine")
        else:
            parts.append(f"{row.get('category', 'Local')} ({row.get('style_archetype', '')}) pick")
        dist = row.get("distance_km")
        if row.get("is_local_venue") and dist is not None:
            parts.append(f"{float(dist):.1f} km away in {row.get('neighborhood') or row.get('city')}")
        elif row.get("city"):
            parts.append(f"signature inspiration in {row['city']}")
        if matched_diet:
            parts.append(f"supports {', '.join(matched_diet[:2])}")
    else:
        parts.append(f"{row.get('category', 'Local')} experience tailored to your interests")
        dist = row.get("distance_km")
        if row.get("is_local_venue") and dist is not None:
            parts.append(f"{float(dist):.1f} km away in {row.get('neighborhood') or row.get('city')}")
        elif row.get("city"):
            parts.append(f"cross-city inspiration in {row['city']}")
        if climate_band in climate_bands:
            parts.append(f"great for {climate_band} {season} days")

    if lift is not None and float(lift) > 0:
        parts.append(f"trending +{float(lift):.1f}% in {row.get('_hub_city', city)} {season}")

    joined = "; ".join(parts)
    rationale = (joined[0].upper() + joined[1:] + ".") if joined else "Matched to your stored AlloyDB profile."
    return rationale, tags, passed


def _build_query_texts(profile: dict[str, Any], plan: dict[str, Any]) -> tuple[str, str]:
    """Compose semantic & BM25 query strings from stored profile + active destination/travel plan."""
    colors = " ".join((profile.get("recommended_colors") or [])[:5])
    interests = " ".join((profile.get("interests") or [])[:5])
    hobbies = " ".join((profile.get("hobbies") or [])[:4])
    cuisines = " ".join((profile.get("favorite_cuisines") or [])[:4])
    diet = " ".join((profile.get("dietary_tags") or [])[:3])
    style_fit = profile.get("style_fit") or ""
    fit_pref = profile.get("fit_preference") or ""
    city = plan.get("city") or profile.get("home_city") or "Austin, TX"
    season = plan.get("season") or "winter"
    climate = plan.get("climate_band") or "mild"
    occasion = plan.get("occasion") or profile.get("default_occasion") or "smart-casual dinner"
    notes = f"{profile.get('free_text_note') or ''} {plan.get('trip_notes') or ''}".strip()

    semantic = (
        f"Lifestyle recommendations for {city} in {season} ({climate} weather), occasion: {occasion}. "
        f"Style: {profile.get('classified_style') or 'Smart Casual'}, {style_fit} {fit_pref}, "
        f"color season {profile.get('color_season') or 'Warm Autumn'} ({colors}). "
        f"Cuisines: {cuisines} ({profile.get('classified_cuisine') or ''}), dietary: {diet}. "
        f"Interests & hobbies: {interests} {hobbies}. Notes: {notes}"
    )
    bm25_raw = f"{colors} {cuisines} {interests} {hobbies} {climate} {season} {occasion} {city} {fit_pref}"
    return semantic[:900], _sanitize_bm25_query(bm25_raw)


def precompute_top_100(
    user_id: str,
    context_key: str = "home",
    trigger_reason: str = "manual_refresh",
    use_ai_smart_batching: bool = False,
    use_iceberg: bool = True,
    top_k: int = 100,
) -> dict[str, Any]:
    """Compute & persist ranked Top-100 recommendations for (user_id, context_key) in AlloyDB.

    Uses a single AlloyDB Express HTAP SQL query joining:
      - `catalog_items` (ScaNN vector similarity + pg_textsearch BM25 + PostGIS distance)
      - `iceberg_user_interactions` (50,000 GCS Parquet events, zero-ETL)
      - `iceberg_regional_trends` (1,560 GCS Parquet seasonal trends, zero-ETL)
      - `user_feedback` (live OLTP likes/saves/dismisses)
    And optionally applies AlloyDB Smart Batching (`AIFunctionApply`) `ai.if()` across all
    100 top items in ONE batched query (recording its real EXPLAIN plan in `recommendation_batch_jobs`).
    """
    t_start = time.perf_counter()
    job_id = f"batch-{uuid.uuid4().hex[:10]}"
    features_used = [
        "AlloyDB Express (PG 18.4)",
        "Precomputed Top-100 Store",
        "ScaNN Vector Search (gemini-embedding-2)",
        "Native BM25 (pg_textsearch)",
        "Reciprocal Rank Fusion (RRF)",
        "PostGIS Geodesic Distance",
        "Live OLTP Feedback Join",
    ]
    explain_summary: Optional[str] = None

    with get_conn() as conn:
        profile = _load_profile_row(conn, user_id)
        plan = conn.execute(
            "SELECT * FROM user_travel_plans WHERE user_id = %s AND context_key = %s",
            (user_id, context_key),
        ).fetchone()
        if not plan:
            raise ValueError(f"Travel/location context '{context_key}' not found for user '{user_id}'")

        city = plan["city"]
        hub_city = plan["nearest_hub_city"] or nearest_hub_city(float(plan["latitude"]), float(plan["longitude"]))[0]
        lat = float(plan["latitude"])
        lon = float(plan["longitude"])
        season = plan.get("season") or "winter"
        climate_band = plan.get("climate_band") or "mild"
        occasion = plan.get("occasion") or profile.get("default_occasion") or "smart-casual dinner"
        budget_tier = plan.get("budget_tier") or profile.get("budget_tier") or ""
        style_fit = (profile.get("style_fit") or "all").lower()
        color_season = profile.get("color_season") or "Warm Autumn"
        age_band = profile.get("age_band") or "25-34"
        rec_colors = [c.lower() for c in (profile.get("recommended_colors") or [])]
        fav_cuisines = [c.lower() for c in (profile.get("favorite_cuisines") or [])]
        user_diet = [d.lower() for d in (profile.get("dietary_tags") or [])]
        extracted = _json_val(profile.get("extracted_prefs"), {})
        avoid_allergens = [str(a).lower() for a in (extracted.get("avoid_allergens") or [])]
        if "nut-free" in user_diet and "peanuts" not in avoid_allergens:
            avoid_allergens.append("peanuts")

        sem_q, bm25_q = _build_query_texts(profile, plan)
        # Embed query via in-DB gemini-embedding-2 (and refresh profile_embedding when missing)
        qvec_row = conn.execute("SELECT aurarec_embed_text(%s)::text AS qvec", (sem_q,)).fetchone()
        qvec = qvec_row["qvec"]
        if not profile.get("profile_embedding_txt"):
            conn.execute(
                "UPDATE user_profiles SET profile_embedding = %s::vector, updated_at = now() WHERE user_id = %s",
                (qvec, user_id),
            )

        iceberg_active = bool(use_iceberg and _check_iceberg_ready(conn))
        if iceberg_active:
            features_used.extend(["Direct Iceberg Access (USING iceberg)", "Columnar Engine HTAP Join"])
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
            iceberg_params: list[Any] = [hub_city, season, age_band, color_season, hub_city, season]
        else:
            iceberg_ctes = """
iceberg_cohort AS (
    SELECT NULL::text AS item_id, 0::int AS iceberg_interactions, NULL::double precision AS cohort_ctr WHERE FALSE
),
iceberg_trend AS (
    SELECT NULL::text AS domain, NULL::text AS category, NULL::text AS style_archetype,
           NULL::double precision AS trend_lift_pct, NULL::text AS trend_badge WHERE FALSE
),"""
            iceberg_params = []

        # Single unified HTAP SQL query scoring ALL catalog items (120 rows)
        sql_score = f"""
WITH vec AS (
    SELECT
        c.item_id,
        (1.0 - (c.embedding <=> %s::vector))::double precision AS vec_sim,
        ROW_NUMBER() OVER (ORDER BY c.embedding <=> %s::vector ASC) AS r_vec
    FROM catalog_items c
    WHERE c.embedding IS NOT NULL
),
kw AS (
    SELECT
        c.item_id,
        GREATEST(0.0, -(c.search_document <@> to_bm25query(%s, 'idx_catalog_bm25')))::double precision AS bm25_score,
        ROW_NUMBER() OVER (ORDER BY c.search_document <@> to_bm25query(%s, 'idx_catalog_bm25') ASC) AS r_kw
    FROM catalog_items c
),
{iceberg_ctes}
live_fb AS (
    SELECT
        item_id,
        SUM(
            (CASE WHEN user_id = %s THEN 1.6 ELSE 0.6 END) *
            (CASE event_type
                WHEN 'purchase' THEN 0.018
                WHEN 'save'     THEN 0.012
                WHEN 'like'     THEN 0.009
                WHEN 'click'    THEN 0.003
                WHEN 'dismiss'  THEN -0.028
                ELSE 0.0
            END)
        )::double precision AS fb_boost
    FROM user_feedback
    GROUP BY item_id
),
scored AS (
    SELECT
        c.item_id, c.domain, c.title, c.subtitle, c.description,
        c.category, c.style_archetype, c.price_tier, c.price_usd,
        c.style_fit, c.colors, c.color_seasons, c.climate_bands,
        c.occasions, c.tags, c.dietary_tags, c.city, c.neighborhood,
        c.latitude, c.longitude, c.rating, c.image_accent, c.image_url,
        c.brand, c.purchase_links,
        COALESCE(v.vec_sim, 0.0)::double precision AS scann_similarity,
        COALESCE(k.bm25_score, 0.0)::double precision AS bm25_score,
        (
            COALESCE(1.0 / (40.0 + v.r_vec), 0.0)
            + COALESCE(0.70 / (40.0 + k.r_kw), 0.0)
        )::double precision AS rrf_score,
        CASE
            WHEN c.domain = 'dress' THEN TRUE
            WHEN c.city = %s THEN TRUE
            WHEN c.location IS NOT NULL AND ST_DWithin(
                c.location,
                ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
                %s
            ) THEN TRUE
            ELSE FALSE
        END AS is_local_venue,
        CASE
            WHEN c.location IS NOT NULL THEN ROUND(
                (ST_Distance(
                    c.location,
                    ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography
                ) / 1000.0)::numeric, 2
            )::double precision
            ELSE NULL
        END AS distance_km,
        ic.cohort_ctr AS iceberg_cohort_ctr,
        COALESCE(ic.iceberg_interactions, 0)::int AS iceberg_interactions,
        it.trend_lift_pct AS iceberg_trend_lift_pct,
        it.trend_badge AS iceberg_trend_badge,
        COALESCE(GREATEST(-0.025, LEAST(0.022, fb.fb_boost)), 0.0)::double precision AS live_feedback_boost,
        (
            -- Style-fit demographic match (dress)
            CASE
                WHEN c.domain = 'dress' AND %s IN ('menswear', 'womenswear') AND c.style_fit = %s THEN 0.022
                WHEN c.domain = 'dress' AND c.style_fit IN ('unisex', 'all') THEN 0.014
                WHEN c.domain = 'dress' AND %s IN ('menswear', 'womenswear') AND c.style_fit <> %s THEN -0.026
                ELSE 0.0
            END
            -- Destination proximity boost (food & activities in target city rise to the top!)
            + CASE
                WHEN c.domain IN ('food', 'activity') AND c.city = %s THEN 0.030
                WHEN c.domain IN ('food', 'activity') AND c.city = %s THEN 0.022
                WHEN c.domain IN ('food', 'activity') THEN -0.018
                ELSE 0.008
            END
            -- Climate / seasonal fit for current or future travel date
            + CASE WHEN %s = ANY(c.climate_bands) THEN 0.016 ELSE -0.010 END
            -- Occasion alignment
            + CASE WHEN %s = ANY(c.occasions) THEN 0.010 ELSE 0.0 END
            -- Color season + recommended palette overlap
            + CASE WHEN c.domain = 'dress' AND %s = ANY(c.color_seasons) THEN 0.012 ELSE 0.0 END
            + CASE WHEN c.domain = 'dress' AND c.colors && %s::text[] THEN 0.010 ELSE 0.0 END
            -- Favorite cuisine + dietary alignment
            + CASE WHEN c.domain = 'food' AND lower(c.category) = ANY(%s::text[]) THEN 0.014 ELSE 0.0 END
            + CASE WHEN c.domain = 'food' AND c.dietary_tags && %s::text[] THEN 0.006 ELSE 0.0 END
            + CASE WHEN c.domain = 'food' AND %s AND 'contains-peanuts' = ANY(c.dietary_tags) THEN -0.040 ELSE 0.0 END
            -- Optional budget tier preference
            + CASE WHEN %s <> '' AND c.price_tier = %s THEN 0.006 ELSE 0.0 END
            -- Historical Direct Iceberg cohort CTR + seasonal trend lift
            + COALESCE(ic.cohort_ctr * 0.012, 0.0)
            + COALESCE(GREATEST(-0.003, LEAST(0.012, it.trend_lift_pct / 5500.0)), 0.0)
            -- Live OLTP user feedback boost
            + COALESCE(GREATEST(-0.025, LEAST(0.022, fb.fb_boost)), 0.0)
            -- Rating quality tie-breaker
            + ((COALESCE(c.rating, 4.7) - 4.5) * 0.008)
        )::double precision AS context_boost
    FROM catalog_items c
    LEFT JOIN vec v ON v.item_id = c.item_id
    LEFT JOIN kw k ON k.item_id = c.item_id
    LEFT JOIN iceberg_cohort ic ON ic.item_id = c.item_id
    LEFT JOIN iceberg_trend it
      ON it.domain = c.domain AND it.category = c.category AND it.style_archetype = c.style_archetype
    LEFT JOIN live_fb fb ON fb.item_id = c.item_id
)
SELECT *, (rrf_score + context_boost + (scann_similarity * 0.025))::double precision AS raw_score
FROM scored
ORDER BY raw_score DESC, rating DESC, item_id ASC
"""
        radius_m = float(plan.get("radius_km") or 25.0) * 1000.0
        avoid_peanuts = any("peanut" in a for a in avoid_allergens)
        params: list[Any] = [
            qvec, qvec,
            bm25_q or "casual stylish local", bm25_q or "casual stylish local",
            *iceberg_params,
            user_id,
            hub_city, lon, lat, radius_m,
            lon, lat,
            style_fit, style_fit, style_fit, style_fit,
            city, hub_city,
            climate_band,
            occasion.lower(),
            color_season,
            rec_colors or ["__none__"],
            fav_cuisines or ["__none__"],
            user_diet or ["__none__"],
            avoid_peanuts,
            budget_tier.lower(), budget_tier.lower(),
        ]
        all_rows = conn.execute(sql_score, tuple(params)).fetchall()
        items_evaluated = len(all_rows)
        limit_k = min(max(1, top_k), 100, items_evaluated)
        top_rows = all_rows[:limit_k]

        # Optional: Full 100-row AlloyDB Express Smart Batching `ai.if()`!
        # This is the ideal offline batch workload for `AIFunctionApply` (~21s flat for 100 rows!).
        ai_if_map: dict[str, bool] = {}
        smart_batch_executed = False
        if use_ai_smart_batching and top_rows:
            top_ids = [r["item_id"] for r in top_rows]
            batch_prompt = (
                f"Evaluate if this item is a genuinely good fit for a {profile.get('age_band') or '25-34'} "
                f"{style_fit} user ({color_season} palette, avoids {', '.join(avoid_allergens) or 'none'}) "
                f"visiting {city} in {season} ({climate_band} weather) for {occasion}. "
                f"Return true if climate-appropriate, allergen-safe, and on-vibe. Item: "
            )
            batch_model = get_settings().alloydb_llm_model or "gemini-4-neon"
            sql_batch_ai = (
                "SELECT item_id FROM catalog_items "
                "WHERE item_id = ANY(%s::text[]) "
                "AND ai.if(model_id => %s, prompt => %s || domain || ': ' || title || ' — ' || subtitle "
                "|| ' [climate=' || array_to_string(climate_bands, ',') "
                "|| ', dietary=' || array_to_string(dietary_tags, ',') || ']')"
            )
            try:
                conn.execute("SET google_ml_integration.enable_ai_function_acceleration = on")
                exp_rows = conn.execute("EXPLAIN " + sql_batch_ai, (top_ids, batch_model, batch_prompt)).fetchall()
                explain_summary = "\n".join(str(next(iter(er.values()))) for er in exp_rows[:8])
                passed_rows = conn.execute(sql_batch_ai, (top_ids, batch_model, batch_prompt)).fetchall()
                passed_set = {r["item_id"] for r in passed_rows}
                for iid in top_ids:
                    ai_if_map[iid] = iid in passed_set
                smart_batch_executed = True
                features_used.extend([f"ai.if({batch_model}) 100-Row Smart Batch", "Custom Scan (AIFunctionApply)"])
            except Exception as exc:
                logger.warning("Smart-batch ai.if() skipped on precompute: %s", exc)
                explain_summary = f"Smart Batching skipped: {str(exc)[:180]}"

        # Compute final_score, normalized 0-100 score_pct, rationale, selection_tags & purchase links
        enriched: list[dict[str, Any]] = []
        total_iceberg_events = 0
        for r in top_rows:
            r_dict = dict(r)
            r_dict["_hub_city"] = hub_city
            total_iceberg_events += int(r_dict.get("iceberg_interactions") or 0)
            rationale, tags, det_passed = _build_rationale(
                r_dict, profile, city, season, climate_band, occasion, avoid_allergens
            )
            if r_dict["item_id"] in ai_if_map:
                ai_passed = ai_if_map[r_dict["item_id"]]
                if ai_passed:
                    tags.append("ai-verified")
            else:
                ai_passed = det_passed

            raw = float(r_dict.get("raw_score") or 0.0)
            if r_dict["item_id"] in ai_if_map:
                raw += 0.012 if ai_passed else -0.015

            links = _json_val(r_dict.get("purchase_links"), [])
            if not links:
                links = build_purchase_links(r_dict, target_city=city)

            r_dict["_final_score"] = round(raw, 6)
            r_dict["_ai_if_passed"] = ai_passed
            r_dict["_rationale"] = rationale
            r_dict["_tags"] = list(dict.fromkeys(tags))
            r_dict["_links"] = links
            enriched.append(r_dict)

        # Re-sort after optional Smart Batch ai.if() adjustment and normalize score_pct (52..99)
        enriched.sort(key=lambda x: (x["_final_score"], float(x.get("rating") or 4.7)), reverse=True)
        if enriched:
            hi = enriched[0]["_final_score"]
            lo = enriched[-1]["_final_score"]
            span = max(hi - lo, 0.001)
            for item in enriched:
                norm = (item["_final_score"] - lo) / span
                # Smooth editorial match score: top rank ~98, rank 100 ~52
                item["_score_pct"] = int(round(52 + norm * 46))
                item["_ai_rank_score"] = round(5.2 + norm * 4.6, 1)

        elapsed_ms = round((time.perf_counter() - t_start) * 1000, 1)

        # 1. Insert batch job record
        conn.execute(
            """
            INSERT INTO recommendation_batch_jobs (
                job_id, user_id, context_key, city, season, climate_band, occasion,
                trigger_reason, items_evaluated, top_k_stored, used_smart_batching,
                used_ai_functions, used_iceberg_htap, iceberg_events_matched,
                explain_summary, features_used, elapsed_ms, status, completed_at
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s,
                %s, %s::text[], %s, 'completed', now()
            )
            """,
            (
                job_id, user_id, context_key, city, season, climate_band, occasion,
                trigger_reason, items_evaluated, len(enriched), smart_batch_executed,
                smart_batch_executed, iceberg_active, total_iceberg_events,
                explain_summary, features_used, elapsed_ms,
            ),
        )

        # 2. Replace stored Top 100 for (user_id, context_key) in a single multi-row INSERT
        conn.execute(
            "DELETE FROM user_precomputed_recommendations WHERE user_id = %s AND context_key = %s",
            (user_id, context_key),
        )
        if enriched:
            domain_counters = {"dress": 0, "food": 0, "activity": 0}
            value_placeholders: list[str] = []
            flat_params: list[Any] = []
            for rank_idx, it in enumerate(enriched, start=1):
                dom = it["domain"]
                domain_counters[dom] = domain_counters.get(dom, 0) + 1
                value_placeholders.append(
                    "(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::text[],%s::jsonb,%s,now())"
                )
                flat_params.extend([
                    user_id, context_key, rank_idx, domain_counters[dom],
                    it["item_id"], dom, city, season, climate_band, occasion,
                    bool(it.get("is_local_venue")),
                    float(it["distance_km"]) if it.get("distance_km") is not None else None,
                    round(float(it.get("scann_similarity") or 0.0), 4),
                    round(float(it.get("bm25_score") or 0.0), 4),
                    round(float(it.get("rrf_score") or 0.0), 5),
                    round(float(it.get("context_boost") or 0.0), 5),
                    float(it["iceberg_cohort_ctr"]) if it.get("iceberg_cohort_ctr") is not None else None,
                    int(it.get("iceberg_interactions") or 0),
                    float(it["iceberg_trend_lift_pct"]) if it.get("iceberg_trend_lift_pct") is not None else None,
                    it.get("iceberg_trend_badge"),
                    round(float(it.get("live_feedback_boost") or 0.0), 5),
                    bool(it["_ai_if_passed"]),
                    float(it["_ai_rank_score"]),
                    it["_rationale"],
                    float(it["_final_score"]),
                    int(it["_score_pct"]),
                    it["_tags"] or ["recommended"],
                    json.dumps(it["_links"]),
                    job_id,
                ])
            conn.execute(
                """
                INSERT INTO user_precomputed_recommendations (
                    user_id, context_key, rank_position, domain_rank,
                    item_id, domain, city, season, climate_band, occasion,
                    is_local_venue, distance_km, scann_similarity, bm25_score,
                    rrf_score, context_boost, iceberg_cohort_ctr, iceberg_interactions,
                    iceberg_trend_lift_pct, iceberg_trend_badge, live_feedback_boost,
                    ai_if_passed, ai_rank_score, ai_rationale, final_score,
                    score_pct, selection_tags, purchase_links, batch_job_id, computed_at
                ) VALUES """ + ", ".join(value_placeholders),
                tuple(flat_params),
            )

        # 3. Update plan metadata + record audit event
        conn.execute(
            """
            UPDATE user_travel_plans
            SET top_k_count = %s, last_computed_at = now(), updated_at = now()
            WHERE user_id = %s AND context_key = %s
            """,
            (len(enriched), user_id, context_key),
        )
        conn.execute(
            """
            INSERT INTO user_activity_events (user_id, context_key, event_type, metadata)
            VALUES (%s, %s, 'batch_precompute', %s::jsonb)
            """,
            (
                user_id, context_key,
                json.dumps({
                    "job_id": job_id, "city": city, "season": season,
                    "climate_band": climate_band, "occasion": occasion,
                    "trigger_reason": trigger_reason, "top_k_stored": len(enriched),
                    "smart_batching": smart_batch_executed, "elapsed_ms": elapsed_ms,
                }),
            ),
        )

    return {
        "job_id": job_id,
        "user_id": user_id,
        "context_key": context_key,
        "city": city,
        "nearest_hub_city": hub_city,
        "season": season,
        "climate_band": climate_band,
        "occasion": occasion,
        "trigger_reason": trigger_reason,
        "items_evaluated": items_evaluated,
        "top_k_stored": len(enriched),
        "used_smart_batching": smart_batch_executed,
        "used_iceberg_htap": iceberg_active,
        "iceberg_events_matched": total_iceberg_events,
        "explain_summary": explain_summary,
        "features_used": features_used,
        "elapsed_ms": elapsed_ms,
        "top_3_preview": [
            {"rank": i + 1, "item_id": x["item_id"], "domain": x["domain"], "title": x["title"], "score_pct": x["_score_pct"]}
            for i, x in enumerate(enriched[:3])
        ],
    }


def get_precomputed_recommendations(
    user_id: str,
    context_key: Optional[str] = None,
    domain: Optional[str] = None,
    price_tier: Optional[str] = None,
    occasion: Optional[str] = None,
    color: Optional[str] = None,
    selection_tag: Optional[str] = None,
    style_fit_only: bool = False,
    local_only: bool = False,
    ai_passed_only: bool = False,
    iceberg_surging_only: bool = False,
    q: Optional[str] = None,
    sort_by: str = "rank",
    limit: int = 100,
    offset: int = 0,
) -> dict[str, Any]:
    """INSTANT (<15-40ms) read of stored Top-100 recommendations for (user_id, context_key)."""
    t0 = time.perf_counter()
    with get_conn() as conn:
        profile = _load_profile_row(conn, user_id)
        plans = conn.execute(
            """
            SELECT * FROM user_travel_plans
            WHERE user_id = %s
            ORDER BY is_home DESC, travel_start_date ASC NULLS LAST, created_at ASC
            """,
            (user_id,),
        ).fetchall()
        ctx = context_key or profile.get("active_context_key") or "home"
        active_plan = next((p for p in plans if p["context_key"] == ctx), None)
        if not active_plan and plans:
            active_plan = plans[0]
            ctx = active_plan["context_key"]

        # Summary facet counts over the full stored Top 100
        counts_row = conn.execute(
            """
            SELECT
                COUNT(*)::int AS total_stored,
                COUNT(*) FILTER (WHERE domain = 'dress')::int AS dress_cnt,
                COUNT(*) FILTER (WHERE domain = 'food')::int AS food_cnt,
                COUNT(*) FILTER (WHERE domain = 'activity')::int AS activity_cnt,
                COUNT(*) FILTER (WHERE is_local_venue)::int AS local_cnt,
                COUNT(*) FILTER (WHERE ai_if_passed IS TRUE)::int AS ai_passed_cnt,
                COUNT(*) FILTER (WHERE iceberg_trend_lift_pct >= 25.0)::int AS surging_cnt,
                COUNT(*) FILTER (WHERE 'palette-match' = ANY(selection_tags))::int AS palette_cnt,
                COUNT(*) FILTER (WHERE 'weather-fit' = ANY(selection_tags))::int AS weather_cnt,
                MAX(computed_at) AS last_computed_at,
                (SELECT COUNT(DISTINCT item_id)::int FROM virtual_tryon_history WHERE user_id = %s) AS tryon_ready
            FROM user_precomputed_recommendations
            WHERE user_id = %s AND context_key = %s
            """,
            (user_id, user_id, ctx),
        ).fetchone()

        # Filtered query over stored Top 100
        where = ["r.user_id = %s", "r.context_key = %s"]
        params: list[Any] = [user_id, ctx]

        if domain and domain in ("dress", "food", "activity"):
            where.append("r.domain = %s")
            params.append(domain)
        if price_tier and price_tier in ("budget", "moderate", "upscale", "luxury"):
            where.append("c.price_tier = %s")
            params.append(price_tier)
        if occasion:
            where.append("%s = ANY(c.occasions)")
            params.append(occasion.lower().strip())
        if color:
            where.append("%s = ANY(c.colors)")
            params.append(color.lower().strip())
        if selection_tag:
            where.append("%s = ANY(r.selection_tags)")
            params.append(selection_tag.strip())
        if style_fit_only and (profile.get("style_fit") in ("menswear", "womenswear")):
            where.append("(r.domain <> 'dress' OR c.style_fit IN (%s, 'unisex', 'all'))")
            params.append(profile["style_fit"])
        if local_only:
            where.append("r.is_local_venue = TRUE")
        if ai_passed_only:
            where.append("r.ai_if_passed IS TRUE")
        if iceberg_surging_only:
            where.append("r.iceberg_trend_lift_pct >= 25.0")
        if q and q.strip():
            like_q = f"%{q.strip().lower()}%"
            where.append(
                "(lower(c.title) LIKE %s OR lower(c.subtitle) LIKE %s OR lower(c.category) LIKE %s "
                "OR lower(COALESCE(c.city,'')) LIKE %s OR lower(array_to_string(c.colors,' ')) LIKE %s)"
            )
            params.extend([like_q, like_q, like_q, like_q, like_q])

        order_map = {
            "rank": "r.rank_position ASC",
            "score": "r.final_score DESC, r.rank_position ASC",
            "ai_rank": "COALESCE(r.ai_rank_score, 0) DESC, r.rank_position ASC",
            "price_asc": "COALESCE(c.price_usd, 9999) ASC, r.rank_position ASC",
            "price_desc": "COALESCE(c.price_usd, 0) DESC, r.rank_position ASC",
            "distance": "COALESCE(r.distance_km, 99999) ASC, r.rank_position ASC",
            "trend": "COALESCE(r.iceberg_trend_lift_pct, -999) DESC, r.rank_position ASC",
        }
        order_sql = order_map.get(sort_by, "r.rank_position ASC")
        lim = min(max(1, limit), 100)
        off = max(0, offset)

        rows = conn.execute(
            f"""
            SELECT
                r.rank_position, r.domain_rank, r.item_id, r.domain,
                r.city AS target_city, r.season, r.climate_band, r.occasion,
                r.is_local_venue, r.distance_km, r.scann_similarity, r.bm25_score,
                r.rrf_score, r.iceberg_cohort_ctr, r.iceberg_interactions,
                r.iceberg_trend_lift_pct, r.iceberg_trend_badge, r.live_feedback_boost,
                r.ai_if_passed, r.ai_rank_score, r.ai_rationale, r.final_score,
                r.score_pct, r.selection_tags, r.purchase_links, r.batch_job_id,
                r.computed_at,
                c.title, c.subtitle, c.description, c.category, c.style_archetype,
                c.price_tier, c.price_usd, c.style_fit, c.colors, c.color_seasons,
                c.climate_bands, c.occasions, c.tags, c.dietary_tags,
                c.city AS item_city, c.neighborhood, c.latitude, c.longitude,
                c.rating, c.image_accent, c.image_url, c.brand,
                (
                    SELECT t.tryon_id FROM virtual_tryon_history t
                    WHERE t.user_id = r.user_id AND t.item_id = r.item_id
                    ORDER BY t.created_at DESC LIMIT 1
                ) AS cached_tryon_id,
                (
                    SELECT f.event_type FROM user_feedback f
                    WHERE f.user_id = r.user_id AND f.item_id = r.item_id
                    ORDER BY f.created_at DESC LIMIT 1
                ) AS last_feedback,
                COUNT(*) OVER()::int AS _total_matched
            FROM user_precomputed_recommendations r
            JOIN catalog_items c ON c.item_id = r.item_id
            WHERE {' AND '.join(where)}
            ORDER BY {order_sql}
            LIMIT %s OFFSET %s
            """,
            tuple([*params, lim, off]),
        ).fetchall()

        total_matched = int(rows[0]["_total_matched"]) if rows else 0

        # Latest batch job for this context
        latest_job = conn.execute(
            """
            SELECT job_id, trigger_reason, items_evaluated, top_k_stored,
                   used_smart_batching, used_ai_functions, used_iceberg_htap,
                   iceberg_events_matched, explain_summary, features_used,
                   elapsed_ms, completed_at
            FROM recommendation_batch_jobs
            WHERE user_id = %s AND context_key = %s
            ORDER BY completed_at DESC
            LIMIT 1
            """,
            (user_id, ctx),
        ).fetchone()

        tryon_ready = int(counts_row.get("tryon_ready") or 0)

    db_ms = round((time.perf_counter() - t0) * 1000, 1)

    items = []
    for r in rows:
        links = _json_val(r.get("purchase_links"), [])
        if not links:
            links = build_purchase_links({**r, "city": r.get("item_city")}, target_city=r.get("target_city"))
        img_url = r.get("image_url") or f"/api/v1/lookbook/item-card/{r['item_id']}.svg"
        tid = r.get("cached_tryon_id")
        items.append({
            "rank_position": int(r["rank_position"]),
            "domain_rank": int(r["domain_rank"]),
            "item_id": r["item_id"],
            "domain": r["domain"],
            "title": r["title"],
            "subtitle": r["subtitle"],
            "description": r["description"],
            "brand": r.get("brand") or infer_brand({**r, "city": r.get("item_city")}),
            "category": r["category"],
            "style_archetype": r["style_archetype"],
            "style_fit": r.get("style_fit") or "all",
            "price_tier": r["price_tier"],
            "price_usd": float(r["price_usd"]) if r.get("price_usd") is not None else None,
            "rating": float(r["rating"]) if r.get("rating") is not None else 4.8,
            "image_accent": r.get("image_accent") or "#10b981",
            "image_url": img_url,
            "has_real_photo": bool(r.get("image_url") and not str(r.get("image_url")).endswith(".svg")),
            "colors": list(r.get("colors") or []),
            "color_seasons": list(r.get("color_seasons") or []),
            "climate_bands": list(r.get("climate_bands") or []),
            "occasions": list(r.get("occasions") or []),
            "dietary_tags": list(r.get("dietary_tags") or []),
            "item_city": r.get("item_city"),
            "neighborhood": r.get("neighborhood"),
            "is_local_venue": bool(r.get("is_local_venue")),
            "distance_km": float(r["distance_km"]) if r.get("distance_km") is not None else None,
            "scann_similarity": float(r.get("scann_similarity") or 0.0),
            "bm25_score": float(r.get("bm25_score") or 0.0),
            "rrf_score": float(r.get("rrf_score") or 0.0),
            "iceberg_cohort_ctr": float(r["iceberg_cohort_ctr"]) if r.get("iceberg_cohort_ctr") is not None else None,
            "iceberg_interactions": int(r.get("iceberg_interactions") or 0),
            "iceberg_trend_lift_pct": float(r["iceberg_trend_lift_pct"]) if r.get("iceberg_trend_lift_pct") is not None else None,
            "iceberg_trend_badge": r.get("iceberg_trend_badge"),
            "live_feedback_boost": float(r.get("live_feedback_boost") or 0.0),
            "ai_if_passed": bool(r["ai_if_passed"]) if r.get("ai_if_passed") is not None else True,
            "ai_rank_score": float(r["ai_rank_score"]) if r.get("ai_rank_score") is not None else None,
            "ai_rationale": r.get("ai_rationale") or "",
            "final_score": float(r.get("final_score") or 0.0),
            "score_pct": int(r.get("score_pct") or 75),
            "selection_tags": list(r.get("selection_tags") or []),
            "purchase_links": links,
            "has_cached_tryon": bool(tid),
            "cached_tryon_id": tid,
            "cached_tryon_url": f"/api/v1/lookbook/try-on/{tid}/image" if tid else None,
            "last_feedback": r.get("last_feedback"),
            "computed_at": _iso(r.get("computed_at")),
        })

    job_out = None
    if latest_job:
        job_out = {
            **dict(latest_job),
            "features_used": list(latest_job.get("features_used") or []),
            "elapsed_ms": float(latest_job.get("elapsed_ms") or 0.0),
            "completed_at": _iso(latest_job.get("completed_at")),
        }

    return {
        "source": "alloydb_precomputed_top100",
        "db_query_ms": db_ms,
        "profile": _serialize_profile(profile, [_serialize_plan(p) for p in plans]),
        "active_plan": _serialize_plan(active_plan) if active_plan else None,
        "counts": {
            "total_stored": int(counts_row["total_stored"] or 0),
            "total_matched": total_matched,
            "returned": len(items),
            "dress": int(counts_row["dress_cnt"] or 0),
            "food": int(counts_row["food_cnt"] or 0),
            "activity": int(counts_row["activity_cnt"] or 0),
            "local": int(counts_row["local_cnt"] or 0),
            "ai_passed": int(counts_row["ai_passed_cnt"] or 0),
            "surging": int(counts_row["surging_cnt"] or 0),
            "palette_match": int(counts_row["palette_cnt"] or 0),
            "weather_fit": int(counts_row["weather_cnt"] or 0),
            "tryon_ready": tryon_ready,
            "last_computed_at": _iso(counts_row["last_computed_at"]),
        },
        "latest_batch_job": job_out,
        "items": items,
    }


async def upsert_travel_plan_and_precompute(
    *,
    user_id: str,
    city: str,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    travel_start_date: Optional[str] = None,
    travel_end_date: Optional[str] = None,
    occasion: str = "smart-casual dinner",
    budget_tier: Optional[str] = None,
    trip_notes: str = "",
    label: Optional[str] = None,
    is_home: bool = False,
    context_key: Optional[str] = None,
    activate: bool = True,
    use_ai_smart_batching: bool = False,
) -> dict[str, Any]:
    """Update current home location OR plan a future trip, then recompute & store fresh Top 100."""
    # Resolve lat/lon from destination catalog if omitted
    matched = next((d for d in DESTINATION_CATALOG if d["city"].lower() == city.strip().lower()), None)
    lat = float(latitude) if latitude is not None else (matched["lat"] if matched else 30.2672)
    lon = float(longitude) if longitude is not None else (matched["lon"] if matched else -97.7431)

    weather, hub_city = await get_travel_weather_context(
        lat, lon, city_hint=city.strip(), travel_start_date=None if is_home else travel_start_date
    )

    if is_home:
        ctx_key = "home"
        plan_label = label or f"Home · {city.strip()}"
        trigger = "location_change"
    else:
        date_tag = (travel_start_date or "")[:7].replace("-", "")
        ctx_key = context_key or f"trip-{_slugify(city.split(',')[0])}{('-' + date_tag) if date_tag else ''}"
        plan_label = label or f"Trip · {city.strip()}"
        trigger = "future_travel"

    plan_id = f"{user_id}::{ctx_key}"
    weather_dict = weather.model_dump()

    with get_conn() as conn:
        _load_profile_row(conn, user_id)  # validate exists
        if activate:
            conn.execute("UPDATE user_travel_plans SET is_active = FALSE WHERE user_id = %s", (user_id,))
        conn.execute(
            """
            INSERT INTO user_travel_plans (
                plan_id, user_id, context_key, label, is_home,
                city, nearest_hub_city, latitude, longitude, radius_km,
                travel_start_date, travel_end_date, occasion, budget_tier,
                trip_notes, season, climate_band, temperature_f, weather_json,
                is_active, updated_at
            ) VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, 25.0,
                %s::date, %s::date, %s, %s,
                %s, %s, %s, %s, %s::jsonb,
                %s, now()
            )
            ON CONFLICT (user_id, context_key) DO UPDATE SET
                label             = EXCLUDED.label,
                city              = EXCLUDED.city,
                nearest_hub_city  = EXCLUDED.nearest_hub_city,
                latitude          = EXCLUDED.latitude,
                longitude         = EXCLUDED.longitude,
                travel_start_date = EXCLUDED.travel_start_date,
                travel_end_date   = EXCLUDED.travel_end_date,
                occasion          = EXCLUDED.occasion,
                budget_tier       = EXCLUDED.budget_tier,
                trip_notes        = EXCLUDED.trip_notes,
                season            = EXCLUDED.season,
                climate_band      = EXCLUDED.climate_band,
                temperature_f     = EXCLUDED.temperature_f,
                weather_json      = EXCLUDED.weather_json,
                is_active         = EXCLUDED.is_active,
                updated_at        = now()
            """,
            (
                plan_id, user_id, ctx_key, plan_label, is_home,
                city.strip(), hub_city, lat, lon,
                travel_start_date or None, travel_end_date or None,
                occasion or "smart-casual dinner", budget_tier or None,
                trip_notes or "", weather.season, weather.climate_band,
                weather.temperature_f, json.dumps(weather_dict),
                activate,
            ),
        )
        if is_home:
            conn.execute(
                """
                UPDATE user_profiles
                SET home_city = %s, home_latitude = %s, home_longitude = %s,
                    last_city = %s,
                    last_location = ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
                    active_context_key = CASE WHEN %s THEN 'home' ELSE active_context_key END,
                    updated_at = now()
                WHERE user_id = %s
                """,
                (city.strip(), lat, lon, city.strip(), lon, lat, activate, user_id),
            )
        elif activate:
            conn.execute(
                "UPDATE user_profiles SET active_context_key = %s, updated_at = now() WHERE user_id = %s",
                (ctx_key, user_id),
            )
        conn.execute(
            """
            INSERT INTO user_activity_events (user_id, context_key, event_type, metadata)
            VALUES (%s, %s, %s, %s::jsonb)
            """,
            (
                user_id, ctx_key,
                "location_change" if is_home else "travel_plan_created",
                json.dumps({
                    "city": city.strip(), "travel_start_date": travel_start_date,
                    "travel_end_date": travel_end_date, "occasion": occasion,
                    "season": weather.season, "climate_band": weather.climate_band,
                    "temperature_f": weather.temperature_f, "weather_source": weather.source,
                }),
            ),
        )

    batch = await asyncio.to_thread(
        precompute_top_100,
        user_id=user_id,
        context_key=ctx_key,
        trigger_reason=trigger,
        use_ai_smart_batching=use_ai_smart_batching,
        use_iceberg=True,
        top_k=100,
    )
    return {
        "status": "updated_and_precomputed",
        "context_key": ctx_key,
        "label": plan_label,
        "weather": weather_dict,
        "nearest_hub_city": hub_city,
        "batch_job": batch,
    }


async def upsert_user_profile_and_precompute(payload: dict[str, Any]) -> dict[str, Any]:
    """Create or update a user's stored demographic profile & recompute active Top 100."""
    display_name = (payload.get("display_name") or "").strip() or "Custom User"
    user_id = (payload.get("user_id") or "").strip() or _slugify(display_name)

    age = payload.get("age")
    height_cm = payload.get("height_cm")
    weight_kg = payload.get("weight_kg")
    complexion = (payload.get("complexion") or "warm-olive").strip()
    style_fit = (payload.get("style_fit") or "all").strip().lower()
    fit_pref = (payload.get("fit_preference") or "tailored").strip().lower()
    demo = DemographicsInput(
        age=age, height_cm=height_cm, weight_kg=weight_kg,
        complexion=complexion, fit_preference=fit_pref, style_fit=style_fit,
    )
    age_band = compute_age_band(age)
    fit_profile, _ = compute_fit_profile(demo)
    style_inf = infer_style_from_demographics(demo, payload.get("free_text_note") or "")
    color_season = payload.get("color_season") or style_inf.color_season
    undertone = payload.get("undertone") or style_inf.undertone
    rec_colors = payload.get("recommended_colors") or style_inf.recommended_colors

    home_city = (payload.get("home_city") or "Austin, TX").strip()
    matched = next((d for d in DESTINATION_CATALOG if d["city"].lower() == home_city.lower()), None)
    lat = float(payload["home_latitude"]) if payload.get("home_latitude") is not None else (matched["lat"] if matched else 30.2672)
    lon = float(payload["home_longitude"]) if payload.get("home_longitude") is not None else (matched["lon"] if matched else -97.7431)

    interests = [s.strip() for s in (payload.get("interests") or []) if s.strip()]
    hobbies = [s.strip() for s in (payload.get("hobbies") or []) if s.strip()]
    cuisines = [s.strip() for s in (payload.get("favorite_cuisines") or []) if s.strip()]
    dietary = [s.strip() for s in (payload.get("dietary_tags") or []) if s.strip()]
    occasion = (payload.get("default_occasion") or "smart-casual dinner").strip()
    budget = payload.get("budget_tier") or None
    note = (payload.get("free_text_note") or "").strip()
    default_avatar = (
        "/static/assets/lookbook/avatars/avatar_aarav.jpg"
        if style_fit == "menswear"
        else "/static/assets/lookbook/avatars/avatar_maya.jpg"
    )
    tagline = payload.get("tagline") or f"{color_season} · {fit_pref.title()} {style_fit.title() if style_fit != 'all' else 'Style'}"

    with get_conn() as conn:
        existing = conn.execute(
            "SELECT avatar_url, extracted_prefs, active_context_key FROM user_profiles WHERE user_id = %s",
            (user_id,),
        ).fetchone()
        avatar_url = payload.get("avatar_url") or (existing["avatar_url"] if existing and existing.get("avatar_url") else default_avatar)
        prev_ext = _json_val(existing["extracted_prefs"], {}) if existing else {}
        extracted = {**prev_ext, "preferred_colors": rec_colors[:4], "cuisines": cuisines[:4]}
        active_ctx = (existing["active_context_key"] if existing and existing.get("active_context_key") else "home")

        conn.execute(
            """
            INSERT INTO user_profiles (
                user_id, display_name, tagline, avatar_url,
                age, age_band, height_cm, weight_kg, complexion, undertone, color_season,
                style_fit, fit_preference, fit_profile, recommended_colors,
                interests, hobbies, favorite_cuisines, dietary_tags,
                budget_tier, default_occasion, free_text_note, extracted_prefs,
                home_city, home_latitude, home_longitude, last_city,
                last_location, active_context_key, profile_embedding, updated_at
            ) VALUES (
                %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s::text[],
                %s::text[], %s::text[], %s::text[], %s::text[],
                %s, %s, %s, %s::jsonb,
                %s, %s, %s, %s,
                ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography, %s, NULL, now()
            )
            ON CONFLICT (user_id) DO UPDATE SET
                display_name       = EXCLUDED.display_name,
                tagline            = EXCLUDED.tagline,
                avatar_url         = EXCLUDED.avatar_url,
                age                = EXCLUDED.age,
                age_band           = EXCLUDED.age_band,
                height_cm          = EXCLUDED.height_cm,
                weight_kg          = EXCLUDED.weight_kg,
                complexion         = EXCLUDED.complexion,
                undertone          = EXCLUDED.undertone,
                color_season       = EXCLUDED.color_season,
                style_fit          = EXCLUDED.style_fit,
                fit_preference     = EXCLUDED.fit_preference,
                fit_profile        = EXCLUDED.fit_profile,
                recommended_colors = EXCLUDED.recommended_colors,
                interests          = EXCLUDED.interests,
                hobbies            = EXCLUDED.hobbies,
                favorite_cuisines  = EXCLUDED.favorite_cuisines,
                dietary_tags       = EXCLUDED.dietary_tags,
                budget_tier        = EXCLUDED.budget_tier,
                default_occasion   = EXCLUDED.default_occasion,
                free_text_note     = EXCLUDED.free_text_note,
                extracted_prefs    = EXCLUDED.extracted_prefs,
                home_city          = EXCLUDED.home_city,
                home_latitude      = EXCLUDED.home_latitude,
                home_longitude     = EXCLUDED.home_longitude,
                last_city          = EXCLUDED.last_city,
                last_location      = EXCLUDED.last_location,
                profile_embedding  = NULL,
                updated_at         = now()
            """,
            (
                user_id, display_name, tagline, avatar_url,
                age, age_band, height_cm, weight_kg, complexion, undertone, color_season,
                style_fit, fit_pref, fit_profile, rec_colors,
                interests, hobbies, cuisines, dietary,
                budget, occasion, note, json.dumps(extracted),
                home_city, lat, lon, home_city, lon, lat, active_ctx,
            ),
        )
        conn.execute(
            "INSERT INTO user_activity_events (user_id, context_key, event_type, metadata) VALUES (%s, %s, 'profile_updated', %s::jsonb)",
            (user_id, active_ctx, json.dumps({"display_name": display_name, "home_city": home_city, "color_season": color_season})),
        )

    # Ensure home plan exists & recompute Top 100
    res = await upsert_travel_plan_and_precompute(
        user_id=user_id,
        city=home_city,
        latitude=lat,
        longitude=lon,
        occasion=occasion,
        budget_tier=budget,
        trip_notes=note[:200],
        is_home=True,
        activate=(active_ctx == "home"),
        use_ai_smart_batching=bool(payload.get("use_ai_smart_batching")),
    )
    return {"user_id": user_id, "display_name": display_name, "color_season": color_season, **res}


def save_custom_avatar(user_id: str, raw_bytes: bytes) -> dict[str, Any]:
    """Store a normalized custom portrait JPEG on user_profiles for instant Virtual Try-On."""
    import io
    from PIL import Image

    with Image.open(io.BytesIO(raw_bytes)) as im:
        im = im.convert("RGB")
        im.thumbnail((640, 840), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=85, optimize=True)
        norm_bytes = buf.getvalue()
    b64 = base64.b64encode(norm_bytes).decode("ascii")

    with get_conn() as conn:
        row = _load_profile_row(conn, user_id)
        ext = dict(_json_val(row.get("extracted_prefs"), {}))
        ext["_custom_avatar_b64"] = b64
        conn.execute(
            "UPDATE user_profiles SET extracted_prefs = %s::jsonb, updated_at = now() WHERE user_id = %s",
            (json.dumps(ext), user_id),
        )
        conn.execute(
            "INSERT INTO user_activity_events (user_id, event_type, metadata) VALUES (%s, 'avatar_uploaded', %s::jsonb)",
            (user_id, json.dumps({"size_kb": round(len(norm_bytes) / 1024, 1)})),
        )
    return {
        "user_id": user_id,
        "avatar_url": f"/api/v1/lookbook/profiles/{user_id}/avatar?v={int(time.time())}",
        "size_kb": round(len(norm_bytes) / 1024, 1),
    }


def get_profile_avatar_bytes(user_id: str) -> bytes | None:
    with get_conn() as conn:
        row = _load_profile_row(conn, user_id)
    ext = _json_val(row.get("extracted_prefs"), {})
    if ext.get("_custom_avatar_b64"):
        return base64.b64decode(ext["_custom_avatar_b64"])
    return load_static_image_bytes(row.get("avatar_url") or "/static/assets/lookbook/avatars/avatar_maya.jpg")


def activate_context(user_id: str, context_key: str) -> dict[str, Any]:
    with get_conn() as conn:
        plan = conn.execute(
            "SELECT * FROM user_travel_plans WHERE user_id = %s AND context_key = %s",
            (user_id, context_key),
        ).fetchone()
        if not plan:
            raise ValueError(f"Context '{context_key}' not found for '{user_id}'")
        conn.execute("UPDATE user_travel_plans SET is_active = FALSE WHERE user_id = %s", (user_id,))
        conn.execute(
            "UPDATE user_travel_plans SET is_active = TRUE WHERE user_id = %s AND context_key = %s",
            (user_id, context_key),
        )
        conn.execute(
            "UPDATE user_profiles SET active_context_key = %s, updated_at = now() WHERE user_id = %s",
            (context_key, user_id),
        )
        conn.execute(
            "INSERT INTO user_activity_events (user_id, context_key, event_type, metadata) VALUES (%s, %s, 'location_switched', %s::jsonb)",
            (user_id, context_key, json.dumps({"city": plan["city"], "label": plan["label"]})),
        )
    return {"status": "activated", "user_id": user_id, "context_key": context_key, "city": plan["city"]}


def delete_travel_plan(user_id: str, context_key: str) -> dict[str, Any]:
    if context_key == "home":
        raise ValueError("Cannot delete home location; update it instead.")
    with get_conn() as conn:
        conn.execute(
            "DELETE FROM user_precomputed_recommendations WHERE user_id = %s AND context_key = %s",
            (user_id, context_key),
        )
        conn.execute(
            "DELETE FROM user_travel_plans WHERE user_id = %s AND context_key = %s",
            (user_id, context_key),
        )
        conn.execute(
            "UPDATE user_profiles SET active_context_key = 'home' WHERE user_id = %s AND active_context_key = %s",
            (user_id, context_key),
        )
        conn.execute(
            "UPDATE user_travel_plans SET is_active = TRUE WHERE user_id = %s AND context_key = 'home'",
            (user_id,),
        )
    return {"status": "deleted", "user_id": user_id, "context_key": context_key}


async def run_virtual_tryon(
    *,
    user_id: str,
    item_id: str,
    context_key: Optional[str] = None,
    backdrop: str = "destination",
    image_model: Optional[str] = None,
    force_regenerate: bool = False,
    custom_photo_bytes: bytes | None = None,
) -> dict[str, Any]:
    """Generate (or return cached) Virtual Try-On image of user wearing selected catalog item.

    All PostgreSQL I/O executes via `asyncio.to_thread` so the async event loop stays
    completely responsive for concurrent static/image requests.
    """
    t0 = time.perf_counter()

    def _lookup_and_check_cache() -> dict[str, Any]:
        with get_conn() as conn:
            profile = conn.execute(
                """
                SELECT user_id, display_name, avatar_url, color_season, undertone,
                       style_fit, fit_preference, home_city, default_occasion,
                       active_context_key, extracted_prefs
                FROM user_profiles WHERE user_id = %s
                """,
                (user_id,),
            ).fetchone()
            if not profile:
                raise ValueError(f"Profile '{user_id}' not found")
            item = conn.execute(
                """
                SELECT item_id, domain, title, subtitle, description, category,
                       style_archetype, style_fit, price_tier, price_usd, colors,
                       city, neighborhood, latitude, longitude, image_accent,
                       image_url, brand, purchase_links
                FROM catalog_items WHERE item_id = %s
                """,
                (item_id,),
            ).fetchone()
            if not item:
                raise ValueError(f"Item '{item_id}' not found")
            ctx = context_key or profile.get("active_context_key") or "home"
            plan = conn.execute(
                "SELECT city, climate_band, occasion FROM user_travel_plans WHERE user_id = %s AND context_key = %s",
                (user_id, ctx),
            ).fetchone()

            city = (plan["city"] if plan else None) or profile.get("home_city") or "Austin, TX"
            climate_band = (plan["climate_band"] if plan else None) or "mild"
            occasion = (plan["occasion"] if plan else None) or profile.get("default_occasion") or "smart-casual dinner"

            ext = _json_val(profile.get("extracted_prefs"), {})
            if custom_photo_bytes:
                photo_bytes = custom_photo_bytes
                src_label = "uploaded_photo"
            elif ext.get("_custom_avatar_b64"):
                photo_bytes = base64.b64decode(ext["_custom_avatar_b64"])
                src_label = f"/api/v1/lookbook/profiles/{user_id}/avatar"
            else:
                src_label = profile.get("avatar_url") or "/static/assets/lookbook/avatars/avatar_maya.jpg"
                photo_bytes = load_static_image_bytes(src_label)
            if not photo_bytes:
                raise ValueError("No portrait photo available for user")

            cache_key_scope = f"{backdrop}:{city if backdrop == 'destination' else 'studio'}:{image_model or 'default'}"
            photo_hash = compute_photo_hash(photo_bytes, backdrop=cache_key_scope)

            if not force_regenerate:
                cached = conn.execute(
                    """
                    SELECT tryon_id, model_used, style_note, result_gcs_uri, cache_hits, elapsed_ms, created_at
                    FROM virtual_tryon_history
                    WHERE user_id = %s AND item_id = %s
                      AND (photo_hash = %s OR (%s AND source_photo_url = %s))
                    ORDER BY (photo_hash = %s) DESC, created_at DESC
                    LIMIT 1
                    """,
                    (user_id, item_id, photo_hash, bool(not custom_photo_bytes and backdrop == "destination"), src_label, photo_hash),
                ).fetchone()
                if cached:
                    conn.execute(
                        "UPDATE virtual_tryon_history SET cache_hits = cache_hits + 1 WHERE tryon_id = %s",
                        (cached["tryon_id"],),
                    )
                    conn.execute(
                        """
                        INSERT INTO user_activity_events (user_id, context_key, item_id, event_type, metadata)
                        VALUES (%s, %s, %s, 'tryon_cache_view', %s::jsonb)
                        """,
                        (user_id, ctx, item_id, json.dumps({"tryon_id": cached["tryon_id"], "city": city})),
                    )
                    links = _json_val(item.get("purchase_links"), []) or build_purchase_links(dict(item), target_city=city)
                    return {
                        "hit": True,
                        "response": {
                            "tryon_id": cached["tryon_id"],
                            "cached": True,
                            "cache_hits": int(cached["cache_hits"] or 0) + 1,
                            "image_url": f"/api/v1/lookbook/try-on/{cached['tryon_id']}/image",
                            "source_photo_url": src_label if src_label.startswith("/") else profile.get("avatar_url"),
                            "item_image_url": item.get("image_url") or f"/api/v1/lookbook/item-card/{item_id}.svg",
                            "item_id": item_id,
                            "item_title": item["title"],
                            "brand": item.get("brand") or infer_brand(dict(item)),
                            "price_usd": float(item["price_usd"]) if item.get("price_usd") is not None else None,
                            "city": city,
                            "backdrop": backdrop,
                            "model_used": cached["model_used"],
                            "style_note": cached.get("style_note") or "",
                            "gcs_uri": cached.get("result_gcs_uri"),
                            "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
                            "original_gen_ms": float(cached.get("elapsed_ms") or 0.0),
                            "purchase_links": links,
                            "created_at": _iso(cached.get("created_at")),
                        },
                    }
            return {
                "hit": False,
                "profile": dict(profile),
                "item": dict(item),
                "ctx": ctx,
                "city": city,
                "climate_band": climate_band,
                "occasion": occasion,
                "photo_bytes": photo_bytes,
                "src_label": src_label,
                "photo_hash": photo_hash,
            }

    lookup = await asyncio.to_thread(_lookup_and_check_cache)
    if lookup["hit"]:
        return lookup["response"]

    profile = lookup["profile"]
    item = lookup["item"]
    ctx = lookup["ctx"]
    city = lookup["city"]
    src_label = lookup["src_label"]
    photo_hash = lookup["photo_hash"]

    # Cache miss -> call Vertex AI Gemini Image (default: gemini-3.1-flash-lite-image)
    tryon_id = f"tryon-{uuid.uuid4().hex[:12]}"
    gen = await generate_virtual_tryon(
        tryon_id=tryon_id,
        user_photo_bytes=lookup["photo_bytes"],
        item=item,
        user_profile=profile,
        city=city,
        climate_band=lookup["climate_band"],
        occasion=lookup["occasion"],
        backdrop=backdrop,
        image_model=image_model,
    )
    _cache_tryon_img(tryon_id, gen["jpeg_bytes"], gen["mime_type"])

    def _save_generated() -> None:
        with get_conn() as conn:
            conn.execute(
                """
                INSERT INTO virtual_tryon_history (
                    tryon_id, user_id, item_id, context_key, city, photo_hash,
                    source_photo_url, result_gcs_uri, result_image_b64, mime_type,
                    model_used, style_note, prompt_used, cache_hits, elapsed_ms
                ) VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s, 0, %s
                )
                """,
                (
                    tryon_id, user_id, item_id, ctx, city, photo_hash,
                    src_label, gen["gcs_uri"], gen["image_b64"], gen["mime_type"],
                    gen["model_used"], gen["style_note"], gen["prompt_used"], gen["elapsed_ms"],
                ),
            )
            conn.execute(
                """
                INSERT INTO user_activity_events (user_id, context_key, item_id, event_type, metadata)
                VALUES (%s, %s, %s, 'tryon_generate', %s::jsonb)
                """,
                (
                    user_id, ctx, item_id,
                    json.dumps({"tryon_id": tryon_id, "model": gen["model_used"], "city": city, "backdrop": backdrop, "elapsed_ms": gen["elapsed_ms"]}),
                ),
            )

    await asyncio.to_thread(_save_generated)

    links = _json_val(item.get("purchase_links"), []) or build_purchase_links(item, target_city=city)
    return {
        "tryon_id": tryon_id,
        "cached": False,
        "cache_hits": 0,
        "image_url": f"/api/v1/lookbook/try-on/{tryon_id}/image",
        "source_photo_url": src_label if src_label.startswith("/") else profile.get("avatar_url"),
        "item_image_url": item.get("image_url") or f"/api/v1/lookbook/item-card/{item_id}.svg",
        "item_id": item_id,
        "item_title": item["title"],
        "brand": item.get("brand") or infer_brand(item),
        "price_usd": float(item["price_usd"]) if item.get("price_usd") is not None else None,
        "city": city,
        "backdrop": backdrop,
        "model_used": gen["model_used"],
        "style_note": gen["style_note"],
        "gcs_uri": gen["gcs_uri"],
        "elapsed_ms": gen["elapsed_ms"],
        "purchase_links": links,
        "created_at": datetime.utcnow().isoformat() + "Z",
    }


def get_tryon_image_bytes(tryon_id: str) -> tuple[bytes, str] | None:
    if tryon_id in _TRYON_IMG_CACHE:
        _TRYON_IMG_CACHE.move_to_end(tryon_id)
        return _TRYON_IMG_CACHE[tryon_id]
    with get_conn() as conn:
        row = conn.execute(
            "SELECT result_image_b64, result_gcs_uri, mime_type FROM virtual_tryon_history WHERE tryon_id = %s",
            (tryon_id,),
        ).fetchone()
    if not row:
        return None
    mime = row.get("mime_type") or "image/jpeg"
    if row.get("result_image_b64"):
        data = base64.b64decode(row["result_image_b64"])
        _cache_tryon_img(tryon_id, data, mime)
        return data, mime
    gcs_uri = row.get("result_gcs_uri")
    if gcs_uri and gcs_uri.startswith("gs://"):
        try:
            from google.cloud import storage

            bucket_name, blob_path = gcs_uri[5:].split("/", 1)
            data = storage.Client().bucket(bucket_name).blob(blob_path).download_as_bytes()
            _cache_tryon_img(tryon_id, data, mime)
            return data, mime
        except Exception:
            return None
    return None


def record_activity_event(
    *,
    user_id: str,
    event_type: str,
    context_key: Optional[str] = None,
    item_id: Optional[str] = None,
    retailer_name: Optional[str] = None,
    outbound_url: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Record photo clicks, shopping link clicks, selection filters, etc. in AlloyDB."""
    with get_conn() as conn:
        row = conn.execute(
            """
            INSERT INTO user_activity_events (
                user_id, context_key, item_id, event_type, retailer_name, outbound_url, metadata
            ) VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
            RETURNING event_id, created_at
            """,
            (user_id, context_key, item_id, event_type, retailer_name, outbound_url, json.dumps(metadata or {})),
        ).fetchone()
        # Outbound purchase clicks also gently record an OLTP 'click' signal in user_feedback
        if item_id and event_type in ("purchase_link_click", "booking_link_click"):
            try:
                conn.execute(
                    """
                    INSERT INTO user_feedback (user_id, item_id, event_type, comment, ai_sentiment)
                    VALUES (%s, %s, 'click', %s, 'positive')
                    """,
                    (user_id, item_id, f"Clicked {retailer_name or 'retailer'} link from Lookbook"),
                )
            except Exception:
                pass
    return {"event_id": int(row["event_id"]), "status": "recorded", "created_at": _iso(row["created_at"])}


def get_user_activity_dashboard(user_id: str, limit: int = 30) -> dict[str, Any]:
    """Return full recorded audit dashboard: Batch Jobs, Try-On Gallery, Link Clicks & Feedback."""
    t0 = time.perf_counter()
    with get_conn() as conn:
        jobs = conn.execute(
            """
            SELECT job_id, context_key, city, season, climate_band, occasion,
                   trigger_reason, items_evaluated, top_k_stored, used_smart_batching,
                   used_iceberg_htap, iceberg_events_matched, explain_summary,
                   features_used, elapsed_ms, status, completed_at
            FROM recommendation_batch_jobs
            WHERE user_id = %s
            ORDER BY completed_at DESC LIMIT %s
            """,
            (user_id, limit),
        ).fetchall()

        tryons = conn.execute(
            """
            SELECT t.tryon_id, t.item_id, t.context_key, t.city, t.model_used,
                   t.style_note, t.result_gcs_uri, t.cache_hits, t.elapsed_ms, t.created_at,
                   c.title, c.category, c.price_usd, c.domain, c.purchase_links
            FROM virtual_tryon_history t
            JOIN catalog_items c ON c.item_id = t.item_id
            WHERE t.user_id = %s
            ORDER BY t.created_at DESC LIMIT %s
            """,
            (user_id, limit),
        ).fetchall()

        events = conn.execute(
            """
            SELECT e.event_id, e.context_key, e.item_id, e.event_type,
                   e.retailer_name, e.outbound_url, e.metadata, e.created_at,
                   c.title AS item_title, c.domain AS item_domain
            FROM user_activity_events e
            LEFT JOIN catalog_items c ON c.item_id = e.item_id
            WHERE e.user_id = %s
            ORDER BY e.created_at DESC LIMIT %s
            """,
            (user_id, limit * 2),
        ).fetchall()

        feedback = conn.execute(
            """
            SELECT f.feedback_id, f.item_id, f.event_type, f.rating, f.comment,
                   f.ai_sentiment, f.created_at, c.title AS item_title, c.domain
            FROM user_feedback f
            JOIN catalog_items c ON c.item_id = f.item_id
            WHERE f.user_id = %s
            ORDER BY f.created_at DESC LIMIT %s
            """,
            (user_id, limit),
        ).fetchall()

        summary = conn.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM user_precomputed_recommendations WHERE user_id = %s)::int AS stored_recs,
                (SELECT COUNT(*) FROM user_travel_plans WHERE user_id = %s)::int AS travel_plans,
                (SELECT COUNT(*) FROM recommendation_batch_jobs WHERE user_id = %s)::int AS batch_jobs,
                (SELECT COUNT(*) FROM virtual_tryon_history WHERE user_id = %s)::int AS tryons,
                (SELECT COUNT(*) FROM user_activity_events WHERE user_id = %s AND event_type IN ('purchase_link_click','booking_link_click'))::int AS link_clicks,
                (SELECT COUNT(*) FROM user_activity_events WHERE user_id = %s)::int AS total_events
            """,
            (user_id, user_id, user_id, user_id, user_id, user_id),
        ).fetchone()

    return {
        "user_id": user_id,
        "db_query_ms": round((time.perf_counter() - t0) * 1000, 1),
        "summary": dict(summary),
        "batch_jobs": [
            {**dict(j), "features_used": list(j.get("features_used") or []), "elapsed_ms": float(j.get("elapsed_ms") or 0), "completed_at": _iso(j.get("completed_at"))}
            for j in jobs
        ],
        "tryons": [
            {
                "tryon_id": t["tryon_id"],
                "item_id": t["item_id"],
                "title": t["title"],
                "category": t["category"],
                "domain": t["domain"],
                "price_usd": float(t["price_usd"]) if t.get("price_usd") is not None else None,
                "city": t.get("city"),
                "context_key": t.get("context_key"),
                "model_used": t["model_used"],
                "style_note": t.get("style_note") or "",
                "gcs_uri": t.get("result_gcs_uri"),
                "cache_hits": int(t.get("cache_hits") or 0),
                "elapsed_ms": float(t.get("elapsed_ms") or 0),
                "image_url": f"/api/v1/lookbook/try-on/{t['tryon_id']}/image",
                "purchase_links": _json_val(t.get("purchase_links"), []),
                "created_at": _iso(t.get("created_at")),
            }
            for t in tryons
        ],
        "events": [
            {**dict(e), "metadata": _json_val(e.get("metadata"), {}), "created_at": _iso(e.get("created_at"))}
            for e in events
        ],
        "feedback": [
            {**dict(f), "created_at": _iso(f.get("created_at"))}
            for f in feedback
        ],
    }


def render_item_svg(item_id: str) -> str:
    """Render a crisp, editorial, color-accurate SVG card for items without a raster photo."""
    with get_conn() as conn:
        item = conn.execute(
            "SELECT item_id, domain, title, category, style_archetype, colors, image_accent, city, brand, price_usd FROM catalog_items WHERE item_id = %s",
            (item_id,),
        ).fetchone()
    if not item:
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 560"><rect width="480" height="560" fill="#121826"/></svg>'

    domain = item["domain"]
    accent = item.get("image_accent") or "#10b981"
    colors = list(item.get("colors") or [])
    c1 = COLOR_HEX.get(colors[0].lower(), accent) if colors else accent
    c2 = COLOR_HEX.get(colors[1].lower(), "#f1f5f9") if len(colors) > 1 else "#e2e8f0"
    c3 = COLOR_HEX.get(colors[2].lower(), "#334155") if len(colors) > 2 else "#1e293b"
    cat = html_lib.escape((item.get("category") or domain).upper()[:24])
    brand = html_lib.escape((item.get("brand") or infer_brand(dict(item)))[:28])
    sub = html_lib.escape((item.get("city") or item.get("style_archetype") or "")[:28])
    cat_l = (item.get("category") or "").lower()
    title_l = (item.get("title") or "").lower()

    if domain == "dress":
        if any(k in cat_l or k in title_l for k in ("dress", "gown", "anarkali", "sundress", "kaftan")):
            silhouette = f"""
            <path d="M196,125 C208,148 272,148 284,125 L322,158 L298,195 L276,178 L272,248 L334,422 C288,438 192,438 146,422 L208,248 L204,178 L182,195 L158,158 Z"
                  fill="{c1}" stroke="rgba(255,255,255,0.28)" stroke-width="2.5"/>
            <path d="M206,248 Q240,260 274,248" fill="none" stroke="{c2}" stroke-width="6" stroke-linecap="round"/>
            <path d="M214,132 L240,192 L266,132" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="2"/>
            """
        elif any(k in cat_l or k in title_l for k in ("coat", "jacket", "blazer", "suit", "trench", "parka", "bomber", "overshirt", "shacket")):
            silhouette = f"""
            <path d="M192,126 L240,164 L288,126 L342,162 L362,310 L320,316 L306,214 L302,374 L178,374 L174,214 L160,316 L118,310 L138,162 Z"
                  fill="{c1}" stroke="rgba(255,255,255,0.26)" stroke-width="2.5"/>
            <polygon points="210,138 240,242 270,138" fill="{c2}" opacity="0.92"/>
            <path d="M192,126 L240,242 L288,126" fill="none" stroke="rgba(0,0,0,0.28)" stroke-width="3"/>
            <rect x="190" y="374" width="44" height="58" rx="4" fill="{c3}" opacity="0.9"/>
            <rect x="246" y="374" width="44" height="58" rx="4" fill="{c3}" opacity="0.9"/>
            <circle cx="240" cy="272" r="4.5" fill="{c2}"/>
            <circle cx="240" cy="308" r="4.5" fill="{c2}"/>
            """
        else:
            silhouette = f"""
            <path d="M194,132 C210,152 270,152 286,132 L338,168 L314,226 L286,208 L286,298 L194,298 L194,208 L166,226 L142,168 Z"
                  fill="{c1}" stroke="rgba(255,255,255,0.26)" stroke-width="2.5"/>
            <path d="M194,302 L286,302 L302,430 L248,430 L240,348 L232,430 L178,430 Z"
                  fill="{c2}" stroke="rgba(255,255,255,0.2)" stroke-width="2"/>
            <line x1="240" y1="148" x2="240" y2="215" stroke="rgba(255,255,255,0.25)" stroke-width="2"/>
            """
        hanger = '<path d="M240,94 C240,80 258,78 256,92 C255,99 240,104 240,112 L192,130 M240,112 L288,130" fill="none" stroke="rgba(255,255,255,0.45)" stroke-width="3" stroke-linecap="round"/>'
        art = hanger + silhouette
        swatches = "".join(
            f'<circle cx="{240 - (min(len(colors),4)-1)*14 + i*28}" cy="466" r="8" fill="{COLOR_HEX.get(cl.lower(), accent)}" stroke="#fff" stroke-width="1.5"/>'
            for i, cl in enumerate(colors[:4])
        )
        hint = "CLICK PHOTO FOR AI VIRTUAL TRY-ON"
    elif domain == "food":
        art = f"""
        <circle cx="240" cy="272" r="126" fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.22)" stroke-width="2"/>
        <circle cx="240" cy="272" r="98" fill="{accent}" opacity="0.26" stroke="{accent}" stroke-width="3"/>
        <circle cx="240" cy="272" r="66" fill="#f8fafc" opacity="0.92"/>
        <circle cx="240" cy="272" r="46" fill="{accent}" opacity="0.88"/>
        <circle cx="226" cy="260" r="10" fill="#fde68a" opacity="0.9"/>
        <circle cx="256" cy="268" r="8" fill="#34d399" opacity="0.9"/>
        <circle cx="238" cy="286" r="9" fill="#fed7aa" opacity="0.85"/>
        <path d="M216,188 Q224,166 216,146 M240,180 Q248,158 240,138 M264,188 Q272,166 264,146" fill="none" stroke="rgba(255,255,255,0.45)" stroke-width="3" stroke-linecap="round"/>
        """
        swatches = ""
        hint = "CLICK TO PREVIEW & RESERVE TABLE"
    else:
        art = f"""
        <circle cx="240" cy="272" r="124" fill="rgba(255,255,255,0.05)" stroke="rgba(255,255,255,0.2)" stroke-width="2"/>
        <path d="M240,158 C196,158 164,192 164,234 C164,290 240,368 240,368 C240,368 316,290 316,234 C316,192 284,158 240,158 Z"
              fill="{accent}" opacity="0.88" stroke="rgba(255,255,255,0.35)" stroke-width="2.5"/>
        <circle cx="240" cy="232" r="28" fill="#0f172a" stroke="#f8fafc" stroke-width="3"/>
        <circle cx="240" cy="232" r="9" fill="#38bdf8"/>
        <ellipse cx="240" cy="390" rx="56" ry="11" fill="rgba(0,0,0,0.35)"/>
        """
        swatches = ""
        hint = "CLICK TO PREVIEW & BOOK EXPERIENCE"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 560">
  <defs>
    <radialGradient id="g1" cx="50%" cy="38%" r="68%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#0d1320" stop-opacity="1"/>
    </radialGradient>
    <linearGradient id="g2" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="rgba(255,255,255,0.05)"/>
      <stop offset="100%" stop-color="rgba(255,255,255,0.0)"/>
    </linearGradient>
  </defs>
  <rect width="480" height="560" fill="#0d1320"/>
  <rect width="480" height="560" fill="url(#g1)"/>
  <rect x="18" y="18" width="444" height="524" rx="22" fill="url(#g2)" stroke="rgba(255,255,255,0.10)" stroke-width="1.5"/>
  <text x="240" y="54" text-anchor="middle" font-family="Inter,-apple-system,sans-serif" font-size="11" font-weight="700" letter-spacing="2.4" fill="rgba(226,232,240,0.78)">{cat}</text>
  {art}
  {swatches}
  <text x="240" y="498" text-anchor="middle" font-family="Inter,-apple-system,sans-serif" font-size="12" font-weight="600" fill="rgba(241,245,249,0.88)">{brand}</text>
  <text x="240" y="518" text-anchor="middle" font-family="Inter,-apple-system,sans-serif" font-size="10.5" fill="rgba(148,163,184,0.85)">{sub} · {hint}</text>
</svg>"""
