"""Health check and live AlloyDB Express capability introspection."""
from __future__ import annotations

from fastapi import APIRouter

from app.config import get_settings
from app.db import last_connect_ms, query_all, query_one
from app.services.recommender import detect_capabilities

router = APIRouter(prefix="/api/v1", tags=["System & AlloyDB Introspection"])


@router.get("/health", summary="Health & AlloyDB Express liveness (handles auto-pause wake)")
async def health() -> dict:
    settings = get_settings()
    try:
        row, ms = query_one("SELECT version() AS pg_version, current_database() AS db, now() AS server_time")
        counts, _ = query_all(
            "SELECT domain, COUNT(*)::int AS cnt, COUNT(embedding)::int AS embedded FROM catalog_items GROUP BY domain ORDER BY domain"
        )
        caps = detect_capabilities(force_refresh=False)
        return {
            "status": "healthy",
            "app": "AuraRec Recommendation API",
            "alloydb_express": {
                "project": settings.gcp_project_id,
                "region": settings.gcp_region,
                "cluster": settings.alloydb_cluster,
                "instance": settings.alloydb_instance,
                "connection_mode": "alloydb_python_connector" if settings.use_alloydb_connector else "public_dns_tls",
                "database": row["db"] if row else settings.db_name,
                "pg_version": (row["pg_version"] or "").split(" on ")[0] if row else None,
                "query_ms": ms,
                "last_connect_ms": last_connect_ms(),
            },
            "catalog_counts": counts,
            "capabilities": caps,
        }
    except Exception as exc:
        return {"status": "degraded", "error": str(exc)}


@router.get("/system/features", summary="Live AlloyDB Express extensions, flags, indexes, Columnar Engine & Iceberg status")
async def system_features() -> dict:
    caps = detect_capabilities(force_refresh=True)
    exts, _ = query_all(
        """
        SELECT extname AS name, extversion AS version
        FROM pg_extension
        WHERE extname IN (
            'vector', 'alloydb_scann', 'google_ml_integration',
            'google_columnar_engine', 'pg_textsearch', 'rum', 'postgis', 'pg_trgm'
        )
        ORDER BY extname
        """
    )
    flags, _ = query_all(
        """
        SELECT name, setting, unit
        FROM pg_settings
        WHERE name IN (
            'google_columnar_engine.enabled',
            'google_columnar_engine.enable_iceberg_reads',
            'google_columnar_engine.enable_iceberg_predicate_pushdown',
            'google_columnar_engine.memory_size_in_mb',
            'google_columnar_engine.enable_auto_columnarization',
            'google_ml_integration.default_llm_model',
            'google_ml_integration.enable_model_support',
            'google_ml_integration.enable_ai_query_engine',
            'google_ml_integration.enable_preview_ai_functions',
            'google_ml_integration.enable_ai_function_acceleration',
            'google_ml_integration.enable_cost_optimized_ai_functions',
            'google_ml_integration.enable_faster_embedding_generation',
            'scann.enable_inline_filtering'
        )
        ORDER BY name
        """
    )
    indexes, _ = query_all(
        """
        SELECT i.relname AS index_name, t.relname AS table_name, a.amname AS access_method,
               pg_size_pretty(pg_relation_size(i.oid)) AS size
        FROM pg_index ix
        JOIN pg_class i ON i.oid = ix.indexrelid
        JOIN pg_class t ON t.oid = ix.indrelid
        JOIN pg_am a ON a.oid = i.relam
        JOIN pg_namespace n ON n.oid = t.relnamespace
        WHERE n.nspname = 'public' AND t.relname IN ('catalog_items', 'user_profiles', 'user_feedback', 'recommendation_logs')
        ORDER BY t.relname, a.amname, i.relname
        """
    )
    iceberg_tables, _ = query_all(
        """
        SELECT c.relname AS table_name, a.amname AS access_method, c.reloptions
        FROM pg_class c
        JOIN pg_am a ON a.oid = c.relam
        WHERE a.amname = 'iceberg'
        ORDER BY c.relname
        """
    )
    columnar = []
    try:
        columnar, _ = query_all("SELECT * FROM g_columnar_relations LIMIT 20")
    except Exception:
        columnar = []

    return {
        "capabilities": caps,
        "extensions": exts,
        "flags": flags,
        "indexes": indexes,
        "iceberg_tables": iceberg_tables,
        "columnar_relations": columnar,
    }
