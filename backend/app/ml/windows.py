"""201-sample MLII beat windows, preserving unscored edge beats."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from app.ml.constants import WINDOW_HALF, WINDOW_SAMPLES


def window_is_complete(s: int, n_samples: int) -> bool:
    """Return whether inclusive [s-100, s+100] lies inside the signal."""
    sample = int(s)
    length = int(n_samples)
    return sample - WINDOW_HALF >= 0 and sample + WINDOW_HALF <= length - 1


@dataclass(frozen=True)
class WindowBatch:
    """Windows for scoreable beats plus the full beat-index alignment metadata.

    ``windows`` contains only complete windows, in the same order as the selected
    beats. ``complete_mask`` and ``beat_samples`` retain every annotated beat,
    including edge beats that remain available for RR timing but are not scored.
    ``scored_indices`` are zero-based positions into ``beat_samples``.
    """

    beat_samples: np.ndarray
    complete_mask: np.ndarray
    scored_indices: np.ndarray
    windows: np.ndarray

    @property
    def scored_samples(self) -> np.ndarray:
        return self.beat_samples[self.complete_mask]


def extract_beat_windows(signal: np.ndarray, beat_samples: np.ndarray | list[int]) -> WindowBatch:
    """Extract inclusive 201-sample windows for complete beats only.

    Beat positions must be strictly increasing. Edge beats remain in the returned
    alignment arrays but do not appear in ``windows``.
    """
    values = np.asarray(signal, dtype=np.float32)
    samples = np.asarray(beat_samples, dtype=np.int64)
    if values.ndim != 1:
        raise ValueError(f"signal must be one-dimensional; got shape {values.shape}.")
    if not np.isfinite(values).all():
        raise ValueError("signal contains non-finite values.")
    if samples.ndim != 1:
        raise ValueError(f"beat_samples must be one-dimensional; got shape {samples.shape}.")
    if samples.size and np.any(np.diff(samples) <= 0):
        raise ValueError("beat positions must be strictly increasing.")
    if samples.size and (samples[0] < 0 or samples[-1] >= values.size):
        raise ValueError("one or more beat positions lie outside the signal.")

    complete = np.asarray([window_is_complete(int(s), values.size) for s in samples], dtype=bool)
    scored_indices = np.flatnonzero(complete).astype(np.int64, copy=False)
    windows = np.empty((int(complete.sum()), WINDOW_SAMPLES), dtype=np.float32)
    for row, beat_index in enumerate(scored_indices):
        center = int(samples[beat_index])
        windows[row] = values[center - WINDOW_HALF:center + WINDOW_HALF + 1]

    return WindowBatch(
        beat_samples=samples.copy(),
        complete_mask=complete,
        scored_indices=scored_indices,
        windows=windows,
    )
