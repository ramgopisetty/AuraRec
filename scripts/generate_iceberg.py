"""Generate genuine Apache Iceberg v2 tables for AlloyDB Express Direct Iceberg Access.

Produces two Iceberg tables (Parquet data + Avro manifests + Iceberg JSON metadata +
v1.metadata.json + version-hint.text, zero delete files, zero schema evolution —
100% compliant with AlloyDB PG18 `USING iceberg` requirements):

1. `user_interaction_history` (50,000 rows):
   Historical impressions, clicks, likes, saves, purchases & ratings segmented by
   city, season, age_band, color_season, style_archetype, occasion, and item_id.
2. `regional_style_cuisine_trends` (1,080 rows):
   Aggregated seasonal regional trend lift (% MoM/YoY), demand score, avg spend,
   and trending badges by city, season, climate_band, domain, category, and color.

Usage:
  # Local verification warehouse (no GCS write):
  .venv/bin/python scripts/generate_iceberg.py --mode local

  # Direct-to-GCS warehouse (run after creating GCS bucket):
  .venv/bin/python scripts/generate_iceberg.py --mode gcs --bucket pso-query-benchmark-aurarec-usw1
"""
from __future__ import annotations

import argparse
import os
import random
import shutil
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.schema import Schema
from pyiceberg.types import (
    DoubleType,
    IntegerType,
    LongType,
    NestedField,
    StringType,
    TimestamptzType,
)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from catalog_seed_data import CATALOG_ITEMS  # noqa: E402

CITIES = [
    "Austin, TX",
    "San Francisco, CA",
    "New York, NY",
    "Miami, FL",
    "Seattle, WA",
    "Chicago, IL",
]
SEASONS = ["spring", "summer", "fall", "winter"]
AGE_BANDS = ["18-24", "25-34", "35-44", "45-54", "55+"]
EVENT_WEIGHTS = {
    "impression": 0.58,
    "click": 0.21,
    "like": 0.09,
    "save": 0.07,
    "purchase": 0.05,
}
CITY_SEASON_CLIMATE = {
    ("Austin, TX", "winter"): "mild", ("Austin, TX", "spring"): "warm",
    ("Austin, TX", "summer"): "hot", ("Austin, TX", "fall"): "warm",
    ("San Francisco, CA", "winter"): "cool", ("San Francisco, CA", "spring"): "cool",
    ("San Francisco, CA", "summer"): "mild", ("San Francisco, CA", "fall"): "mild",
    ("New York, NY", "winter"): "cold", ("New York, NY", "spring"): "mild",
    ("New York, NY", "summer"): "warm", ("New York, NY", "fall"): "cool",
    ("Miami, FL", "winter"): "warm", ("Miami, FL", "spring"): "warm",
    ("Miami, FL", "summer"): "hot", ("Miami, FL", "fall"): "warm",
    ("Seattle, WA", "winter"): "cool", ("Seattle, WA", "spring"): "cool",
    ("Seattle, WA", "summer"): "mild", ("Seattle, WA", "fall"): "cool",
    ("Chicago, IL", "winter"): "cold", ("Chicago, IL", "spring"): "cool",
    ("Chicago, IL", "summer"): "warm", ("Chicago, IL", "fall"): "cool",
}

# Realistic affinity boosts so demo analytics tell crisp, authentic stories
CITY_ARCHETYPE_BOOST = {
    ("Austin, TX", "Smart Casual"): 1.45,
    ("Austin, TX", "Bohemian"): 1.38,
    ("Austin, TX", "Spicy/Bold"): 1.52,
    ("Austin, TX", "Healthy/Fresh"): 1.30,
    ("Austin, TX", "Nightlife & Music"): 1.48,
    ("San Francisco, CA", "Minimalist"): 1.46,
    ("San Francisco, CA", "Athleisure"): 1.35,
    ("San Francisco, CA", "Fine Dining"): 1.38,
    ("San Francisco, CA", "Artisanal Café"): 1.44,
    ("New York, NY", "Formal Classic"): 1.48,
    ("New York, NY", "Streetwear"): 1.42,
    ("New York, NY", "Fine Dining"): 1.45,
    ("New York, NY", "Night Market"): 1.38,
    ("Miami, FL", "Resort"): 1.62,
    ("Miami, FL", "Healthy/Fresh"): 1.50,
    ("Miami, FL", "Spicy/Bold"): 1.36,
    ("Seattle, WA", "Athleisure"): 1.58,
    ("Seattle, WA", "Artisanal Café"): 1.55,
    ("Seattle, WA", "Comfort"): 1.46,
    ("Chicago, IL", "Formal Classic"): 1.40,
    ("Chicago, IL", "Comfort"): 1.52,
    ("Chicago, IL", "Fine Dining"): 1.38,
}

