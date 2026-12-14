"""Inspect live AlloyDB Express PG18 capabilities, extensions, flags, and ai.* signatures."""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import psycopg

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env.local")

HOST = os.getenv("DB_HOST", "6a3e8f81-8bfd-4824-9ae3-08ee783f9630.a.us-west1.alloydb.s.cloud.goog")
PORT = int(os.getenv("DB_PORT", "5432"))
USER = os.getenv("DB_USER", "postgres")
PASSWORD = os.getenv("DB_PASSWORD", "")
TARGET_DB = os.getenv("DB_NAME", "aurarec")


def connect(dbname: str, autocommit: bool = True):
    return psycopg.connect(
        host=HOST,
        port=PORT,
        user=USER,
        password=PASSWORD,
        dbname=dbname,
        sslmode="require",
        connect_timeout=45,
        autocommit=autocommit,
    )


def main():
    print(f"Connecting to {HOST}:{PORT} as {USER}...")
    with connect("postgres") as conn:
        ver = conn.execute("SELECT version()").fetchone()[0]
        print(f"VERSION: {ver}")
        # Create target database if missing
        exists = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (TARGET_DB,)
        ).fetchone()
        if not exists:
            conn.execute(f'CREATE DATABASE "{TARGET_DB}"')
            print(f"Created database: {TARGET_DB}")
        else:
            print(f"Database exists: {TARGET_DB}")

    with connect(TARGET_DB) as conn:
        print("\n=== AVAILABLE KEY EXTENSIONS ===")
        rows = conn.execute(
            """
            SELECT name, default_version, installed_version, comment
            FROM pg_available_extensions
            WHERE name IN (
                'vector', 'alloydb_scann', 'google_ml_integration',
                'google_columnar_engine', 'pg_textsearch', 'rum',
                'postgis', 'pg_trgm', 'cube', 'earthdistance',
                'alloydb_ai_nl', 'pg_stat_statements', 'uuid-ossp'
            )
            OR name LIKE '%text%' OR name LIKE '%bm25%' OR name LIKE '%search%'
            OR name LIKE '%iceberg%' OR name LIKE '%ml%' OR name LIKE '%scann%'
            ORDER BY name
            """
        ).fetchall()
        for r in rows:
            print(f"  {r[0]:30s} default={str(r[1]):10s} installed={str(r[2]):10s} | {(r[3] or '')[:60]}")

        print("\n=== ENABLE EXTENSIONS ===")
        for ext in [
            "vector",
            "alloydb_scann",
            "google_ml_integration",
            "google_columnar_engine",
            "pg_textsearch",
            "rum",
            "postgis",
            "pg_trgm",
        ]:
            try:
                conn.execute(f'CREATE EXTENSION IF NOT EXISTS "{ext}" CASCADE')
                print(f"  [OK] {ext}")
            except Exception as e:
                print(f"  [SKIP] {ext}: {str(e).splitlines()[0]}")

        print("\n=== ACCESS METHODS (pg_am) ===")
        for r in conn.execute("SELECT amname, amtype FROM pg_am ORDER BY amtype, amname").fetchall():
            print(f"  {r[0]:25s} type={r[1]}")

        print("\n=== KEY GUC FLAGS ===")
        for r in conn.execute(
            """
            SELECT name, setting, unit
            FROM pg_settings
            WHERE name LIKE 'google_columnar_engine.%'
               OR name LIKE 'google_ml_integration.%'
               OR name LIKE 'scann.%'
            ORDER BY name
            """
        ).fetchall():
            if any(k in r[0] for k in ["enabled", "iceberg", "memory_size", "auto_columnar", "ai_function", "ai_query", "preview", "default_llm", "model_support", "faster_embedding", "inline_filtering", "group_size", "cost_optimized"]):
                print(f"  {r[0]:60s} = {r[1]} {r[2] or ''}")

        print("\n=== SCHEMAS ===")
        for r in conn.execute("SELECT nspname FROM pg_namespace WHERE nspname NOT LIKE 'pg_%' AND nspname <> 'information_schema' ORDER BY 1"):
            print(f"  {r[0]}")

        print("\n=== ai.* AND google_ml.* FUNCTIONS (selected) ===")
        for r in conn.execute(
            """
            SELECT n.nspname, p.proname, pg_get_function_identity_arguments(p.oid) AS args,
                   pg_get_function_result(p.oid) AS ret
            FROM pg_proc p
            JOIN pg_namespace n ON n.oid = p.pronamespace
            WHERE (n.nspname IN ('ai', 'google_ml', 'alloydb_ai')
                   OR p.proname IN ('embedding', 'google_columnar_engine_add', 'google_columnar_engine_refresh'))
              AND p.proname NOT LIKE '\\_%'
            ORDER BY n.nspname, p.proname, args
            """
        ).fetchall():
            if any(k in r[1] for k in ["if", "rank", "generate", "classify", "extract", "embed", "hybrid", "summarize", "sentiment", "forecast", "create_model", "model", "columnar_engine_add", "columnar_engine_refresh", "list"]):
                print(f"  {r[0]}.{r[1]}({r[2]}) -> {r[3]}")

        print("\n=== REGISTERED MODELS ===")
        for view in ["google_ml.model_info_view", "google_ml.models"]:
            try:
                cols = [d.name for d in conn.execute(f"SELECT * FROM {view} LIMIT 0").description]
                mrows = conn.execute(f"SELECT * FROM {view} LIMIT 30").fetchall()
                print(f"  View {view} ({len(mrows)} rows): cols={cols[:8]}")
                for mr in mrows:
                    print(f"    {mr[:6]}")
                break
            except Exception as e:
                print(f"  [{view}]: {str(e).splitlines()[0]}")

        print("\n=== COLUMNAR ENGINE FUNCTIONS ===")
        for r in conn.execute(
            """
            SELECT n.nspname, p.proname, pg_get_function_identity_arguments(p.oid)
            FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
            WHERE p.proname LIKE '%iceberg%' OR p.proname LIKE 'google_columnar_engine_%'
            ORDER BY 1, 2 LIMIT 30
            """
        ).fetchall():
            print(f"  {r[0]}.{r[1]}({r[2]})")

        print("\n=== LIVE EMBEDDING & AI FUNCTION SMOKE TESTS ===")
        tests = [
            ("embedding(text-embedding-005)", "SELECT vector_dims(embedding('text-embedding-005', 'breathable linen summer dress')::vector)"),
            ("ai.if(prompt)", "SELECT ai.if(prompt => 'Is linen a breathable fabric for warm weather? Answer yes or no.')"),
            ("ai.generate(prompt)", "SELECT left(ai.generate(prompt => 'Give a 1-sentence pairing for emerald linen dress and spicy Thai food.'), 180)"),
            ("ai.rank(prompt)", "SELECT ai.rank(prompt => 'Rate 0-1 how well spicy ramen matches a cold rainy evening: Rich tonkotsu chili ramen.')"),
        ]
        for label, sql in tests:
            try:
                res = conn.execute(sql).fetchone()
                print(f"  [OK] {label}: {res}")
            except Exception as e:
                print(f"  [ERR] {label}: {str(e).splitlines()[0]}")


if __name__ == "__main__":
    main()
