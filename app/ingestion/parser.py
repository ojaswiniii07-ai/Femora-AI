"""Layer 1 — Raw-input parser.

Accepts heterogeneous raw inputs (dicts from JSON bodies, CSV rows as
dicts from csv.DictReader) and normalises them into validated DailyLog
domain objects.

Design notes
------------
* All field coercion happens through Pydantic validation — the parser
  is intentionally thin: clean → instantiate → return.
* CSV date strings are normalised to ISO-8601 (YYYY-MM-DD) before
  being handed to Pydantic.
* Malformed records raise ValueError with a human-readable message
  so the API layer can propagate a 422 response.
"""

from __future__ import annotations

import csv
import io
import logging
from datetime import date
from typing import Any, Dict, List

from pydantic import ValidationError

from app.ingestion.schemas import DailyLog

logger = logging.getLogger("femora.ingestion.parser")


def _coerce_date(value: Any) -> date:
    """Convert a date-like value (str, datetime.date) to date."""
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return date.fromisoformat(value.strip())
    raise TypeError(f"Cannot convert {type(value).__name__!r} to date")


def parse_record(raw: Dict[str, Any]) -> DailyLog:
    """Parse and validate a single raw dictionary into a DailyLog.

    Parameters
    ----------
    raw:
        Arbitrary dict, e.g. deserialized JSON or a CSV row.

    Returns
    -------
    DailyLog
        Validated canonical domain object.

    Raises
    ------
    ValueError
        If validation fails (delegates to Pydantic's ValidationError).
    """
    try:
        # Normalise date field before handing to pydantic
        if "date" in raw:
            raw = {**raw, "date": _coerce_date(raw["date"])}

        return DailyLog(**raw)
    except ValidationError as exc:
        errors = "; ".join(
            f"{'.'.join(str(l) for l in e['loc'])}: {e['msg']}"
            for e in exc.errors()
        )
        raise ValueError(f"Validation failed for log record: {errors}") from exc


def parse_records(raw_list: List[Dict[str, Any]]) -> List[DailyLog]:
    """Parse and validate a list of raw dictionaries.

    Invalid records are logged and skipped — the caller receives only
    successfully parsed logs along with a list of per-record errors.

    Returns
    -------
    tuple[list[DailyLog], list[str]]
        Tuple of (valid_logs, error_messages).
    """
    valid: List[DailyLog] = []
    errors: List[str] = []

    for idx, raw in enumerate(raw_list):
        try:
            valid.append(parse_record(raw))
        except (ValueError, TypeError) as exc:
            msg = f"Record[{idx}]: {exc}"
            logger.warning(msg)
            errors.append(msg)

    return valid, errors


def parse_csv(csv_content: str) -> tuple[list[DailyLog], list[str]]:
    """Parse CSV text (with header row) into DailyLog objects.

    Parameters
    ----------
    csv_content:
        Raw CSV string content.

    Returns
    -------
    tuple[list[DailyLog], list[str]]
        Tuple of (valid_logs, error_messages).
    """
    reader = csv.DictReader(io.StringIO(csv_content.strip()))
    raw_records: List[Dict[str, Any]] = []

    for row in reader:
        # csv.DictReader gives all values as strings; coerce numerics
        coerced: Dict[str, Any] = {}
        for key, val in row.items():
            key = key.strip()
            val = val.strip() if val else val

            if key in {"energy_level", "mood_score", "sleep_hours", "symptom_severity"}:
                try:
                    coerced[key] = float(val) if val != "" else None
                except ValueError:
                    coerced[key] = val  # let Pydantic raise the error
            elif key in {"flow_intensity"}:
                coerced[key] = int(val) if val not in ("", "None", "null") else None
            elif key == "is_period_start":
                coerced[key] = val.lower() in ("true", "1", "yes")
            else:
                coerced[key] = val if val != "" else None

        raw_records.append(coerced)

    return parse_records(raw_records)
