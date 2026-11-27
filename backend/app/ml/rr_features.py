"""Exact M2 Version A RR features using the full annotated beat sequence."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd

from app.io.annotation_parser import AnnotationEvent
from app.ml.constants import (
    AAMI_MAP, BEAT_SYMBOLS, KEEP_SYMBOLS, MASK_SYMBOLS, RR_FEATURE_NAMES,
    RR_MIN_VALID, RR_WINDOW, SAMPLE_RATE_HZ,
)


def interval_flags(
    beat_samples: np.ndarray | list[int],
    marker_samples: np.ndarray | list[int],
    marker_symbols: np.ndarray | list[str],
    mask_symbols: tuple[str, ...] = MASK_SYMBOLS,
) -> np.ndarray:
    """Flag interval j if it strictly contains a masked marker; flag[0] is False."""
    samples = np.asarray(beat_samples, dtype=np.int64)
    marker_pos = np.asarray(marker_samples, dtype=np.int64)
    marker_sym = np.asarray(marker_symbols, dtype=object)
    if samples.ndim != 1 or marker_pos.ndim != 1 or marker_sym.ndim != 1:
        raise ValueError("beat and marker positions/symbols must be one-dimensional.")
    if marker_pos.size != marker_sym.size:
        raise ValueError("marker_samples and marker_symbols must have equal lengths.")
    if samples.size and np.any(np.diff(samples) <= 0):
        raise ValueError("beat positions must be strictly increasing.")

    n = len(samples)
    flags = np.zeros(n, dtype=bool)
    if n < 2 or marker_pos.size == 0:
        return flags
    order = np.argsort(marker_pos, kind="stable")
    marker_pos, marker_sym = marker_pos[order], marker_sym[order]
    cumulative = np.concatenate([
        np.asarray([0], dtype=np.int64),
        np.cumsum(np.isin(marker_sym, list(mask_symbols)).astype(np.int64)),
    ])
    left = np.searchsorted(marker_pos, samples[:-1], side="right")
    right = np.searchsorted(marker_pos, samples[1:], side="left")
    flags[1:] = (cumulative[right] - cumulative[left]) > 0
    return flags


def compute_rr_features(
    beat_samples: np.ndarray | list[int],
    flagged: np.ndarray | list[bool] | None = None,
    fs: float = SAMPLE_RATE_HZ,
    window: int = RR_WINDOW,
    min_valid: int = RR_MIN_VALID,
) -> np.ndarray:
    """Compute five RR features from one record's sorted, complete beat sequence.

    Edge beats are intentionally included. Missing intervals remain NaN; no
    clipping, zero-fill or imputation is performed.
    """
    samples = np.asarray(beat_samples, dtype=np.int64)
    if samples.ndim != 1:
        raise ValueError("beat_samples must be one-dimensional.")
    n = len(samples)
    if n < 2:
        raise ValueError("Need at least two beats.")
    if np.any(np.diff(samples) <= 0):
        raise ValueError("Beat positions must be strictly increasing.")
    if not np.isfinite(fs) or fs <= 0:
        raise ValueError("fs must be finite and greater than zero.")
    if window < 1 or min_valid < 1 or min_valid > window:
        raise ValueError("window and min_valid must define a valid rolling window.")

    gaps = np.diff(samples)
    values = np.full(n, np.nan, dtype=float)
    values[1:] = gaps / fs
    if flagged is not None:
        mask = np.asarray(flagged, dtype=bool)
        if mask.ndim != 1 or mask.shape != values.shape:
            raise ValueError("flagged must have one boolean per beat/interval.")
        values[mask] = np.nan

    pre = values.copy()
    post = np.full(n, np.nan, dtype=float)
    post[:-1] = values[1:]
    mean_previous = pd.Series(pre).shift(1).rolling(window=window, min_periods=min_valid).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio_pre = np.where(
            np.isfinite(pre) & np.isfinite(mean_previous) & (mean_previous > 0),
            pre / mean_previous, np.nan,
        )
        ratio_post = np.where(
            np.isfinite(post) & np.isfinite(pre) & (pre > 0),
            post / pre, np.nan,
        )
    return np.column_stack([pre, post, mean_previous, ratio_pre, ratio_post])


@dataclass(frozen=True)
class RRFeatureBatch:
    """RR rows aligned to every recognised beat annotation in one record."""

    beat_samples: np.ndarray
    beat_symbols: tuple[str, ...]
    features: np.ndarray


def compute_rr_features_for_annotations(
    annotations: Iterable[AnnotationEvent],
    fs: float = SAMPLE_RATE_HZ,
) -> RRFeatureBatch:
    """Build Version A RR features from all known beat annotations and mask markers.

    Unknown symbols are excluded. Marker symbols only affect masked intervals.
    Keep markers x/+ /quote are accepted but do not mask intervals.
    """
    events = list(annotations)
    beat_events = [event for event in events if event.symbol in BEAT_SYMBOLS]
    beat_events.sort(key=lambda event: event.sample_index)
    beat_samples = np.asarray([event.sample_index for event in beat_events], dtype=np.int64)
    beat_symbols = tuple(event.symbol for event in beat_events)
    if beat_samples.size < 2:
        raise ValueError("Need at least two recognised beat annotations to compute RR features.")

    marker_events = [event for event in events if event.symbol in MASK_SYMBOLS]
    marker_samples = [event.sample_index for event in marker_events]
    marker_symbols = [event.symbol for event in marker_events]
    flagged = interval_flags(beat_samples, marker_samples, marker_symbols)
    features = compute_rr_features(beat_samples, flagged=flagged, fs=fs)
    return RRFeatureBatch(beat_samples=beat_samples, beat_symbols=beat_symbols, features=features)


def align_rr_features(batch: RRFeatureBatch, target_samples: np.ndarray | list[int]) -> np.ndarray:
    """Align RR rows to requested sample positions, never by incidental row order."""
    targets = np.asarray(target_samples, dtype=np.int64)
    if targets.ndim != 1:
        raise ValueError("target_samples must be one-dimensional.")
    lookup = {int(sample): index for index, sample in enumerate(batch.beat_samples)}
    missing = [int(sample) for sample in targets if int(sample) not in lookup]
    if missing:
        raise ValueError(f"No RR feature row exists for sample position(s): {missing[:10]}")
    indices = [lookup[int(sample)] for sample in targets]
    return np.asarray(batch.features[indices], dtype=np.float32)
