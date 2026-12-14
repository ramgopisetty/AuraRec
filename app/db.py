"""AlloyDB Express database connectivity layer.

Supports:
1. Direct TLS over AlloyDB Express Public DNS (`psycopg_pool`, `sslmode=require`)
2. AlloyDB Python Connector (`google-cloud-alloydb-connector` + `pg8000`) for
   serverless Cloud Run without static authorized IP ranges (`USE_ALLOYDB_CONNECTOR=true`).

Includes retry logic tailored for AlloyDB Express auto-pause wake-up (~20s cold wake).
"""
from __future__ import annotations

import logging
import queue
import time
from contextlib import contextmanager
from typing import Any, Iterator

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import get_settings

logger = logging.getLogger(__name__)

_pool: ConnectionPool | None = None
_connector: Any = None
_pg8000_pool: queue.LifoQueue[Any] | None = None
_last_wake_ms: float | None = None


def init_pool() -> None:
    """Initialize connection pool cleanly on FastAPI startup."""
    global _pool, _connector, _pg8000_pool
    settings = get_settings()
    if settings.use_alloydb_connector:
        from google.cloud.alloydb.connector import Connector

        if _connector is None:
            _connector = Connector()
        if _pg8000_pool is None:
            _pg8000_pool = queue.LifoQueue(maxsize=settings.db_pool_max)
        logger.info("Initialized pooled AlloyDB Python Connector for %s", settings.alloydb_instance_uri)
        return

    if _pool is not None:
        return

    host = settings.db_host.rstrip(".")
    conninfo = (
        f"host={host} port={settings.db_port} dbname={settings.db_name} "
        f"user={settings.db_user} password={settings.db_password} "
        f"sslmode=require connect_timeout=40 application_name=aurarec-api"
    )
    _pool = ConnectionPool(
        conninfo=conninfo,
        min_size=settings.db_pool_min,
        max_size=settings.db_pool_max,
        open=False,
        timeout=45.0,
        max_idle=300.0,
        reconnect_timeout=60.0,
        kwargs={"row_factory": dict_row, "autocommit": True},
    )
    _pool.open(wait=False)
    logger.info("Initialized psycopg pool for AlloyDB Express Public DNS: %s/%s", host, settings.db_name)


def close_pool() -> None:
    """Close connection pool / connector cleanly on shutdown."""
    global _pool, _connector, _pg8000_pool
    if _pool is not None:
        _pool.close()
        _pool = None
    if _pg8000_pool is not None:
        while True:
            try:
                raw = _pg8000_pool.get_nowait()
                raw.close()
            except queue.Empty:
                break
            except Exception:
                pass
        _pg8000_pool = None
    if _connector is not None:
        _connector.close()
        _connector = None


class _Pg8000DictCursor:
    """Minimal adapter aligning pg8000 DB-API cursor to dict-row fetch methods."""

    def __init__(self, raw_conn: Any):
        self._conn = raw_conn
        self._conn.autocommit = True

    def execute(self, sql: str, params: tuple | list | None = None) -> "_Pg8000DictCursor":
        cur = self._conn.cursor()
        cur.execute(sql, params or ())
        self._last = cur
        return self

    def fetchall(self) -> list[dict[str, Any]]:
        if not self._last.description:
            return []
        cols = [d[0] for d in self._last.description]
        return [dict(zip(cols, r)) for r in self._last.fetchall()]

    def fetchone(self) -> dict[str, Any] | None:
        if not self._last.description:
            return None
        row = self._last.fetchone()
        if row is None:
            return None
        cols = [d[0] for d in self._last.description]
        return dict(zip(cols, row))