INTERACTIONS_ARROW_SCHEMA = pa.schema([
    pa.field("event_id", pa.int64(), nullable=False),
    pa.field("item_id", pa.string(), nullable=False),
    pa.field("domain", pa.string(), nullable=False),
    pa.field("category", pa.string(), nullable=False),
    pa.field("style_archetype", pa.string(), nullable=False),
    pa.field("city", pa.string(), nullable=False),
    pa.field("season", pa.string(), nullable=False),
    pa.field("climate_band", pa.string(), nullable=False),
    pa.field("age_band", pa.string(), nullable=False),
    pa.field("color_season", pa.string(), nullable=False),
    pa.field("occasion", pa.string(), nullable=False),
    pa.field("event_type", pa.string(), nullable=False),
    pa.field("rating", pa.float64(), nullable=True),
    pa.field("spend_usd", pa.float64(), nullable=False),
    pa.field("event_ts", pa.timestamp("us", tz="UTC"), nullable=False),
])

INTERACTIONS_ICEBERG_SCHEMA = Schema(
    NestedField(1, "event_id", LongType(), required=True),
    NestedField(2, "item_id", StringType(), required=True),
    NestedField(3, "domain", StringType(), required=True),
    NestedField(4, "category", StringType(), required=True),
    NestedField(5, "style_archetype", StringType(), required=True),
    NestedField(6, "city", StringType(), required=True),
    NestedField(7, "season", StringType(), required=True),
    NestedField(8, "climate_band", StringType(), required=True),
    NestedField(9, "age_band", StringType(), required=True),
    NestedField(10, "color_season", StringType(), required=True),
    NestedField(11, "occasion", StringType(), required=True),
    NestedField(12, "event_type", StringType(), required=True),
    NestedField(13, "rating", DoubleType(), required=False),
    NestedField(14, "spend_usd", DoubleType(), required=True),
    NestedField(15, "event_ts", TimestamptzType(), required=True),
)

TRENDS_ARROW_SCHEMA = pa.schema([
    pa.field("trend_id", pa.int64(), nullable=False),
    pa.field("city", pa.string(), nullable=False),
    pa.field("season", pa.string(), nullable=False),
    pa.field("climate_band", pa.string(), nullable=False),
    pa.field("domain", pa.string(), nullable=False),
    pa.field("category", pa.string(), nullable=False),
    pa.field("style_archetype", pa.string(), nullable=False),
    pa.field("top_color", pa.string(), nullable=False),
    pa.field("age_band", pa.string(), nullable=False),
    pa.field("trend_lift_pct", pa.float64(), nullable=False),
    pa.field("demand_index", pa.float64(), nullable=False),
    pa.field("historical_sessions", pa.int32(), nullable=False),
    pa.field("avg_rating", pa.float64(), nullable=False),
    pa.field("avg_spend_usd", pa.float64(), nullable=False),
    pa.field("trend_badge", pa.string(), nullable=False),
])

TRENDS_ICEBERG_SCHEMA = Schema(
    NestedField(1, "trend_id", LongType(), required=True),
    NestedField(2, "city", StringType(), required=True),
    NestedField(3, "season", StringType(), required=True),
    NestedField(4, "climate_band", StringType(), required=True),
    NestedField(5, "domain", StringType(), required=True),
    NestedField(6, "category", StringType(), required=True),
    NestedField(7, "style_archetype", StringType(), required=True),
    NestedField(8, "top_color", StringType(), required=True),
    NestedField(9, "age_band", StringType(), required=True),
    NestedField(10, "trend_lift_pct", DoubleType(), required=True),
    NestedField(11, "demand_index", DoubleType(), required=True),
    NestedField(12, "historical_sessions", IntegerType(), required=True),
    NestedField(13, "avg_rating", DoubleType(), required=True),
    NestedField(14, "avg_spend_usd", DoubleType(), required=True),
    NestedField(15, "trend_badge", StringType(), required=True),
)


