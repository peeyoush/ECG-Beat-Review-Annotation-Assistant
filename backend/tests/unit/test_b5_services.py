from __future__ import annotations
import numpy as np
from app.services.signal_service import minmax_decimate
from app.services.record_service import _finite_or_none


def test_minmax_decimation_retains_extrema_in_time_order():
    signal = np.zeros(100, dtype=np.float32)
    signal[20] = 10
    signal[21] = -8
    indices, values = minmax_decimate(signal, 0, 20)
    assert len(indices) <= 20
    assert 20 in indices
    assert 21 in indices
    assert np.all(np.diff(indices) > 0)
    assert values[np.where(indices == 20)[0][0]] == 10
    assert values[np.where(indices == 21)[0][0]] == -8


def test_nonfinite_rr_is_serialized_as_null_not_nan():
    assert _finite_or_none(float("nan")) is None
    assert _finite_or_none(0.5) == 0.5
