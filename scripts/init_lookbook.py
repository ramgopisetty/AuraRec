#!/usr/bin/env python3
"""Bootstrap the Instant Precomputed Top-100 Lookbook & Virtual Try-On in AlloyDB Express.

Idempotent — safe to re-run:
  1. Applies db/05_precomputed_lookbook.sql
  2. Inserts +30 catalog items (90 -> 120 total), embeds new rows via in-DB gemini-embedding-2,
     populates `brand` and verified `purchase_links` JSONB for all 120 rows
  3. Generates crisp photorealistic product/food/activity JPEGs for flagship items via
     Vertex AI `gemini-2.5-flash-image` (skips already-generated files) & updates `image_url`
  4. Seeds 4 stored demographic user profiles + 10 home & future travel plans
  5. Precomputes & stores Top 100 recommendations for every (user, destination) = 1,000 rows!
     Runs Maya's home context with full 100-row AlloyDB Smart Batching (`AIFunctionApply`)
     so a genuine 100-row EXPLAIN proof is stored in `recommendation_batch_jobs`.
  6. Pre-generates & caches 4 live Virtual Try-On photos in `virtual_tryon_history` (+ GCS)
     for instant sub-20ms demo playback on first click!

Usage:
  .venv/bin/python scripts/init_lookbook.py
  .venv/bin/python scripts/init_lookbook.py --skip-images --skip-tryons
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import io
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from app.config import get_settings
from app.db import close_pool, get_conn, init_pool
from app.services import lookbook as lb
from app.services.shopping import build_purchase_links, infer_brand
from catalog_expansion_data import EXTRA_CATALOG_ITEMS, SEED_USER_PROFILES

ITEMS_IMG_DIR = ROOT / "app" / "static" / "assets" / "lookbook" / "items"

# Flagship showcase items across all 4 profiles & 6 cities (24 dresses + 6 food + 6 activity = 36 real photos!)
FEATURED_PHOTO_IDS = [
    # Dresses / Womenswear / Menswear / Unisex / Indo-Western / Resort / Winter
    "drs-001", "drs-002", "drs-003", "drs-004", "drs-005", "drs-006",
    "drs-007", "drs-008", "drs-009", "drs-015", "drs-016", "drs-017",
    "drs-021", "drs-026", "drs-028", "drs-031", "drs-032", "drs-036",
    "drs-037", "drs-038", "drs-039", "drs-041", "drs-042", "drs-043",
    "drs-044", "drs-045", "drs-046", "drs-047", "drs-049", "drs-050",
    "drs-010", "drs-014", "drs-018", "drs-024", "drs-027", "drs-035", "drs-040", "drs-048",
    # Flagship Restaurants (2+ per city)
    "fod-atx-01", "fod-atx-02", "fod-atx-03", "fod-atx-07", "fod-atx-08",
    "fod-mia-07", "fod-mia-08", "fod-nyc-07", "fod-nyc-08",
    "fod-sf-07", "fod-sf-08", "fod-sea-07", "fod-chi-07",
    # Flagship Activities (1 per city)
    "act-atx-01", "act-mia-04", "act-nyc-04", "act-sf-04", "act-sea-04", "act-chi-04",
]


def _build_search_doc(it: dict) -> str:
    parts = [
        it["title"], it["subtitle"], it["description"],
        it["domain"], it["category"], it["style_archetype"], it["price_tier"],
        it.get("style_fit", ""),
        it.get("city") or "", it.get("neighborhood") or "",
        " ".join(it.get("colors") or []),
        " ".join(it.get("color_seasons") or []),
        " ".join(it.get("climate_bands") or []),
        " ".join(it.get("occasions") or []),
        " ".join(it.get("tags") or []),
        " ".join(it.get("dietary_tags") or []),
    ]
    return " | ".join(p for p in parts if p)


def _apply_schema() -> None:
    print("==> [1/6] Applying db/05_precomputed_lookbook.sql...")
    sql = (ROOT / "db" / "05_precomputed_lookbook.sql").read_text()
    # Split safely on ';' statements ignoring comment-only blocks
    stmts = [s.strip() for s in sql.split(";") if s.strip() and not all(ln.strip().startswith("--") or not ln.strip() for ln in s.splitlines())]
    with get_conn() as conn:
        for st in stmts:
            conn.execute(st)
    print(f"    Applied {len(stmts)} DDL statements cleanly.")


def _expand_and_embed_catalog() -> None:
    print(f"==> [2/6] Upserting +{len(EXTRA_CATALOG_ITEMS)} catalog items (90 -> 120) & populating purchase links...")
    with get_conn() as conn:
        for it in EXTRA_CATALOG_ITEMS:
            sdoc = _build_search_doc(it)
            brand = infer_brand(it)
            links = build_purchase_links({**it, "latitude": it.get("lat"), "longitude": it.get("lon")})
            lat, lon = it.get("lat"), it.get("lon")
            conn.execute(
                """
                INSERT INTO catalog_items (
                    item_id, domain, title, subtitle, description,
                    category, style_archetype, price_tier, price_usd,
                    style_fit, fit_types, colors, undertones, color_seasons,
                    climate_bands, seasons, occasions, tags, dietary_tags,
                    city, neighborhood, latitude, longitude, location,
                    rating, image_accent, search_document, brand, purchase_links
                ) VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s::text[], %s::text[], %s::text[], %s::text[],
                    %s::text[], %s::text[], %s::text[], %s::text[], %s::text[],
                    %s, %s, %s, %s,
                    CASE WHEN %s::double precision IS NOT NULL AND %s::double precision IS NOT NULL
                         THEN ST_SetSRID(ST_MakePoint(%s::double precision, %s::double precision), 4326)::geography
                         ELSE NULL END,
                    %s, %s, %s, %s, %s::jsonb
                )
                ON CONFLICT (item_id) DO UPDATE SET
                    brand          = EXCLUDED.brand,
                    purchase_links = EXCLUDED.purchase_links,
                    updated_at     = now()
                """,
                (
                    it["item_id"], it["domain"], it["title"], it["subtitle"], it["description"],
                    it["category"], it["style_archetype"], it["price_tier"], it.get("price_usd"),
                    it.get("style_fit", "all"),
                    it.get("fit_types") or ["regular"],
                    it.get("colors") or [],
                    it.get("undertones") or [],
                    it.get("color_seasons") or [],
                    it.get("climate_bands") or [],
                    it.get("seasons") or [],
                    it.get("occasions") or [],
                    it.get("tags") or [],
                    it.get("dietary_tags") or [],
                    it.get("city"), it.get("neighborhood"), lat, lon,
                    lon, lat, lon, lat,
                    it.get("rating", 4.8), it.get("image_accent", "#10b981"),
                    sdoc, brand, json.dumps(links),
                ),
            )

        # Backfill brand & purchase_links on ALL 120 items
        all_items = conn.execute("SELECT * FROM catalog_items ORDER BY item_id").fetchall()
        for r in all_items:
            rd = dict(r)
            brand = infer_brand(rd)
            links = build_purchase_links(rd)
            conn.execute(
                "UPDATE catalog_items SET brand = %s, purchase_links = %s::jsonb WHERE item_id = %s",
                (brand, json.dumps(links), r["item_id"]),
            )

        # Embed any newly inserted items with NULL embedding in-SQL via gemini-embedding-2
        missing = conn.execute(
            "SELECT item_id, search_document FROM catalog_items WHERE embedding IS NULL ORDER BY item_id"
        ).fetchall()
        if missing:
            print(f"    Embedding {len(missing)} new items in-DB via aurarec_embed_text(gemini-embedding-2)...")
            t0 = time.perf_counter()
            ok = 0
            for m in missing:
                conn.execute(
                    "UPDATE catalog_items SET embedding = aurarec_embed_text(search_document) WHERE item_id = %s",
                    (m["item_id"],),
                )
                ok += 1
            print(f"    Embedded {ok}/{len(missing)} items in {time.perf_counter()-t0:.1f}s.")
        else:
            print("    All catalog items already embedded.")

        cnt = conn.execute(
            "SELECT domain, COUNT(*) AS cnt, COUNT(embedding) AS emb FROM catalog_items GROUP BY domain ORDER BY domain"
        ).fetchall()
        print("    Catalog totals:", [(r["domain"], r["cnt"], r["emb"]) for r in cnt])


def _item_photo_prompt(item: dict) -> str:
    dom = item["domain"]
    title = item["title"]
    sub = item["subtitle"]
    colors = ", ".join(item.get("colors") or [])
    if dom == "dress":
        return (
            f"Clean luxury e-commerce product photography of '{title}' ({sub}). "
            f"Colors: {colors}. Style: {item.get('style_archetype', '')} {item.get('style_fit', '')}. "
            f"Neatly styled ghost-mannequin or studio editorial flatlay/outfit display on a soft warm light-stone neutral background "
            f"with refined minimal footwear/accessories, crisp fabric weave visible, soft diffused daylight studio lighting, "
            f"vertical 3:4 portrait framing, no people, no faces, no text, no logos, no price tags, no watermarks."
        )
    if dom == "food":
        return (
            f"Editorial Michelin-guide restaurant food photography for '{title}' ({sub}) — {item.get('category', '')} cuisine in {item.get('city', '')}. "
            f"Artisan ceramic plating on a warm wooden or stone bistro table with moody atmospheric dining lights softly blurred behind, "
            f"appetizing garnishes, crisp natural depth of field, 3:4 vertical framing, no text, no watermarks, no people."
        )
    return (
        f"Editorial travel-magazine lifestyle photography for '{title}' ({sub}) in {item.get('city', '')} ({item.get('neighborhood', '')}). "
        f"Beautiful golden-hour architectural or nature framing capturing the authentic atmosphere of {item.get('city', '')}, "
        f"crisp 35mm photography, vibrant balanced colors, 3:4 vertical framing, no text, no logos, no watermarks."
    )


def _generate_one_photo(item: dict, out_path: Path, project: str, location: str, model: str) -> tuple[str, bool, str]:
    from google import genai
    from google.genai import types

    if out_path.exists() and out_path.stat().st_size > 4000:
        return item["item_id"], True, "cached"

    prompt = _item_photo_prompt(item)
    try:
        client = genai.Client(vertexai=True, project=project, location=location)
        resp = client.models.generate_content(
            model=model,
            contents=[prompt],
            config=types.GenerateContentConfig(response_modalities=["IMAGE"], temperature=0.5),
        )
        raw = None
        for cand in getattr(resp, "candidates", []) or []:
            for p in getattr(getattr(cand, "content", None), "parts", []) or []:
                inl = getattr(p, "inline_data", None)
                if inl and getattr(inl, "data", None):
                    raw = inl.data if isinstance(inl.data, (bytes, bytearray)) else base64.b64decode(inl.data)
                    break
            if raw:
                break
        if not raw:
            return item["item_id"], False, "no image returned"
        with Image.open(io.BytesIO(bytes(raw))) as im:
            im = im.convert("RGB")
            # Crop cleanly to 3:4 vertical portrait for crisp uniform lookbook grid
            w, h = im.size
            target_r = 3.0 / 4.0
            cur_r = w / h
            if cur_r > target_r:
                nw = int(h * target_r)
                x0 = (w - nw) // 2
                im = im.crop((x0, 0, x0 + nw, h))
            else:
                nh = int(w / target_r)
                y0 = (h - nh) // 2
                im = im.crop((0, y0, w, y0 + nh))
            im = im.resize((480, 640), Image.Resampling.LANCZOS)
            im.save(out_path, format="JPEG", quality=82, optimize=True)
        return item["item_id"], True, f"{out_path.stat().st_size/1024:.0f}KB"
    except Exception as exc:
        return item["item_id"], False, str(exc)[:100]


def _generate_catalog_photos(skip: bool = False) -> None:
    ITEMS_IMG_DIR.mkdir(parents=True, exist_ok=True)
    settings = get_settings()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT item_id, domain, title, subtitle, category, style_archetype, style_fit, colors, city, neighborhood FROM catalog_items WHERE item_id = ANY(%s::text[])",
            (FEATURED_PHOTO_IDS,),
        ).fetchall()

    if not skip:
        print(f"==> [3/6] Generating editorial photos for {len(rows)} flagship items via {settings.gemini_image_model} (6 workers)...")
        t0 = time.perf_counter()
        ok_cnt = 0
        with ThreadPoolExecutor(max_workers=6) as ex:
            futs = {
                ex.submit(
                    _generate_one_photo, dict(r), ITEMS_IMG_DIR / f"{r['item_id']}.jpg",
                    settings.gcp_project_id, settings.vertex_ai_location or "global", settings.gemini_image_model,
                ): r["item_id"]
                for r in rows
            }
            for fut in as_completed(futs):
                iid, ok, msg = fut.result()
                if ok:
                    ok_cnt += 1
                    if msg != "cached":
                        print(f"      ✓ {iid}.jpg ({msg})")
                else:
                    print(f"      ! {iid} failed: {msg}")
        print(f"    Photo batch ready: {ok_cnt}/{len(rows)} JPEGs in {time.perf_counter()-t0:.1f}s.")
    else:
        print("==> [3/6] Skipping new photo generation (syncing existing JPEGs to DB)...")

    # Sync any existing JPEGs into catalog_items.image_url
    with get_conn() as conn:
        synced = 0
        for jpg in sorted(ITEMS_IMG_DIR.glob("*.jpg")):
            if jpg.stat().st_size > 4000:
                iid = jpg.stem
                conn.execute(
                    "UPDATE catalog_items SET image_url = %s WHERE item_id = %s",
                    (f"/static/assets/lookbook/items/{iid}.jpg", iid),
                )
                synced += 1
    print(f"    Linked {synced} photorealistic product images in catalog_items.image_url.")


async def _seed_profiles_and_precompute(run_smart_batch: bool = True) -> None:
    print(f"==> [4/6] Seeding {len(SEED_USER_PROFILES)} stored demographic profiles & travel plans...")
    with get_conn() as conn:
        for p in SEED_USER_PROFILES:
            conn.execute(
                """
                INSERT INTO user_profiles (
                    user_id, display_name, tagline, avatar_url,
                    age, age_band, height_cm, weight_kg, complexion, undertone, color_season,
                    style_fit, fit_preference, fit_profile, recommended_colors,
                    interests, hobbies, favorite_cuisines, dietary_tags,
                    budget_tier, default_occasion, classified_style, classified_cuisine,
                    free_text_note, extracted_prefs, home_city, home_latitude, home_longitude,
                    last_city, last_location, active_context_key, updated_at
                ) VALUES (
                    %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s::text[],
                    %s::text[], %s::text[], %s::text[], %s::text[],
                    %s, %s, %s, %s,
                    %s, %s::jsonb, %s, %s, %s,
                    %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography, 'home', now()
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
                    default_occasion   = EXCLUDED.default_occasion,
                    classified_style   = EXCLUDED.classified_style,
                    classified_cuisine = EXCLUDED.classified_cuisine,
                    free_text_note     = EXCLUDED.free_text_note,
                    home_city          = EXCLUDED.home_city,
                    home_latitude      = EXCLUDED.home_latitude,
                    home_longitude     = EXCLUDED.home_longitude,
                    updated_at         = now()
                """,
                (
                    p["user_id"], p["display_name"], p["tagline"], p["avatar_url"],
                    p["age"], p["age_band"], p["height_cm"], p["weight_kg"], p["complexion"], p["undertone"], p["color_season"],
                    p["style_fit"], p["fit_preference"], p["fit_profile"], p["recommended_colors"],
                    p["interests"], p["hobbies"], p["favorite_cuisines"], p["dietary_tags"],
                    p.get("budget_tier"), p["default_occasion"], p["classified_style"], p["classified_cuisine"],
                    p["free_text_note"], json.dumps(p["extracted_prefs"]),
                    p["home_city"], p["home_latitude"], p["home_longitude"],
                    p["home_city"], p["home_longitude"], p["home_latitude"],
                ),
            )

    print("==> [5/6] Precomputing & storing Top 100 recommendations for every (user, destination)...")
    total_stored = 0
    for p in SEED_USER_PROFILES:
        uid = p["user_id"]
        for pl in p["plans"]:
            with get_conn() as conn:
                existing = conn.execute(
                    "SELECT top_k_count FROM user_travel_plans WHERE user_id=%s AND context_key=%s",
                    (uid, pl["context_key"]),
                ).fetchone()
            if existing and int(existing["top_k_count"] or 0) >= 100:
                total_stored += int(existing["top_k_count"])
                print(f"      · {uid:13s} | {pl['context_key']:20s} -> already has Top {existing['top_k_count']} stored (cached)")
                continue
            is_hero_batch = bool(run_smart_batch and uid == "maya-patel" and pl["context_key"] == "home")
            res = await lb.upsert_travel_plan_and_precompute(
                user_id=uid,
                city=pl["city"],
                latitude=pl["latitude"],
                longitude=pl["longitude"],
                travel_start_date=pl.get("travel_start_date"),
                travel_end_date=pl.get("travel_end_date"),
                occasion=pl["occasion"],
                trip_notes=pl["trip_notes"],
                label=pl["label"],
                is_home=pl["is_home"],
                context_key=pl["context_key"],
                activate=pl["is_home"],
                use_ai_smart_batching=is_hero_batch,
            )
            bj = res["batch_job"]
            total_stored += bj["top_k_stored"]
            sb_tag = " [SMART-BATCH AIFunctionApply!]" if bj["used_smart_batching"] else ""
            print(
                f"      ✓ {uid:13s} | {pl['context_key']:20s} | {bj['city']:18s} ({bj['season']}/{bj['climate_band']}) "
                f"-> Top {bj['top_k_stored']} stored in {bj['elapsed_ms']:.0f} ms "
                f"| #1: {bj['top_3_preview'][0]['title'][:38]}{sb_tag}"
            )
        # Ensure 'home' is active after adding trips
        lb.activate_context(uid, "home")
    print(f"    Total precomputed recommendation rows stored in AlloyDB: {total_stored}")


async def _seed_tryons(skip: bool = False) -> None:
    if skip:
        print("==> [6/6] Skipping showcase virtual try-on generation.")
        return
    print("==> [6/6] Pre-generating & caching 4 live Virtual Try-On showcase photos (instant demo clicks!)...")
    pairs = [
        ("maya-patel", "drs-049", "home"),             # Forest Cashmere + Warm Gold Satin in Austin
        ("maya-patel", "drs-001", "trip-miami-beach"), # Emerald Silk-Linen Wrap Midi Dress in Miami
        ("aarav-sharma", "drs-045", "home"),           # Cognac Suede Chelsea Jacket in SF
        ("priya-nair", "drs-044", "home"),             # Ruby Red Tailored Crepe Blazer Set in NYC
        ("liam-chen", "drs-043", "home"),              # Slate Grey Wool Peacoat in Seattle
    ]
    for uid, iid, ctx in pairs:
        try:
            r = await lb.run_virtual_tryon(user_id=uid, item_id=iid, context_key=ctx, backdrop="destination")
            status = "CACHED" if r["cached"] else f"NEW {r['elapsed_ms']:.0f}ms"
            print(f"      ✓ {uid} × {iid} ({ctx}) -> {r['tryon_id']} [{r['model_used']}] ({status})")
        except Exception as exc:
            print(f"      ! {uid} × {iid} failed: {exc}")


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-images", action="store_true")
    ap.add_argument("--skip-tryons", action="store_true")
    ap.add_argument("--no-smart-batch", action="store_true")
    args = ap.parse_args()

    init_pool()
    try:
        _apply_schema()
        _expand_and_embed_catalog()
        _generate_catalog_photos(skip=args.skip_images)
        await _seed_profiles_and_precompute(run_smart_batch=not args.no_smart_batch)
        await _seed_tryons(skip=args.skip_tryons)
        # Verify instant read latency!
        check = lb.get_precomputed_recommendations("maya-patel", "home", limit=100)
        print(
            f"\n✅ LOOKBOOK READY! Instant read of Top {check['counts']['total_stored']} recs for Maya (Austin): "
            f"{check['db_query_ms']} ms (dress={check['counts']['dress']}, food={check['counts']['food']}, "
            f"activity={check['counts']['activity']}, tryon_ready={check['counts']['tryon_ready']})"
        )
    finally:
        close_pool()


if __name__ == "__main__":
    asyncio.run(main())