def build_interactions_table(num_rows: int = 50_000, seed: int = 42) -> pa.Table:
    rng = random.Random(seed)
    base_ts = datetime(2025, 12, 1, tzinfo=timezone.utc)
    season_months = {
        "winter": (0, 89),
        "spring": (90, 181),
        "summer": (182, 273),
        "fall": (274, 364),
    }

    cols: dict[str, list] = {f.name: [] for f in INTERACTIONS_ARROW_SCHEMA}
    items = CATALOG_ITEMS
    color_seasons_all = ["Deep Autumn", "Warm Autumn", "Warm Spring", "Cool Summer", "Bright Winter", "Deep Winter", "Soft Autumn"]

    # Pre-compute weighted sampling items per city
    city_items = {}
    for city in CITIES:
        pool = [it for it in items if it["domain"] == "dress" or it.get("city") == city]
        weights = [CITY_ARCHETYPE_BOOST.get((city, it["style_archetype"]), 1.0) * (1.2 if it["rating"] >= 4.9 else 1.0) for it in pool]
        city_items[city] = (pool, weights)

    for eid in range(1, num_rows + 1):
        city = CITIES[(eid - 1) % len(CITIES)] if eid <= 600 else rng.choice(CITIES)
        season = rng.choice(SEASONS)
        climate = CITY_SEASON_CLIMATE[(city, season)]
        pool, weights = city_items[city]
        item = rng.choices(pool, weights=weights, k=1)[0]

        boost = CITY_ARCHETYPE_BOOST.get((city, item["style_archetype"]), 1.0)
        climate_match = 1.28 if climate in item.get("climate_bands", []) else 0.72
        engage_prob = min(0.68, 0.36 * boost * climate_match)

        r = rng.random()
        if r > engage_prob:
            ev = "impression"
        else:
            sub = rng.random()
            if sub < 0.44:
                ev = "click"
            elif sub < 0.67:
                ev = "like"
            elif sub < 0.85:
                ev = "save"
            else:
                ev = "purchase"

        age_band = rng.choices(AGE_BANDS, weights=[0.17, 0.36, 0.25, 0.14, 0.08], k=1)[0]
        c_seasons = item.get("color_seasons") or color_seasons_all
        color_season = rng.choice(c_seasons) if rng.random() < 0.78 else rng.choice(color_seasons_all)
        occasion = rng.choice(item.get("occasions") or ["smart-casual dinner"])

        rating = None
        if ev in ("like", "save", "purchase") and rng.random() < 0.55:
            rating = round(min(5.0, max(3.2, rng.gauss(item["rating"], 0.32))), 1)

        spend = float(item.get("price_usd") or 0.0) if ev == "purchase" else 0.0
        d_lo, d_hi = season_months[season]
        ts = base_ts + timedelta(days=rng.randint(d_lo, d_hi), seconds=rng.randint(0, 86399))

        cols["event_id"].append(eid)
        cols["item_id"].append(item["item_id"])
        cols["domain"].append(item["domain"])
        cols["category"].append(item["category"])
        cols["style_archetype"].append(item["style_archetype"])
        cols["city"].append(city)
        cols["season"].append(season)
        cols["climate_band"].append(climate)
        cols["age_band"].append(age_band)
        cols["color_season"].append(color_season)
        cols["occasion"].append(occasion)
        cols["event_type"].append(ev)
        cols["rating"].append(rating)
        cols["spend_usd"].append(spend)
        cols["event_ts"].append(ts)

    return pa.table(cols, schema=INTERACTIONS_ARROW_SCHEMA)


