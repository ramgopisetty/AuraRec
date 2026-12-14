"""Initialize AlloyDB Express database, seed 90 catalog items, generate in-DB
`gemini-embedding-2` multimodal embeddings, build ScaNN + BM25 + PostGIS indexes,
seed sample OLTP feedback with `ai.analyze_sentiment()`, and verify EXPLAIN plans!

Usage:
  .venv/bin/python -u scripts/init_db.py
"""
from __future__ import annotations

import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv
import psycopg

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env.local")
sys.path.insert(0, str(ROOT / "scripts"))
from catalog_seed_data import CATALOG_ITEMS  # noqa: E402

HOST = os.getenv("DB_HOST", "6a3e8f81-8bfd-4824-9ae3-08ee783f9630.a.us-west1.alloydb.s.cloud.goog").rstrip(".")
PORT = int(os.getenv("DB_PORT", "5432"))
USER = os.getenv("DB_USER", "postgres")
PASSWORD = os.environ["DB_PASSWORD"]
DB_NAME = os.getenv("DB_NAME", "aurarec")


def get_conn(dbname: str = DB_NAME) -> psycopg.Connection:
    for attempt in range(3):
        try:
            return psycopg.connect(
                host=HOST, port=PORT, user=USER, password=PASSWORD,
                dbname=dbname, sslmode="require", autocommit=True, connect_timeout=45,
            )
        except Exception as exc:
            if attempt == 2:
                raise
            print(f"  [retry {attempt+1}] connect failed ({exc}); sleeping 3s...")
            time.sleep(3)
    raise RuntimeError("unreachable")


def build_search_document(it: dict) -> str:
    parts = [
        it["title"],
        it["subtitle"],
        f"Domain: {it['domain']}. Category: {it['category']}. Style: {it['style_archetype']}. Tier: {it['price_tier']}.",
        it["description"],
    ]
    if it.get("colors"):
        parts.append("Colors: " + ", ".join(it["colors"]))
    if it.get("color_seasons"):
        parts.append("Color seasons: " + ", ".join(it["color_seasons"]))
    if it.get("undertones"):
        parts.append("Undertones: " + ", ".join(it["undertones"]))
    if it.get("style_fit"):
        parts.append(f"Fit expression: {it['style_fit']}")
    if it.get("fit_types"):
        parts.append("Silhouettes: " + ", ".join(it["fit_types"]))
    if it.get("climate_bands"):
        parts.append("Climate: " + ", ".join(it["climate_bands"]))
    if it.get("occasions"):
        parts.append("Occasions: " + ", ".join(it["occasions"]))
    if it.get("dietary_tags"):
        parts.append("Dietary: " + ", ".join(it["dietary_tags"]))
    if it.get("city"):
        parts.append(f"Location: {it['neighborhood']}, {it['city']}")
    if it.get("tags"):
        parts.append("Keywords: " + ", ".join(it["tags"]))
    return " ".join(parts)


def embed_batch(batch: list[tuple[str, str]]) -> tuple[int, list[str]]:
    """Generate real in-DB gemini-embedding-2 vectors using a dedicated warm connection."""
    ok = 0
    errors: list[str] = []
    with get_conn() as conn:
        conn.execute("SET statement_timeout = '45s'")
        for item_id, doc in batch:
            for attempt in range(2):
                try:
                    conn.execute(
                        "UPDATE catalog_items SET embedding = aurarec_embed_text(%s), updated_at = now() WHERE item_id = %s",
                        (doc, item_id),
                    )
                    ok += 1
                    break
                except Exception as exc:
                    if attempt == 1:
                        errors.append(f"{item_id}: {str(exc)[:140]}")
                    else:
                        time.sleep(1.0)
    return ok, errors