@contextmanager
def get_conn(retries: int = 2) -> Iterator[Any]:
    """Yield an autocommit dict-row connection with auto-pause wake-up retry."""
    global _last_wake_ms
    settings = get_settings()
    if settings.use_alloydb_connector:
        from google.cloud.alloydb.connector import IPTypes

        if _connector is None or _pg8000_pool is None:
            init_pool()
        assert _pg8000_pool is not None
        last_err: Exception | None = None
        for attempt in range(retries + 1):
            t0 = time.perf_counter()
            raw = None
            from_pool = False
            try:
                try:
                    raw = _pg8000_pool.get_nowait()
                    from_pool = True
                    # Fast liveness check on pooled connection
                    c_chk = raw.cursor()
                    c_chk.execute("SELECT 1")
                    c_chk.close()
                except queue.Empty:
                    raw = None
                    from_pool = False
                except Exception:
                    # Stale socket (e.g., after AlloyDB Express auto-pause) -> discard & reconnect
                    try:
                        raw.close()
                    except Exception:
                        pass
                    raw = None
                    from_pool = False

                if raw is None:
                    raw = _connector.connect(
                        settings.alloydb_instance_uri,
                        "pg8000",
                        user=settings.db_user,
                        password=settings.db_password,
                        db=settings.db_name,
                        ip_type=IPTypes.PUBLIC,
                    )
                    raw.autocommit = True
                _last_wake_ms = round((time.perf_counter() - t0) * 1000, 1)
                broken = False
                try:
                    yield _Pg8000DictCursor(raw)
                except Exception as inner_exc:
                    if any(k in type(inner_exc).__name__.lower() for k in ("interface", "broken", "timeout", "connection")):
                        broken = True
                    raise
                finally:
                    if raw is not None:
                        if broken:
                            try:
                                raw.close()
                            except Exception:
                                pass
                        else:
                            try:
                                _pg8000_pool.put_nowait(raw)
                            except queue.Full:
                                try:
                                    raw.close()
                                except Exception:
                                    pass
                return
            except Exception as exc:
                last_err = exc
                if raw is not None and not from_pool:
                    try:
                        raw.close()
                    except Exception:
                        pass
                # Only retry connection acquisition failures, not caller SQL errors
                if from_pool or any(k in type(exc).__name__.lower() for k in ("interface", "operational", "timeout", "connection", "oserror")):
                    logger.warning("AlloyDB connector attempt %d failed (possible auto-pause wake): %s", attempt + 1, exc)
                    if attempt < retries:
                        time.sleep(3.0 * (attempt + 1))
                        continue
                raise
        raise last_err  # type: ignore[misc]

    if _pool is None:
        init_pool()
    assert _pool is not None

    last_err = None
    for attempt in range(retries + 1):
        t0 = time.perf_counter()
        try:
            with _pool.connection(timeout=45.0) as conn:
                # Lightweight liveness check only on retry
                if attempt > 0:
                    conn.execute("SELECT 1")
                _last_wake_ms = round((time.perf_counter() - t0) * 1000, 1)
                yield conn
                return
        except (psycopg.OperationalError, psycopg.InterfaceError) as exc:
            last_err = exc
            logger.warning("AlloyDB connection attempt %d failed (possible auto-pause wake): %s", attempt + 1, exc)
            if attempt < retries:
                time.sleep(3.0 * (attempt + 1))
    raise last_err  # type: ignore[misc]


def last_connect_ms() -> float | None:
    return _last_wake_ms


def query_all(sql: str, params: tuple | list | None = None, session_sets: list[str] | None = None) -> tuple[list[dict[str, Any]], float]:
    """Execute a query returning (rows, elapsed_ms)."""
    t0 = time.perf_counter()
    with get_conn() as conn:
        if session_sets:
            for stmt in session_sets:
                conn.execute(stmt)
        rows = conn.execute(sql, params or ()).fetchall()
    return list(rows), round((time.perf_counter() - t0) * 1000, 1)


def query_one(sql: str, params: tuple | list | None = None, session_sets: list[str] | None = None) -> tuple[dict[str, Any] | None, float]:
    """Execute a query returning (single_row_or_none, elapsed_ms)."""
    t0 = time.perf_counter()
    with get_conn() as conn:
        if session_sets:
            for stmt in session_sets:
                conn.execute(stmt)
        row = conn.execute(sql, params or ()).fetchone()
    return row, round((time.perf_counter() - t0) * 1000, 1)