def build_trends_table(seed: int = 42) -> pa.Table:
    rng = random.Random(seed + 1)
    # Distinct (domain, category, style_archetype, top_color, avg_price)
    combos: dict[tuple[str, str, str], dict] = {}
    for it in CATALOG_ITEMS:
        key = (it["domain"], it["category"], it["style_archetype"])
        if key not in combos:
            combos[key] = {
                "color": (it.get("colors") or ["neutral"])[0],
                "prices": [],
                "ratings": [],
                "climates": set(),
            }
        combos[key]["prices"].append(float(it.get("price_usd") or 25.0))
        combos[key]["ratings"].append(float(it.get("rating") or 4.7))
        combos[key]["climates"].update(it.get("climate_bands") or [])

    # Keep ~15 core combos across 6 cities x 4 seasons x 3 key age cohorts (or full combos) -> ~1,200+ rows
    cols: dict[str, list] = {f.name: [] for f in TRENDS_ARROW_SCHEMA}
    tid = 1
    for city in CITIES:
        for season in SEASONS:
            climate = CITY_SEASON_CLIMATE[(city, season)]
            for (domain, category, archetype), meta in sorted(combos.items()):
                boost = CITY_ARCHETYPE_BOOST.get((city, archetype), 1.0)
                c_match = 1.25 if climate in meta["climates"] else 0.78
                raw_lift = (boost * c_match - 0.92) * 58.0 + rng.uniform(-6.0, 9.5)
                lift = round(max(-12.0, min(68.0, raw_lift)), 1)
                demand = round(min(99.5, max(28.0, 56.0 * boost * c_match + rng.uniform(-5, 8))), 1)
                sessions = int(max(140, 900 * boost * c_match * rng.uniform(0.65, 1.45)))
                avg_rating = round(min(5.0, sum(meta["ratings"]) / len(meta["ratings"]) + rng.uniform(-0.1, 0.08)), 2)
                avg_spend = round(sum(meta["prices"]) / len(meta["prices"]) * rng.uniform(0.92, 1.12), 2)
                if lift >= 32:
                    badge = "Surging"
                elif lift >= 16:
                    badge = "Trending Up"
                elif lift >= 4:
                    badge = "Steady Favorite"
                else:
                    badge = "Seasonal Niche"

                cols["trend_id"].append(tid)
                cols["city"].append(city)
                cols["season"].append(season)
                cols["climate_band"].append(climate)
                cols["domain"].append(domain)
                cols["category"].append(category)
                cols["style_archetype"].append(archetype)
                cols["top_color"].append(meta["color"])
                cols["age_band"].append("all")
                cols["trend_lift_pct"].append(lift)
                cols["demand_index"].append(demand)
                cols["historical_sessions"].append(sessions)
                cols["avg_rating"].append(avg_rating)
                cols["avg_spend_usd"].append(avg_spend)
                cols["trend_badge"].append(badge)
                tid += 1

    return pa.table(cols, schema=TRENDS_ARROW_SCHEMA)


def _write_local_iceberg_warehouse(out_dir: Path, interactions: pa.Table, trends: pa.Table) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    db_path = out_dir / "_pyiceberg_catalog.db"

    catalog = SqlCatalog(
        "aurarec_local",
        **{
            "uri": f"sqlite:///{db_path}",
            "warehouse": f"file://{out_dir}",
        },
    )
    catalog.create_namespace_if_not_exists("iceberg")

    for name, ice_schema, arrow_tbl in [
        ("user_interaction_history", INTERACTIONS_ICEBERG_SCHEMA, interactions),
        ("regional_style_cuisine_trends", TRENDS_ICEBERG_SCHEMA, trends),
    ]:
        tbl_loc = f"file://{out_dir / name}"
        tbl = catalog.create_table(
            f"iceberg.{name}",
            schema=ice_schema,
            location=tbl_loc,
            properties={"format-version": "2", "write.parquet.compression-codec": "snappy"},
        )
        tbl.append(arrow_tbl)

        # Write Hadoop-style v1.metadata.json + version-hint.text alongside PyIceberg metadata
        meta_dir = out_dir / name / "metadata"
        latest_meta = Path(tbl.metadata_location.replace("file://", ""))
        v1_path = meta_dir / "v1.metadata.json"
        shutil.copy2(latest_meta, v1_path)
        (meta_dir / "version-hint.text").write_text("1", encoding="utf-8")

        # Verify clean round-trip scan through PyIceberg
        scanned = tbl.scan().to_arrow()
        parquet_files = list((out_dir / name / "data").glob("*.parquet"))
        size_kb = sum(p.stat().st_size for p in parquet_files) / 1024
        print(
            f"  [LOCAL ICEBERG OK] {name}: {scanned.num_rows:,} rows | "
            f"{len(parquet_files)} parquet ({size_kb:.1f} KB) | "
            f"meta={latest_meta.name} + v1.metadata.json + version-hint.text"
        )


