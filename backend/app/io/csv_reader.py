"""Read a single-lead or multi-lead ECG signal from a CSV file."""
from __future__ import annotations

import csv
import io
import math
from dataclasses import dataclass

import numpy as np

from app.io.validators import IngestionError

_TIME_COLUMNS = {"time", "time_sec", "timestamp", "sample", "sample_index", "index"}
_LEAD_ALIASES = {
    "mlii": "MLII", "ml ii": "MLII", "lead ii": "Lead II", "lead-ii": "Lead II",
    "ii": "Lead II", "ecg ii": "Lead II", "ecg lead ii": "Lead II",
}

@dataclass(frozen=True)
class SignalData:
    values: np.ndarray
    lead_used: str
    lead_validated: bool
    y_unit: str = "input units"

def _delimiter(text: str) -> str:
    sample = "\n".join(text.splitlines()[:20])
    try:
        return csv.Sniffer().sniff(sample, delimiters=",;\t").delimiter
    except csv.Error:
        return ","

def _is_number(value: str) -> bool:
    try:
        number = float(value.strip())
    except (TypeError, ValueError):
        return False
    return math.isfinite(number)

def _normalise_name(name: str) -> str:
    return " ".join(name.strip().lower().replace("_", " ").split())

def read_signal_csv(content: bytes, lead_name: str | None = None) -> SignalData:
    if not content:
        raise IngestionError("INVALID_REQUEST", 400, "The signal CSV file is empty.")
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise IngestionError("UNSUPPORTED_FORMAT", 415, "Signal CSV must be UTF-8 encoded.") from exc
    if "\x00" in text:
        raise IngestionError("UNSUPPORTED_FORMAT", 415, "Signal CSV contains binary data.")

    delimiter = _delimiter(text)
    rows = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    rows = [row for row in rows if row and any(cell.strip() for cell in row)]
    if not rows:
        raise IngestionError("INVALID_REQUEST", 400, "The signal CSV contains no samples.")

    first = [cell.strip() for cell in rows[0]]
    has_header = not all(_is_number(cell) for cell in first)
    if has_header:
        headers = [cell.strip() for cell in first]
        if any(not name for name in headers) or len({h.lower() for h in headers}) != len(headers):
            raise IngestionError("INVALID_REQUEST", 400, "CSV column names must be non-empty and unique.")
        data_rows = rows[1:]
    else:
        headers = [f"signal_{i}" for i in range(len(first))]
        data_rows = rows

    if not data_rows:
        raise IngestionError("SIGNAL_TOO_SHORT", 422, "The signal CSV contains no sample rows.")
    width = len(headers)
    if any(len(row) != width for row in data_rows):
        raise IngestionError("INVALID_REQUEST", 400, "Signal CSV rows have inconsistent column counts.")

    candidates = [i for i, name in enumerate(headers) if _normalise_name(name) not in _TIME_COLUMNS]
    numeric_columns: dict[int, np.ndarray] = {}
    for index in candidates:
        values: list[float] = []
        valid = True
        for row in data_rows:
            cell = row[index].strip()
            try:
                value = float(cell)
            except ValueError:
                valid = False
                break
            if not math.isfinite(value):
                valid = False
                break
            values.append(value)
        if valid and values:
            numeric_columns[index] = np.asarray(values, dtype=np.float64)

    if lead_name:
        wanted = _normalise_name(lead_name)
        match = next((i for i, h in enumerate(headers) if _normalise_name(h) == wanted), None)
        if match is None or match not in numeric_columns:
            raise IngestionError(
                "UNSUPPORTED_LEAD", 422,
                f"Requested lead '{lead_name}' was not found as a numeric CSV column.",
                {"available_columns": headers},
            )
        selected = match
    else:
        validated_matches = [
            i for i, h in enumerate(headers)
            if _normalise_name(h) in _LEAD_ALIASES and i in numeric_columns
        ]
        if validated_matches:
            selected = next((i for i in validated_matches if _normalise_name(headers[i]) == "mlii"), validated_matches[0])
        elif len(numeric_columns) == 1:
            selected = next(iter(numeric_columns))
        elif not numeric_columns:
            raise IngestionError("INVALID_REQUEST", 400, "No numeric ECG signal column was found.")
        else:
            raise IngestionError(
                "UNSUPPORTED_LEAD", 422,
                "Multiple signal columns were found; specify lead_name to select one.",
                {"available_signal_columns": [headers[i] for i in numeric_columns]},
            )

    selected_name = headers[selected]
    validated = _normalise_name(selected_name) in _LEAD_ALIASES
    return SignalData(values=numeric_columns[selected], lead_used=selected_name, lead_validated=validated)
