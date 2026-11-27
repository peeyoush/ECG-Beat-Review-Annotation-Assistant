"""Exact 12-column M2 reference morphology feature implementation."""
from __future__ import annotations

import numpy as np

from app.ml.constants import REFERENCE_FEATURE_NAMES, WINDOW_SAMPLES


def reference_features(mlii_windows: np.ndarray) -> np.ndarray:
    """Convert raw ``(n, 201)`` MLII windows to the exact 12 M2 features.

    Per-beat normalization and feature calculations intentionally mirror the
    approved training Appendix A. Output is float32, shape ``(n, 12)``.
    """
    wave = np.asarray(mlii_windows, dtype=np.float32)
    if wave.ndim != 2 or wave.shape[1] != WINDOW_SAMPLES:
        raise ValueError(f"Expected mlii_windows shape (n, {WINDOW_SAMPLES}); got {wave.shape}.")
    if not np.isfinite(wave).all():
        raise ValueError("MLII windows must contain only finite signal samples.")

    means = wave.mean(axis=1, keepdims=True)
    stds = wave.std(axis=1, keepdims=True)
    stds[stds == 0] = 1.0
    normalized = (wave - means) / stds
    d1 = np.diff(normalized, axis=1)
    d2 = np.diff(normalized, n=2, axis=1)
    q25, q50, q75 = np.percentile(normalized, [25, 50, 75], axis=1)
    return np.column_stack([
        d1.mean(axis=1), d1.std(axis=1), d1.max(axis=1), d1.min(axis=1),
        np.abs(d1).mean(axis=1), np.square(d1).mean(axis=1),
        d2.std(axis=1), np.abs(d2).mean(axis=1),
        q50, q75 - q25, q25, q75,
    ]).astype(np.float32)
