"""Strict loader and inference adapter for the frozen M7 ECG model."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn

from app.ml.constants import CLASS_ORDER, FEATURE_NAMES
from app.ml.pipeline import (
    Pipeline,
    PredictionBatch,
    reorder_probability_columns,
    validate_feature_matrix,
    validate_probability_matrix,
)

EXPECTED_ARTIFACT_NAME = "ECG_Beat_Review_Assistant_M7_Final_Pipeline"
EXPECTED_ARTIFACT_VERSION = "1.0.0"
EXPECTED_ARTIFACT_SHA256 = "947e38f757225ce5a63e32557900eb58391e10a936397d1cfa5f0db7354b24bf"
EXPECTED_VERSIONS = {
    "numpy": "2.1.3",
    "pandas": "2.3.3",
    "scikit-learn": "1.6.1",
    "joblib": "1.6.0",
}


class ModelArtifactError(RuntimeError):
    """The frozen M7 file is missing, corrupt, incompatible, or invalid."""


def _resolve_artifact_path(path: str | Path) -> Path:
    candidate = Path(path).expanduser()
    if candidate.is_absolute():
        return candidate
    candidates = [
        Path.cwd() / candidate,
        Path(__file__).resolve().parents[2] / candidate,
        Path(__file__).resolve().parents[2] / "app" / "model_artifacts" / candidate.name,
    ]
    for item in candidates:
        if item.is_file():
            return item.resolve()
    return candidates[0].resolve()


def _verify_runtime_versions() -> None:
    actual = {
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scikit-learn": sklearn.__version__,
        "joblib": joblib.__version__,
    }
    mismatches = {
        name: {"expected": expected, "actual": actual[name]}
        for name, expected in EXPECTED_VERSIONS.items()
        if actual[name] != expected
    }
    if mismatches:
        raise ModelArtifactError(
            "M7 requires the exact frozen runtime versions. Install backend/requirements.txt; "
            f"version mismatches: {mismatches}"
        )
    if sys.version_info[:2] != (3, 13):
        raise ModelArtifactError(
            f"M7 was frozen with Python 3.13; current runtime is {sys.version_info.major}.{sys.version_info.minor}."
        )


def _apply_isotonic_calibration(raw_probabilities: np.ndarray, calibrators: list[Any]) -> np.ndarray:
    raw = np.asarray(raw_probabilities, dtype=np.float64)
    if raw.ndim != 2 or raw.shape[1] != len(CLASS_ORDER) or len(calibrators) != len(CLASS_ORDER):
        raise ModelArtifactError("M7 calibration maps do not match the five-class probability matrix.")
    output = np.zeros_like(raw, dtype=np.float64)
    for column, calibrator in enumerate(calibrators):
        output[:, column] = calibrator.predict(np.clip(raw[:, column], 1e-7, 1.0 - 1e-7))
    output = np.clip(output, 0.0, 1.0)
    totals = output.sum(axis=1, keepdims=True)
    zero_rows = totals[:, 0] <= 1e-15
    if zero_rows.any():
        output[zero_rows] = 1.0 / len(CLASS_ORDER)
        totals = output.sum(axis=1, keepdims=True)
    return validate_probability_matrix((output / totals).astype(np.float32))


class M7Pipeline(Pipeline):
    """Frozen M2 Random Forest with isotonic confidence-only calibration."""

    def __init__(self, bundle: dict[str, Any], artifact_path: Path):
        self._bundle = bundle
        self._artifact_path = artifact_path
        self._estimator = bundle["estimator"]
        self._calibrators = bundle["calibrators_one_vs_rest"]
        self._thresholds = {str(k): float(v) for k, v in bundle["confidence_thresholds"].items()}

    @property
    def version(self) -> str:
        return f"m7-final-{self._bundle['artifact_version']}"

    @property
    def is_stub(self) -> bool:
        return False

    @property
    def calibrated(self) -> bool:
        return True

    @property
    def confidence_threshold(self) -> float | None:
        # V1 health schema has one scalar, while M7 uses class-specific thresholds.
        # Null is intentional: per-class thresholds are applied to every beat.
        return None

    @property
    def confidence_thresholds_by_class(self) -> dict[str, float]:
        return dict(self._thresholds)

    @property
    def feature_names(self) -> tuple[str, ...]:
        return tuple(self._bundle["feature_names"])

    @property
    def sklearn_version(self) -> str | None:
        return str(sklearn.__version__)

    def predict_proba(self, features: np.ndarray) -> np.ndarray:
        """Return normalized isotonic probabilities in N/S/V/F/Q order."""
        return self.predict_with_details(features).probabilities

    def predict_with_details(self, features: np.ndarray) -> PredictionBatch:
        matrix = validate_feature_matrix(features)
        if matrix.shape[0] == 0:
            empty = np.empty((0, len(CLASS_ORDER)), dtype=np.float32)
            return PredictionBatch((), empty, np.empty((0,), dtype=np.float32), (), ())

        estimator_probabilities = self._estimator.predict_proba(matrix)
        raw_probabilities = reorder_probability_columns(
            estimator_probabilities, self._estimator.classes_,
        )
        calibrated = _apply_isotonic_calibration(raw_probabilities, self._calibrators)

        # Deliberately preserve RF argmax as the displayed model label.
        rf_indices = np.argmax(raw_probabilities, axis=1)
        calibrated_indices = np.argmax(calibrated, axis=1)
        labels = tuple(CLASS_ORDER[int(index)] for index in rf_indices)
        confidence = calibrated[np.arange(len(rf_indices)), rf_indices]
        disagreement = rf_indices != calibrated_indices
        thresholds = np.asarray([self._thresholds[label] for label in labels], dtype=np.float32)
        is_f = np.asarray([label == "F" for label in labels], dtype=bool)
        below_threshold = confidence < thresholds
        low = below_threshold | disagreement | is_f

        reasons: list[str] = []
        for index in range(len(labels)):
            parts: list[str] = []
            if is_f[index]:
                parts.append("F_NOT_SUPPORTED_EXPERIMENTAL")
            if disagreement[index]:
                parts.append("CALIBRATION_TOP_CLASS_DISAGREEMENT")
            if below_threshold[index]:
                parts.append("BELOW_CLASS_CONFIDENCE_THRESHOLD")
            reasons.append(";".join(parts) if parts else "NONE")

        return PredictionBatch(
            labels=labels,
            probabilities=calibrated,
            confidence=np.asarray(confidence, dtype=np.float32),
            low_confidence=tuple(bool(value) for value in low),
            review_reasons=tuple(reasons),
        )


def create_m7_pipeline(artifact_path: str | Path) -> M7Pipeline:
    """Load only the exact frozen M7 bundle; never fall back to the stub."""
    path = _resolve_artifact_path(artifact_path)
    if not path.is_file():
        raise ModelArtifactError(f"Frozen M7 model artifact was not found at: {path}")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED_ARTIFACT_SHA256:
        raise ModelArtifactError(
            "The model artifact SHA-256 does not match the approved M7 freeze. "
            f"Expected {EXPECTED_ARTIFACT_SHA256}; received {digest}."
        )

    _verify_runtime_versions()
    try:
        bundle = joblib.load(path)
    except Exception as exc:
        raise ModelArtifactError(f"Unable to deserialize the frozen M7 model: {exc}") from exc

    if not isinstance(bundle, dict) or bundle.get("artifact_name") != EXPECTED_ARTIFACT_NAME:
        raise ModelArtifactError("The model file is not the approved M7 ECG pipeline bundle.")
    if bundle.get("artifact_version") != EXPECTED_ARTIFACT_VERSION:
        raise ModelArtifactError(f"Unsupported M7 artifact version: {bundle.get('artifact_version')!r}")
    if bundle.get("class_order") != list(CLASS_ORDER):
        raise ModelArtifactError("M7 class order does not match the API's frozen N/S/V/F/Q order.")
    if bundle.get("feature_names") != list(FEATURE_NAMES) or bundle.get("feature_count") != len(FEATURE_NAMES):
        raise ModelArtifactError("M7 feature names/order do not match the backend's frozen 17-feature contract.")
    if bundle.get("calibration_method") != "isotonic":
        raise ModelArtifactError("The approved M7 one-vs-rest isotonic calibrators are missing.")

    estimator = bundle.get("estimator")
    if estimator is None or getattr(estimator, "n_features_in_", None) != len(FEATURE_NAMES):
        raise ModelArtifactError("M7 estimator does not accept the expected 17 input features.")
    if set(str(value) for value in getattr(estimator, "classes_", ())) != set(CLASS_ORDER):
        raise ModelArtifactError("M7 estimator classes do not match N/S/V/F/Q.")
    if len(bundle.get("calibrators_one_vs_rest", [])) != len(CLASS_ORDER):
        raise ModelArtifactError("M7 must include exactly five isotonic calibration maps.")
    thresholds = bundle.get("confidence_thresholds")
    if not isinstance(thresholds, dict) or set(thresholds) != set(CLASS_ORDER):
        raise ModelArtifactError("M7 per-class confidence thresholds are missing or incomplete.")
    try:
        if not all(np.isfinite(float(thresholds[label])) for label in CLASS_ORDER):
            raise ValueError("non-finite threshold")
    except (TypeError, ValueError) as exc:
        raise ModelArtifactError("M7 per-class confidence thresholds must be finite numbers.") from exc

    return M7Pipeline(bundle, path)
