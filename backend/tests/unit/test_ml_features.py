from __future__ import annotations

import numpy as np
import pytest

from app.io.annotation_parser import AnnotationEvent
from app.ml.constants import CLASS_ORDER, FEATURE_NAMES, REFERENCE_FEATURE_NAMES, RR_FEATURE_NAMES
from app.ml.pipeline import (
    build_feature_matrix, reorder_probability_columns, validate_feature_matrix,
    validate_probability_matrix,
)
from app.ml.reference_features import reference_features
from app.ml.rr_features import (
    align_rr_features, compute_rr_features, compute_rr_features_for_annotations,
    interval_flags,
)
from app.ml.stub_pipeline import RealArtifactPresentError, StubPipeline, create_stub_pipeline
from app.ml.windows import extract_beat_windows, window_is_complete


def test_window_completeness_uses_inclusive_201_sample_bounds():
    assert window_is_complete(100, 201) is True
    assert window_is_complete(99, 201) is False
    assert window_is_complete(101, 201) is False
    assert window_is_complete(100, 200) is False


def test_window_batch_keeps_edge_beats_but_extracts_only_complete_windows():
    signal = np.arange(401, dtype=np.float32)
    batch = extract_beat_windows(signal, [0, 100, 200, 400])
    np.testing.assert_array_equal(batch.complete_mask, [False, True, True, False])
    np.testing.assert_array_equal(batch.scored_indices, [1, 2])
    np.testing.assert_array_equal(batch.scored_samples, [100, 200])
    assert batch.windows.shape == (2, 201)
    np.testing.assert_array_equal(batch.windows[0], signal[0:201])
    np.testing.assert_array_equal(batch.windows[1], signal[100:301])


def test_window_extraction_rejects_unsorted_or_out_of_range_beats():
    signal = np.zeros(400, dtype=np.float32)
    with pytest.raises(ValueError, match="strictly increasing"):
        extract_beat_windows(signal, [200, 100])
    with pytest.raises(ValueError, match="outside"):
        extract_beat_windows(signal, [401])


def test_reference_features_exact_fixed_golden_values_and_float32():
    i = np.arange(201, dtype=np.float32)
    windows = np.stack([
        np.sin(i * 0.13).astype(np.float32) + 0.002 * i,
        np.cos(i * 0.07).astype(np.float32) + np.where(i == 100, 2.0, 0.0),
        np.full(201, 5.0, dtype=np.float32),
    ])
    expected = np.asarray([
        [0.00839630, 0.13382928, 0.19049284, -0.18475787, 0.12109982, 0.01798078,
         0.01708876, 0.01536208, 0.02307461, 1.91286900, -0.95517700, 0.95769200],
        [-0.00591309, 0.28235534, 2.67945600, -2.80535800, 0.08749067, 0.07975951,
         0.47577596, 0.05928290, 0.11892758, 1.93028120, -0.98172040, 0.94856070],
        [0.0] * 12,
    ], dtype=np.float32)
    actual = reference_features(windows)
    assert actual.shape == (3, 12)
    assert actual.dtype == np.float32
    np.testing.assert_allclose(actual, expected, rtol=2e-5, atol=2e-6)
    assert len(REFERENCE_FEATURE_NAMES) == 12


def test_reference_features_rejects_wrong_shape_and_nonfinite_values():
    with pytest.raises(ValueError, match="shape"):
        reference_features(np.zeros((2, 200), dtype=np.float32))
    broken = np.zeros((1, 201), dtype=np.float32)
    broken[0, 0] = np.inf
    with pytest.raises(ValueError, match="finite"):
        reference_features(broken)


def test_interval_flags_only_mark_strictly_interior_mask_symbols():
    beats = [100, 460, 820, 1180]
    markers = [100, 600, 820, 900, 1100]
    symbols = ["!", "!", "[", "x", '"']
    flags = interval_flags(beats, markers, symbols)
    np.testing.assert_array_equal(flags, [False, False, True, False])


def test_keep_markers_do_not_mask_rr_intervals():
    beats = [100, 460, 820]
    assert interval_flags(beats, [200, 500], ["x", "+"]).tolist() == [False, False, False]
    assert interval_flags(beats, [200, 500], ['"', '"']).tolist() == [False, False, False]


def test_rr_features_version_a_preserves_nan_and_rolling_minimum_of_five():
    beats = np.asarray([0, 360, 720, 1080, 1440, 1800, 2160, 2520, 2880, 3240, 3600, 3960])
    features = compute_rr_features(beats)
    assert features.shape == (12, 5)
    assert np.isnan(features[0, 0])  # First beat has no pre_RR.
    assert np.isnan(features[-1, 1])  # Last beat has no post_RR.
    assert np.isnan(features[5, 2])  # Only four valid preceding pre_RR intervals.
    assert features[6, 2] == pytest.approx(1.0)  # Five valid preceding intervals are sufficient.
    assert np.isnan(features[0, 3])
    assert np.isnan(features[-1, 4])
    assert np.isfinite(features[6, 0])


def test_rr_mask_applies_to_full_interval_and_affects_pre_and_post():
    beats = [100, 460, 820, 1180]
    flags = interval_flags(beats, [600], ["!"])
    assert flags.tolist() == [False, False, True, False]
    features = compute_rr_features(beats, flagged=flags)
    assert np.isnan(features[2, 0])  # Masked incoming interval.
    assert np.isnan(features[1, 1])  # Same interval as outgoing RR for previous beat.
    assert np.isfinite(features[3, 0])


