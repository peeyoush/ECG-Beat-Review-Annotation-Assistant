"""Parse the project's tab/whitespace/comma-delimited annotation text export."""
from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass

from app.io.validators import IngestionError

AAMI_MAP = {
    "N": "N", "L": "N", "R": "N", "e": "N", "j": "N",
    "A": "S", "a": "S", "J": "S", "S": "S",
    "V": "V", "E": "V", "F": "F", "/": "Q", "f": "Q", "Q": "Q",
}
BEAT_SYMBOLS = frozenset(AAMI_MAP)
MASK_SYMBOLS = frozenset({"~", "|", "!", "[", "]"})
KEEP_SYMBOLS = frozenset({"x", "+", '"'})
KNOWN_SYMBOLS = BEAT_SYMBOLS | MASK_SYMBOLS | KEEP_SYMBOLS

@dataclass(frozen=True)
class AnnotationEvent:
    sample_index: int
    symbol: str

def _split_line(line: str) -> list[str]:
    if "\t" in line:
        return [part.strip() for part in line.rstrip("\r\n").split("\t")]
    if "," in line:
        try:
            return [part.strip() for part in next(csv.reader([line], skipinitialspace=True))]
        except (csv.Error, StopIteration):
            return []
    return re.split(r"\s+", line.strip())

def parse_annotation_text(content: bytes | str) -> list[AnnotationEvent]:
    if isinstance(content, bytes):
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise IngestionError("UNSUPPORTED_FORMAT", 415, "Annotation text must be UTF-8 encoded.") from exc
    else:
        text = content.lstrip("\ufeff")
    events: list[AnnotationEvent] = []
    for line_number, line in enumerate(io.StringIO(text), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        fields = _split_line(line)
        # Project annotation exports have: Time, Sample #, Type, Sub, Chan, Num, Aux.
        # Header rows are naturally ignored because Sample # is not an integer.
        if len(fields) < 3:
            continue
        try:
            sample_index = int(fields[1].strip())
        except (ValueError, IndexError):
            continue
        symbol = fields[2].strip()
        if sample_index < 0 or not symbol:
            raise IngestionError(
                "ANNOTATION_MISMATCH", 422,
                f"Invalid annotation at line {line_number}.",
                {"line": line_number, "sample_index": sample_index},
            )
        # WFDB annotation symbols are single characters. Preserve unknown tokens for warning.
        events.append(AnnotationEvent(sample_index=sample_index, symbol=symbol))
    if not events:
        raise IngestionError("MISSING_ANNOTATIONS", 422, "No annotation rows were found in the annotation text file.")
    return events
