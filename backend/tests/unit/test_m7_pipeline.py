from __future__ import annotations

import numpy as np

from app.api.deps import get_model_pipeline
from app.ml.constants import CLASS_ORDER, FEATURE_NAMES


def test_frozen_m7_bundle_loads_and_preserves_rf_labels():
    pipeline = get_model_pipeline()
    assert pipeline.is_stub is False
    assert pipeline.calibrated is True
    assert pipeline.version == "m7-final-1.0.0"
    assert pipeline.feature_names == FEATURE_NAMES
    assert pipeline.sklearn_version == "1.6.1"
    assert set(pipeline.confidence_thresholds_by_class) == set(CLASS_ORDER)

    features = np.zeros((8, 17), dtype=np.float32)
    batch = pipeline.predict_with_details(features)
    assert len(batch.labels) == len(features)
    assert batch.probabilities.shape == (len(features), 5)
    assert np.allclose(batch.probabilities.sum(axis=1), 1.0)

    raw_model_probabilities = pipeline._estimator.predict_proba(features)
    positions = {str(label): index for index, label in enumerate(pipeline._estimator.classes_)}
    raw_in_contract_order = raw_model_probabilities[:, [positions[label] for label in CLASS_ORDER]]
    raw_labels = tuple(CLASS_ORDER[index] for index in np.argmax(raw_in_contract_order, axis=1))
    assert batch.labels == raw_labels

    chosen_indices = np.argmax(raw_in_contract_order, axis=1)
    expected_confidence = batch.probabilities[np.arange(len(features)), chosen_indices]
    np.testing.assert_allclose(batch.confidence, expected_confidence, rtol=1e-6, atol=1e-7)

    for label, low in zip(batch.labels, batch.low_confidence, strict=True):
        if label == "F":
            assert low is True
