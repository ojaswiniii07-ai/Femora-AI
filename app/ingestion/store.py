"""Layer 1 — Append-only in-process data store.

Architecture note
-----------------
This module is intentionally a thin, in-memory store keyed by user_id.
It exposes the same interface a database adapter would so that swapping
it for SQLite / PostgreSQL in a later layer requires zero changes to the
service or router code — only this module needs replacement.

Thread safety
-------------
FastAPI runs request handlers in async event-loop tasks. For the current
in-process store a plain dict is sufficient. When the store is replaced
with a real DB, transactions and connection pooling are handled there.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from datetime import date
from typing import Dict, List, Optional

from app.ingestion.schemas import DailyLog

logger = logging.getLogger("femora.ingestion.store")

# ── In-process storage ────────────────────────────────────────────────────────
# Structure: { user_id: [DailyLog, ...] }  — lists are kept date-sorted
_store: Dict[str, List[DailyLog]] = defaultdict(list)


def _sorted_insert(logs: List[DailyLog], new_log: DailyLog) -> None:
    """Insert new_log into an already-sorted list maintaining date order.

    If a log for the same date already exists it is *replaced* (upsert
    semantics) — idempotent re-ingestion is safe.
    """
    for i, existing in enumerate(logs):
        if existing.date == new_log.date:
            logs[i] = new_log
            logger.debug("Upserted log for %s @ %s", new_log.user_id, new_log.date)
            return
        if existing.date > new_log.date:
            logs.insert(i, new_log)
            return
    logs.append(new_log)


def append_log(log: DailyLog) -> int:
    """Persist a single DailyLog and return the new record count for the user.

    Parameters
    ----------
    log:
        Validated DailyLog domain object.

    Returns
    -------
    int
        Total number of records stored for log.user_id after this call.
    """
    _sorted_insert(_store[log.user_id], log)
    count = len(_store[log.user_id])
    logger.info("Stored log for user=%s date=%s  (total=%d)", log.user_id, log.date, count)
    return count


def get_user_logs(
    user_id: str,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> List[DailyLog]:
    """Retrieve sorted logs for a user, optionally filtered by date range.

    Parameters
    ----------
    user_id:
        Unique user identifier.
    start_date:
        Inclusive lower bound (defaults to earliest stored).
    end_date:
        Inclusive upper bound (defaults to latest stored).

    Returns
    -------
    list[DailyLog]
        Date-sorted list of matching logs (may be empty).
    """
    logs = _store.get(user_id, [])
    if start_date:
        logs = [l for l in logs if l.date >= start_date]
    if end_date:
        logs = [l for l in logs if l.date <= end_date]
    return logs


def get_all_user_ids() -> List[str]:
    """Return all user IDs that have at least one stored log."""
    return list(_store.keys())


def record_count(user_id: str) -> int:
    """Return the number of stored logs for a given user."""
    return len(_store.get(user_id, []))


def clear_user_logs(user_id: str) -> None:
    """Remove all logs for a user (used in tests / admin operations)."""
    _store.pop(user_id, None)


def clear_all() -> None:
    """Wipe the entire store (used in tests only)."""
    _store.clear()
