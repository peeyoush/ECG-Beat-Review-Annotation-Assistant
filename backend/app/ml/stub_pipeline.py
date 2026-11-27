"""Explicit deterministic placeholder model; its outputs are never clinical predictions."""
from __future__ import annotations

from pathlib import Path

import numpy as np

from app.ml.constants import FEATURE_NAMES
from app.ml.pipeline import Pipeline, validate_feature_matrix, validate_probability_matrix


class RealArtifactPresentError(RuntimeError):
    """Raised instead of silently selecting the stub when a real model file exists."""


class StubPipeline(Pipeline):
    """Deterministic non-clinical placeholder used until the frozen M7 artifact arrives.

    The same fixed distribution is emitted for each row. It exists only to exercise
    application wiring; it carries no learned information and must be visibly flagged.
    """

    _placeholder = np.asarray([0.70, 0.10, 0.10, 0.02, 0.08], dtype=np.float32)

    @property
    def version(self) -> str:
        return "stub-v1"

    @property
    def is_stub(self) -> bool:
        return True

    @property
    def calibrated(self) -> bool:
        return False

    @property
    def confidence_threshold(self) -> float | None:
        # No threshold is validated for fake probabilities; M7 will provide it.
        return None

    @property
    def feature_names(self) -> tuple[str, ...]:
        return FEATURE_NAMES

    @property
    def sklearn_version(self) -> str | None:
        return None

    def predict_proba(self, features: np.ndarray) -> np.ndarray:
        matrix = validate_feature_matrix(features)
        output = np.tile(self._placeholder, (matrix.shape[0], 1))
        return validate_probability_matrix(output)


def create_stub_pipeline(artifact_path: str | Path) -> StubPipeline:
    """Create the stub only when the configured real-model path does not exist."""
    path = Path(artifact_path)
    if not path.is_absolute():
        path = Path.cwd() / path
    if path.exists():
        raise RealArtifactPresentError(
            f"A model artifact already exists at '{path}', but the B7 loader is not active. "
            "Refusing to silently fall back to StubPipeline."
        )
    return StubPipeline()
