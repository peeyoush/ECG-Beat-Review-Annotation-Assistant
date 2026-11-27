from __future__ import annotations

import numpy as np
import pytest

from app.io.annotation_parser import parse_annotation_text
from app.io.csv_reader import read_signal_csv
from app.io.resample import resample_signal, scale_annotation_positions
from app.io.validators import IngestionError, validate_upload_size
from app.services.ingest_service import parse_upload_pair

def test_read_header_csv_selects_mlii_and_ignores_time_column():
    raw = b"Time,MLII,V5\n0.000,0.1,0.2\n0.003,0.2,0.3\n"
    result = read_signal_csv(raw)
    assert result.lead_used == "MLII"
    assert result.lead_validated is True
    np.testing.assert_allclose(result.values, [0.1, 0.2])

def test_read_headerless_single_column_csv():
    result = read_signal_csv(b"0.1\n0.2\n0.3\n")
    assert result.lead_used == "signal_0"
    assert result.lead_validated is False
    np.testing.assert_allclose(result.values, [0.1, 0.2, 0.3])

def test_multiple_unlabelled_channels_require_selection():
    with pytest.raises(IngestionError) as exc:
        read_signal_csv(b"A,B\n0.1,0.2\n0.3,0.4\n")
    assert exc.value.code == "UNSUPPORTED_LEAD"

def test_parse_annotation_tsv_with_header_and_markers():
    raw = "Time\tSample #\tType\tSub\tChan\tNum\tAux\n0.0\t100\tN\t0\t0\t0\t\n0.1\t136\t!\t0\t0\t0\t\n"
    events = parse_annotation_text(raw)
    assert [(e.sample_index, e.symbol) for e in events] == [(100, "N"), (136, "!")]

def test_parse_annotation_whitespace_rows():
    events = parse_annotation_text("0.1 36 V 0 0 0\n")
    assert events[0].sample_index == 36
    assert events[0].symbol == "V"

def test_resample_and_scale_positions_to_360hz():
    source = np.sin(np.linspace(0, 10, 360))
    converted, changed = resample_signal(source, 180.0)
    assert changed is True
    assert len(converted) == 720
    assert scale_annotation_positions([0, 180, 359], 180.0) == [0, 360, 718]

def test_noop_resampling_at_360hz():
    source = np.asarray([0.0, 1.0, 0.0])
    converted, changed = resample_signal(source, 360.0)
    assert changed is False
    np.testing.assert_array_equal(converted, source)

def test_upload_size_limit_is_combined():
    with pytest.raises(IngestionError) as exc:
        validate_upload_size(b"1234", b"5678", max_bytes=7)
    assert exc.value.code == "FILE_TOO_LARGE"

def test_ingestion_service_produces_scaled_annotated_input():
    signal = "MLII\n" + "\n".join(str(float(np.sin(i / 12))) for i in range(360)) + "\n"
    annotations = "Time\tSample #\tType\tSub\tChan\tNum\tAux\n0.1\t100\tN\t0\t0\t0\t\n0.2\t200\tV\t0\t0\t0\t\n"
    result = parse_upload_pair(signal.encode(), annotations.encode())
    assert result.signal.shape == (360,)
    assert result.model_sampling_rate_hz == 360.0
    assert result.lead_validated is True
    assert [e.symbol for e in result.beat_annotations] == ["N", "V"]
    assert result.warnings == ()

def test_unvalidated_lead_requires_explicit_override():
    signal = ("V5\n" + "\n".join("0.1" for _ in range(250)) + "\n").encode()
    annotations = b"0.1 100 N 0 0 0\n"
    with pytest.raises(IngestionError) as exc:
        parse_upload_pair(signal, annotations)
    assert exc.value.code == "UNSUPPORTED_LEAD"
    accepted = parse_upload_pair(signal, annotations, allow_unvalidated_lead=True)
    assert accepted.lead_validated is False
    assert accepted.warnings[0]["code"] == "LEAD_NOT_VALIDATED"

def test_annotation_outside_signal_is_rejected():
    signal = ("MLII\n" + "\n".join("0.1" for _ in range(250)) + "\n").encode()
    with pytest.raises(IngestionError) as exc:
        parse_upload_pair(signal, b"0.1 300 N 0 0 0\n")
    assert exc.value.code == "ANNOTATION_MISMATCH"

def test_signal_shorter_than_window_is_rejected():
    signal = b"MLII\n0.1\n0.2\n"
    with pytest.raises(IngestionError) as exc:
        parse_upload_pair(signal, b"0.1 1 N 0 0 0\n")
    assert exc.value.code == "SIGNAL_TOO_SHORT"
