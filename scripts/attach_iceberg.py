"""Publish Apache Iceberg v2 tables to an existing GCS bucket and attach them in AlloyDB Express.

Run this AFTER creating the GCS bucket and granting roles/storage.objectViewer to
service-<PROJECT_NUMBER>@gcp-sa-alloydb.iam.gserviceaccount.com.

Usage:
  .venv/bin/python scripts/attach_iceberg.py --bucket pso-query-benchmark-aurarec-usw1
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv
import psycopg

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env.local")


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish Iceberg tables to GCS and attach via USING iceberg.")
    parser.add_argument("--bucket", default=os.getenv("GCS_BUCKET", "pso-query-benchmark-aurarec-usw1"))
    parser.add_argument("--project", default=os.getenv("GCP_PROJECT_ID", "pso-query-benchmark"))
    parser.add_argument("--project-number", default=os.getenv("GCP_PROJECT_NUMBER", "815285974600"))
    parser.add_argument("--rows", type=int, default=50_000)
    parser.add_argument("--skip-generate", action="store_true")
    parser.add_argument("--skip-iam", action="store_true")
    args = parser.parse_args()

    if not args.skip_iam:
        env = os.environ.copy()
        prev = env.get("CLOUDSDK_METRICS_ENVIRONMENT", "")
        env["CLOUDSDK_METRICS_ENVIRONMENT"] = f"{prev} datacloud.antigravity".strip()
        cluster = os.getenv("ALLOYDB_CLUSTER", "aurarec-express-v2")
        region = os.getenv("GCP_REGION", "us-west1")
        # AlloyDB Express uses a per-cluster serviceAccountEmail (e.g. c-...@gcp-sa-alloydb.iam.gserviceaccount.com)
        sa = subprocess.check_output(
            [
                "gcloud", "-q", "--configuration=default",
                "alpha", "alloydb", "clusters", "describe", cluster,
                f"--region={region}", f"--project={args.project}",
                "--format=value(serviceAccountEmail)",
            ],
            env=env, text=True,
        ).strip() or f"service-{args.project_number}@gcp-sa-alloydb.iam.gserviceaccount.com"
        print(f"==> 1. Granting roles/storage.objectViewer on gs://{args.bucket} to cluster SA {sa}...")
        subprocess.run(
            [
                "gcloud", "-q", "--configuration=default",
                "storage", "buckets", "add-iam-policy-binding", f"gs://{args.bucket}",
                f"--member=serviceAccount:{sa}",
                "--role=roles/storage.objectViewer",
            ],
            check=True,
            env=env,
        )

    if not args.skip_generate:
        print(f"==> 2. Writing Apache Iceberg v2 warehouse ({args.rows:,} rows) directly to gs://{args.bucket}/iceberg/...")
        subprocess.run(
            [
                sys.executable, str(ROOT / "scripts" / "generate_iceberg.py"),
                "--mode", "gcs",
                "--bucket", args.bucket,
                "--project", args.project,
                "--rows", str(args.rows),
            ],
            check=True,
        )

    print("==> 3. Registering native `USING iceberg` tables in AlloyDB Express & populating Columnar Engine...")
    sql_text = (ROOT / "db" / "03_iceberg_tables.sql").read_text(encoding="utf-8")
    sql_text = sql_text.replace("__GCS_BUCKET__", args.bucket)

    host = os.getenv("DB_HOST", "6a3e8f81-8bfd-4824-9ae3-08ee783f9630.a.us-west1.alloydb.s.cloud.goog").rstrip(".")
    with psycopg.connect(
        host=host,
        port=int(os.getenv("DB_PORT", "5432")),
        user=os.getenv("DB_USER", "postgres"),
        password=os.environ["DB_PASSWORD"],
        dbname=os.getenv("DB_NAME", "aurarec"),
        sslmode="require",
        autocommit=True,
        connect_timeout=40,
    ) as conn:
        statements = [s.strip() for s in sql_text.split(";") if s.strip() and not all(ln.strip().startswith("--") or not ln.strip() for ln in s.splitlines())]
        for stmt in statements:
            first = next((ln.strip() for ln in stmt.splitlines() if ln.strip() and not ln.strip().startswith("--")), "")
            print(f"  Running: {first[:90]}...")
            try:
                cur = conn.execute(stmt)
                if cur.description:
                    rows = cur.fetchall()
                    for r in rows[:12]:
                        print(f"    -> {r}")
                    if len(rows) > 12:
                        print(f"    ... ({len(rows)} total rows)")
            except Exception as exc:
                print(f"  [WARN/ERR]: {exc}")

        print("\n==> 4. Checking pg_am & Columnar Engine status:")
        for r in conn.execute(
            """
            SELECT c.relname, a.amname
            FROM pg_class c JOIN pg_am a ON a.oid = c.relam
            WHERE a.amname = 'iceberg'
            ORDER BY c.relname
            """
        ):
            print(f"  Iceberg TAM table: {r[0]} (am={r[1]})")

        try:
            for r in conn.execute("SELECT schema_name, relation_name, status, size, block_count_in_cc FROM g_columnar_relations"):
                print(f"  Columnar cache: {r}")
        except Exception as exc:
            print(f"  (g_columnar_relations info: {exc})")

    print("\nDone! Direct Iceberg Access is live on AlloyDB Express.")


if __name__ == "__main__":
    main()