def _write_gcs_iceberg_warehouse(bucket: str, prefix: str, project_id: str, interactions: pa.Table, trends: pa.Table) -> None:
    """Write Apache Iceberg v2 tables directly to GCS so all internal manifest paths use gs:// URIs."""
    from google.cloud import storage

    gcs_client = storage.Client(project=project_id)
    gcs_bucket = gcs_client.bucket(bucket)

    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "catalog.db"
        warehouse_uri = f"gs://{bucket}/{prefix.strip('/')}"
        catalog = SqlCatalog(
            "aurarec_gcs",
            **{
                "uri": f"sqlite:///{db_path}",
                "warehouse": warehouse_uri,
                "gcs.project-id": project_id,
                "py-io-impl": "pyiceberg.io.pyarrow.PyArrowFileIO",
            },
        )
        catalog.create_namespace_if_not_exists("aurarec")

        for name, ice_schema, arrow_tbl in [
            ("user_interaction_history", INTERACTIONS_ICEBERG_SCHEMA, interactions),
            ("regional_style_cuisine_trends", TRENDS_ICEBERG_SCHEMA, trends),
        ]:
            # Clean prior objects for this table to guarantee zero schema-evolution / clean snapshot
            tbl_prefix = f"{prefix.strip('/')}/{name}/"
            old_blobs = list(gcs_bucket.list_blobs(prefix=tbl_prefix))
            if old_blobs:
                gcs_bucket.delete_blobs(old_blobs)

            tbl_uri = f"gs://{bucket}/{prefix.strip('/')}/{name}"
            tbl = catalog.create_table(
                f"aurarec.{name}",
                schema=ice_schema,
                location=tbl_uri,
                properties={"format-version": "2", "write.parquet.compression-codec": "snappy"},
            )
            tbl.append(arrow_tbl)

            # Copy latest metadata json to v1.metadata.json and write version-hint.text = "1"
            meta_loc = tbl.metadata_location  # gs://bucket/prefix/name/metadata/00001-....metadata.json
            src_blob_name = meta_loc.replace(f"gs://{bucket}/", "")
            v1_blob_name = f"{tbl_prefix}metadata/v1.metadata.json"
            hint_blob_name = f"{tbl_prefix}metadata/version-hint.text"
            gcs_bucket.copy_blob(gcs_bucket.blob(src_blob_name), gcs_bucket, v1_blob_name)
            gcs_bucket.blob(hint_blob_name).upload_from_string("1", content_type="text/plain")

            print(
                f"  [GCS ICEBERG OK] {tbl_uri}: {arrow_tbl.num_rows:,} rows | "
                f"latest={src_blob_name.split('/')[-1]} | v1.metadata.json + version-hint.text written"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate AuraRec Apache Iceberg v2 lakehouse tables.")
    parser.add_argument("--mode", choices=["local", "gcs"], default="local")
    parser.add_argument("--rows", type=int, default=50_000, help="Number of historical interaction rows")
    parser.add_argument("--out-dir", default=str(ROOT / "data" / "iceberg_warehouse"))
    parser.add_argument("--bucket", default=os.getenv("GCS_BUCKET", "pso-query-benchmark-aurarec-usw1"))
    parser.add_argument("--prefix", default="iceberg")
    parser.add_argument("--project", default=os.getenv("GCP_PROJECT_ID", "pso-query-benchmark"))
    args = parser.parse_args()

    print(f"Generating {args.rows:,} historical interaction events & seasonal regional trends...")
    interactions = build_interactions_table(num_rows=args.rows)
    trends = build_trends_table()
    print(f"Built Arrow tables: interactions={interactions.num_rows:,} rows, trends={trends.num_rows:,} rows")

    if args.mode == "local":
        out_dir = Path(args.out_dir).resolve()
        _write_local_iceberg_warehouse(out_dir, interactions, trends)
        # Also dump compact summary stats for docs/verification
        stats_dir = out_dir / "_summary"
        stats_dir.mkdir(exist_ok=True)
        pq.write_table(trends, stats_dir / "trends_preview.parquet")
        print(f"\nLocal Apache Iceberg v2 warehouse ready at: {out_dir}")
        print(f"After confirming & creating gs://{args.bucket}, run:")
        print(f"  .venv/bin/python scripts/attach_iceberg.py --bucket {args.bucket}")
    else:
        _write_gcs_iceberg_warehouse(args.bucket, args.prefix, args.project, interactions, trends)
        print("\nGCS Apache Iceberg v2 warehouse published cleanly!")


if __name__ == "__main__":
    main()