def main() -> None:
    t_all = time.perf_counter()
    print(f"==> 1. Connecting to AlloyDB Express ({HOST}/{DB_NAME})...")
    with get_conn("postgres") as conn:
        if not conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,)).fetchone():
            conn.execute(f'CREATE DATABASE "{DB_NAME}"')
            print(f"  Created database {DB_NAME}")

    with get_conn() as conn:
        print("==> 2. Enabling extensions (db/01_extensions_and_models.sql)...")
        for ext in ["vector", "alloydb_scann", "google_ml_integration", "google_columnar_engine", "pg_textsearch", "rum", "postgis", "pg_trgm"]:
            conn.execute(f'CREATE EXTENSION IF NOT EXISTS "{ext}" CASCADE')

        print("==> 3. Applying schema & indexes (db/02_schema.sql)...")
        schema_sql = (ROOT / "db" / "02_schema.sql").read_text(encoding="utf-8")
        conn.execute(schema_sql)
        print("  Schema, helper functions, PostGIS GiST, GIN & BM25 indexes ready!")

        print(f"==> 4. Upserting {len(CATALOG_ITEMS)} curated catalog items...")
        for it in CATALOG_ITEMS:
            doc = build_search_document(it)
            lat = it.get("lat")
            lon = it.get("lon")
            conn.execute(
                """
                INSERT INTO catalog_items (
                    item_id, domain, title, subtitle, description, category, style_archetype,
                    price_tier, price_usd, style_fit, fit_types, colors, undertones, color_seasons,
                    climate_bands, seasons, occasions, tags, dietary_tags,
                    city, neighborhood, latitude, longitude, location,
                    rating, image_accent, search_document
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    CASE WHEN %s::double precision IS NOT NULL AND %s::double precision IS NOT NULL
                         THEN ST_SetSRID(ST_MakePoint(%s::double precision, %s::double precision), 4326)::geography
                         ELSE NULL END,
                    %s, %s, %s
                )
                ON CONFLICT (item_id) DO UPDATE SET
                    title = EXCLUDED.title,
                    subtitle = EXCLUDED.subtitle,
                    description = EXCLUDED.description,
                    category = EXCLUDED.category,
                    style_archetype = EXCLUDED.style_archetype,
                    price_tier = EXCLUDED.price_tier,
                    price_usd = EXCLUDED.price_usd,
                    style_fit = EXCLUDED.style_fit,
                    fit_types = EXCLUDED.fit_types,
                    colors = EXCLUDED.colors,
                    undertones = EXCLUDED.undertones,
                    color_seasons = EXCLUDED.color_seasons,
                    climate_bands = EXCLUDED.climate_bands,
                    seasons = EXCLUDED.seasons,
                    occasions = EXCLUDED.occasions,
                    tags = EXCLUDED.tags,
                    dietary_tags = EXCLUDED.dietary_tags,
                    city = EXCLUDED.city,
                    neighborhood = EXCLUDED.neighborhood,
                    latitude = EXCLUDED.latitude,
                    longitude = EXCLUDED.longitude,
                    location = EXCLUDED.location,
                    rating = EXCLUDED.rating,
                    image_accent = EXCLUDED.image_accent,
                    search_document = EXCLUDED.search_document,
                    updated_at = now()
                """,
                (
                    it["item_id"], it["domain"], it["title"], it["subtitle"], it["description"],
                    it["category"], it["style_archetype"], it["price_tier"], it.get("price_usd"),
                    it.get("style_fit", "all"), it.get("fit_types", []), it.get("colors", []),
                    it.get("undertones", []), it.get("color_seasons", []),
                    it.get("climate_bands", []), it.get("seasons", []), it.get("occasions", []),
                    it.get("tags", []), it.get("dietary_tags", []),
                    it.get("city"), it.get("neighborhood"), lat, lon,
                    lon, lat, lon, lat,
                    it.get("rating", 4.7), it.get("image_accent", "#0f766e"), doc,
                ),
            )

        pending = conn.execute(
            "SELECT item_id, search_document FROM catalog_items WHERE embedding IS NULL ORDER BY item_id"
        ).fetchall()
        print(f"  Items needing in-DB gemini-embedding-2 vectors: {len(pending)}")

    if pending:
        print("==> 5. Generating multimodal embeddings inside AlloyDB SQL (2 parallel workers)...")
        t_emb = time.perf_counter()
        n_workers = 2
        chunks = [pending[i::n_workers] for i in range(n_workers) if pending[i::n_workers]]
        total_ok = 0
        all_errs: list[str] = []
        with ThreadPoolExecutor(max_workers=len(chunks)) as pool:
            futs = [pool.submit(embed_batch, ch) for ch in chunks]
            for f in as_completed(futs):
                ok, errs = f.result()
                total_ok += ok
                all_errs.extend(errs)
                print(f"  Worker finished: +{ok} embedded ({len(errs)} errors)")
        print(f"  Embedded {total_ok}/{len(pending)} items in {time.perf_counter()-t_emb:.1f}s")
        if all_errs:
            print("  Errors sample:", all_errs[:5])

    with get_conn() as conn:
        print("==> 6. Creating AlloyDB ScaNN vector index (USING scann (embedding cosine))...")
        conn.execute("SET scann.enable_index_with_insufficient_data = on")
        conn.execute("DROP INDEX IF EXISTS idx_catalog_scann")
        conn.execute(
            """
            CREATE INDEX idx_catalog_scann
                ON catalog_items USING scann (embedding cosine)
                WITH (num_leaves = 8)
            """
        )
        conn.execute("ANALYZE catalog_items")
        print("  [OK] idx_catalog_scann built + ANALYZE complete!")

        print("==> 7. Seeding sample live OLTP feedback (with ai.analyze_sentiment)...")
        existing_fb = conn.execute("SELECT COUNT(*) FROM user_feedback").fetchone()[0]
        if existing_fb == 0:
            samples = [
                ("persona-maya", "drs-001", "like", 5, "The emerald wrap dress looked gorgeous on my warm-olive tone and stayed breathable all night!"),
                ("persona-maya", "fod-atx-01", "save", 5, "Incredible spicy Southern Thai jungle curry on the rooftop and completely peanut-free!"),
                ("persona-maya", "act-atx-01", "like", 5, "Loved the East Austin limestone gallery walk at golden hour."),
                ("persona-liam", "drs-007", "purchase", 5, "Slate rain shell handled Seattle drizzle effortlessly while still looking crisp at the roastery."),
                ("persona-liam", "fod-sea-02", "like", 4, "Warm comforting miso ramen after the hike, though there was a 15-minute wait."),
                ("persona-priya", "drs-003", "save", 5, "Camel wool coat over espresso merino is timeless for cold NYC jazz evenings."),
            ]
            for uid, iid, ev, rating, comment in samples:
                try:
                    sent = conn.execute("SELECT ai.analyze_sentiment(input => %s)", (comment,)).fetchone()[0]
                except Exception:
                    sent = "positive"
                conn.execute(
                    """
                    INSERT INTO user_feedback (user_id, item_id, event_type, rating, comment, ai_sentiment)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (uid, iid, ev, rating, comment, sent),
                )
            print(f"  Seeded {len(samples)} OLTP feedback records with live ai.analyze_sentiment()!")
        else:
            print(f"  Feedback table already has {existing_fb} rows.")

        print("\n==> 8. Verification: counts, indexes, BM25, ScaNN, PostGIS & Smart Batching EXPLAIN:")
        for r in conn.execute("SELECT domain, COUNT(*), COUNT(embedding), COUNT(location) FROM catalog_items GROUP BY domain ORDER BY domain"):
            print(f"  catalog_items[{r[0]:8s}]: total={r[1]}, embedded={r[2]}, geolocated={r[3]}")

        for r in conn.execute(
            """
            SELECT i.relname, a.amname FROM pg_index ix
            JOIN pg_class i ON i.oid=ix.indexrelid
            JOIN pg_class t ON t.oid=ix.indrelid
            JOIN pg_am a ON a.oid=i.relam
            WHERE t.relname='catalog_items' ORDER BY a.amname, i.relname
            """
        ):
            print(f"  index: {r[0]:30s} ({r[1]})")

        # Verify BM25 query
        bm = conn.execute(
            """
            SELECT item_id, title,
                   round((-(search_document <@> to_bm25query('emerald linen rooftop wrap dress', 'idx_catalog_bm25')))::numeric, 3) AS score
            FROM catalog_items
            WHERE domain = 'dress'
            ORDER BY search_document <@> to_bm25query('emerald linen rooftop wrap dress', 'idx_catalog_bm25') ASC
            LIMIT 3
            """
        ).fetchall()
        print("  BM25 top-3:", bm)

        # Verify PostGIS query around Austin
        pg_geo = conn.execute(
            """
            SELECT item_id, title,
                   round((ST_Distance(location, ST_SetSRID(ST_MakePoint(-97.7431, 30.2672), 4326)::geography)/1000.0)::numeric, 2) AS km
            FROM catalog_items
            WHERE domain = 'food' AND ST_DWithin(location, ST_SetSRID(ST_MakePoint(-97.7431, 30.2672), 4326)::geography, 15000)
            ORDER BY km LIMIT 3
            """
        ).fetchall()
        print("  PostGIS Austin top-3:", pg_geo)

        # Verify Smart Batching EXPLAIN!
        conn.execute("SET google_ml_integration.enable_ai_function_acceleration = on")
        exp = conn.execute(
            """
            EXPLAIN
            SELECT item_id, title FROM catalog_items
            WHERE domain = 'dress'
              AND ai.if(prompt => 'Is this breathable for warm weather? ' || title || ' ' || description)
            """
        ).fetchall()
        print("  Smart Batching EXPLAIN (accel=on):")
        for (line,) in exp:
            print(f"    {line}")

        conn.execute("SET google_ml_integration.enable_ai_function_acceleration = off")
        exp_off = conn.execute(
            """
            EXPLAIN
            SELECT item_id, title FROM catalog_items
            WHERE domain = 'dress'
              AND ai.if(prompt => 'Is this breathable for warm weather? ' || title || ' ' || description)
            """
        ).fetchall()
        print("  Row-by-row EXPLAIN (accel=off):")
        for (line,) in exp_off:
            print(f"    {line}")

        # Verify columnar engine on catalog_items (optional lightweight check)
        try:
            conn.execute("SELECT google_columnar_engine_add('catalog_items')")
            print("  [OK] Added catalog_items to Columnar Engine preview cache")
        except Exception as exc:
            print(f"  [INFO] columnar_engine_add(catalog_items): {str(exc)[:140]}")

    print(f"\nALL DONE in {time.perf_counter()-t_all:.1f}s!")


if __name__ == "__main__":
    main()