def test_rr_feature_rejects_invalid_beat_positions_and_flag_shape():
    with pytest.raises(ValueError, match="strictly increasing"):
        compute_rr_features([100, 100])
    with pytest.raises(ValueError, match="one boolean"):
        compute_rr_features([100, 460], flagged=[False])


def test_rr_features_use_full_known_beat_sequence_and_exclude_unknown_symbols():
    events = [
        AnnotationEvent(100, "N"), AnnotationEvent(200, "?"),
        AnnotationEvent(250, "!"), AnnotationEvent(460, "V"),
        AnnotationEvent(820, "N"), AnnotationEvent(900, "x"),
    ]
    batch = compute_rr_features_for_annotations(events)
    np.testing.assert_array_equal(batch.beat_samples, [100, 460, 820])
    assert batch.beat_symbols == ("N", "V", "N")
    assert np.isnan(batch.features[1, 0])  # The marker strictly between 100 and 460 masks this interval.


def test_rr_alignment_uses_sample_positions_not_requested_row_order():
    events = [AnnotationEvent(100, "N"), AnnotationEvent(460, "V"), AnnotationEvent(820, "N")]
    batch = compute_rr_features_for_annotations(events)
    aligned = align_rr_features(batch, [820, 100, 460])
    np.testing.assert_allclose(aligned, batch.features[[2, 0, 1]], equal_nan=True)


def test_rr_alignment_rejects_unmatched_sample_positions():
    batch = compute_rr_features_for_annotations([
        AnnotationEvent(100, "N"), AnnotationEvent(460, "V"),
    ])
    with pytest.raises(ValueError, match="No RR feature row"):
        align_rr_features(batch, [999])


def test_final_feature_matrix_is_12_plus_5_float32_and_keeps_nan():
    reference = np.ones((2, 12), dtype=np.float32)
    rr = np.ones((2, 5), dtype=np.float32)
    rr[0, 0] = np.nan
    matrix = build_feature_matrix(reference, rr)
    assert matrix.shape == (2, 17)
    assert matrix.dtype == np.float32
    assert np.isnan(matrix[0, 12])
    assert FEATURE_NAMES == REFERENCE_FEATURE_NAMES + RR_FEATURE_NAMES


def test_final_feature_matrix_rejects_infinity_and_bad_shapes():
    reference = np.ones((1, 12), dtype=np.float32)
    rr = np.ones((1, 5), dtype=np.float32)
    rr[0, 0] = np.inf
    with pytest.raises(ValueError, match="infinity"):
        build_feature_matrix(reference, rr)
    with pytest.raises(ValueError, match="shape"):
        build_feature_matrix(np.ones((1, 11)), rr)


def test_feature_matrix_validator_allows_nan_but_rejects_inf_and_wrong_width():
    matrix = np.zeros((2, 17), dtype=np.float32)
    matrix[0, 0] = np.nan
    assert validate_feature_matrix(matrix).shape == (2, 17)
    matrix[1, 1] = np.inf
    with pytest.raises(ValueError, match="infinite"):
        validate_feature_matrix(matrix)
    with pytest.raises(ValueError, match="shape"):
        validate_feature_matrix(np.zeros((2, 16)))


def test_probability_columns_are_reordered_to_frozen_class_order():
    sklearn_classes = ["F", "N", "Q", "S", "V"]
    sklearn_probabilities = np.asarray([[0.10, 0.20, 0.30, 0.15, 0.25]], dtype=np.float32)
    ordered = reorder_probability_columns(sklearn_probabilities, sklearn_classes)
    assert CLASS_ORDER == ("N", "S", "V", "F", "Q")
    np.testing.assert_allclose(ordered, [[0.20, 0.15, 0.25, 0.10, 0.30]])


def test_probability_validator_rejects_bad_rows():
    with pytest.raises(ValueError, match="sum to 1"):
        validate_probability_matrix(np.asarray([[0.2, 0.2, 0.2, 0.2, 0.1]]))
    with pytest.raises(ValueError, match="between 0 and 1"):
        validate_probability_matrix(np.asarray([[1.1, 0, 0, 0, -0.1]]))


def test_stub_pipeline_is_deterministic_and_explicitly_unvalidated():
    pipeline = StubPipeline()
    features = np.zeros((3, 17), dtype=np.float32)
    first = pipeline.predict_proba(features)
    second = pipeline.predict_proba(features)
    np.testing.assert_array_equal(first, second)
    assert first.shape == (3, 5)
    np.testing.assert_allclose(first.sum(axis=1), 1.0)
    assert pipeline.is_stub is True
    assert pipeline.calibrated is False
    assert pipeline.version == "stub-v1"
    assert pipeline.confidence_threshold is None
    assert pipeline.sklearn_version is None


def test_stub_pipeline_refuses_to_run_when_real_artifact_path_exists(tmp_path):
    artifact = tmp_path / "m7_final_ecg_pipeline.joblib"
    artifact.write_bytes(b"not loaded in B4")
    with pytest.raises(RealArtifactPresentError, match="Refusing to silently fall back"):
        create_stub_pipeline(artifact)
