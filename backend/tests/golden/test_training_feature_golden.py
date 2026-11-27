from pathlib import Path

import numpy as np
import pytest

from app.ml.reference_features import reference_features
from app.ml.rr_features import compute_rr_features, interval_flags

FIXTURE = Path(__file__).with_name("m2_golden_fixture.npz")


@pytest.mark.skipif(not FIXTURE.is_file(), reason="Training-side M2 golden fixture has not been supplied yet.")
def test_backend_features_match_training_side_m2_fixture():
    with np.load(FIXTURE, allow_pickle=False) as data:
        windows = data["mlii_windows"]
        beat_samples = data["beat_samples"]
        marker_samples = data["marker_samples"]
        marker_symbols = data["marker_symbols"]
        expected_reference = data["expected_reference_features"]
        expected_rr = data["expected_rr_features"]

    actual_reference = reference_features(windows)
    flagged = interval_flags(beat_samples, marker_samples, marker_symbols)
    actual_rr = compute_rr_features(beat_samples, flagged=flagged)
    np.testing.assert_allclose(actual_reference, expected_reference, rtol=1e-6, atol=1e-7, equal_nan=True)
    np.testing.assert_allclose(actual_rr, expected_rr, rtol=1e-6, atol=1e-7, equal_nan=True)
