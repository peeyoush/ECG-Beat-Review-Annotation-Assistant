from __future__ import annotations

from typing import Any
from app.schemas.common import ContractModel


class ModelCardResponse(ContractModel):
    """Model card is loaded from model_artifacts/model_card.json at B7.

    Before that artifact is supplied, evaluation must remain null. The schema
    permits the final evaluation document to evolve without hard-coding metrics.
    """

    evaluation: dict[str, Any] | None = None
