"""Model-serving interface and strict 17-feature / 5-class shape checks."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from app.ml.constants import CLASS_ORDER, FEATURE_COUNT, FEATURE_NAMES


@dataclass(frozen=True)
class PredictionBatch:
    """Prediction output with labels kept separate from probability argmax."""

    labels: tuple[str, ...]
    probabilities: np.ndarray
    confidence: np.ndarray
    low_confidence: tuple[bool | None, ...]
    review_reasons: tuple[str, ...]


class Pipeline(ABC):
    """Stable inference interface implemented by the stub and frozen M7 model."""

    @property
    @abstractmethod
    def version(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def is_stub(self) -> bool:
        raise NotImplementedError

    @property
    @abstractmethod
    def calibrated(self) -> bool:
        raise NotImplementedError

    @property
    @abstractmethod
    def confidence_threshold(self) -> float | None:
        raise NotImplementedError

    @property
    @abstractmethod
    def feature_names(self) -> tuple[str, ...]:
        raise NotImplementedError

    @property
    @abstractmethod
    def sklearn_version(self) -> str | None:
        raise NotImplementedError

    @abstractmethod
    def predict_proba(self, features: np.ndarray) -> np.ndarray:
        """Return ``(n, 5)`` probabilities in CLASS_ORDER = N, S, V, F, Q."""
        raise NotImplementedError

    def predict_with_details(self, features: np.ndarray) -> PredictionBatch:
        """Default behavior for the explicit stub and simple compatible pipelines.

        The frozen M7 adapter overrides this method because its predicted label is
        the uncalibrated Random Forest argmax, not the calibrated-probability argmax.
        """
        matrix = validate_feature_matrix(features)
        probabilities = validate_probability_matrix(self.predict_proba(matrix))
        indices = np.argmax(probabilities, axis=1)
        labels = tuple(CLASS_ORDER[int(index)] for index in indices)
        confidence = probabilities[np.arange(len(indices)), indices]
        threshold = self.confidence_threshold
        if threshold is None:
            low_confidence: tuple[bool | None, ...] = tuple(None for _ in indices)
            reasons = tuple("NONE" for _ in indices)
        else:
            low_values = confidence < float(threshold)
            low_confidence = tuple(bool(value) for value in low_values)
            reasons = tuple(
                "BELOW_CONFIDENCE_THRESHOLD" if value else "NONE"
                for value in low_values
            )
        return PredictionBatch(
            labels=labels,
            probabilities=probabilities,
            confidence=np.asarray(confidence, dtype=np.float32),
            low_confidence=low_confidence,
            review_reasons=reasons,
        )


def validate_feature_matrix(features: np.ndarray) -> np.ndarray:
    """Validate model input; NaN is permitted, infinity and wrong width are not."""
    try:
        matrix = np.asarray(features, dtype=np.float32)
    except (TypeError, ValueError) as exc:
        raise ValueError("features must be a numeric matrix of shape (n, 17).") from exc
    if matrix.ndim != 2 or matrix.shape[1] != FEATURE_COUNT:
        raise ValueError(f"Expected feature matrix shape (n, {FEATURE_COUNT}); got {matrix.shape}.")
    if np.isinf(matrix).any():
        raise ValueError("Feature matrix contains infinite values; NaN is allowed by the M2 model.")
    return matrix


def validate_probability_matrix(probabilities: np.ndarray) -> np.ndarray:
    """Validate a probability matrix in the frozen N/S/V/F/Q column order."""
    matrix = np.asarray(probabilities, dtype=np.float32)
    if matrix.ndim != 2 or matrix.shape[1] != len(CLASS_ORDER):
        raise ValueError(f"Expected probability matrix shape (n, {len(CLASS_ORDER)}); got {matrix.shape}.")
    if not np.isfinite(matrix).all():
        raise ValueError("Probability matrix contains non-finite values.")
    if np.any(matrix < -1e-7) or np.any(matrix > 1.0 + 1e-7):
        raise ValueError("Probability values must lie between 0 and 1.")
    if matrix.shape[0] and not np.allclose(matrix.sum(axis=1), 1.0, atol=1e-5, rtol=1e-5):
        raise ValueError("Each probability row must sum to 1.")
    return matrix


def reorder_probability_columns(
    estimator_probabilities: np.ndarray,
    estimator_classes: Sequence[str],
) -> np.ndarray:
    """Map sklearn's alphabetical ``classes_`` columns to frozen CLASS_ORDER."""
    matrix = np.asarray(estimator_probabilities, dtype=np.float32)
    classes = tuple(str(label) for label in estimator_classes)
    if matrix.ndim != 2 or matrix.shape[1] != len(classes):
        raise ValueError("estimator probabilities and estimator_classes have incompatible shapes.")
    if len(classes) != len(set(classes)) or set(classes) != set(CLASS_ORDER):
        raise ValueError(
            f"Estimator classes must contain exactly {list(CLASS_ORDER)}; got {list(classes)}."
        )
    positions = {label: index for index, label in enumerate(classes)}
    ordered = matrix[:, [positions[label] for label in CLASS_ORDER]]
    return validate_probability_matrix(ordered)


def build_feature_matrix(reference_matrix: np.ndarray, rr_matrix: np.ndarray) -> np.ndarray:
    """Concatenate reference features then Version A RR features in frozen order."""
    reference = np.asarray(reference_matrix, dtype=np.float32)
    rr = np.asarray(rr_matrix, dtype=np.float32)
    if reference.ndim != 2 or reference.shape[1] != 12:
        raise ValueError(f"Expected reference feature matrix shape (n, 12); got {reference.shape}.")
    if rr.ndim != 2 or rr.shape != (reference.shape[0], 5):
        raise ValueError(f"Expected RR feature matrix shape ({reference.shape[0]}, 5); got {rr.shape}.")
    combined = np.column_stack([reference, rr]).astype(np.float32)
    if np.isinf(combined).any():
        raise ValueError("Combined feature matrix contains infinity; NaN values are permitted.")
    return combined


__all__ = [
    "Pipeline", "PredictionBatch", "validate_feature_matrix", "validate_probability_matrix",
    "reorder_probability_columns", "build_feature_matrix", "FEATURE_NAMES",
]
