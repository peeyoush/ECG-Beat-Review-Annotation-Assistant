import json
from pathlib import Path
from fastapi import APIRouter
from app.schemas.common import ClassCatalog

router = APIRouter()


def load_class_catalog() -> ClassCatalog:
    # Resolve from the repository root rather than depending on the process CWD.
    path = Path(__file__).resolve().parents[4] / "contracts" / "class_catalog.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    catalog = ClassCatalog.model_validate(payload)
    if catalog.class_order != ["N", "S", "V", "F", "Q"]:
        raise RuntimeError("class_catalog.json class_order does not match the frozen model order")
    if [item.code for item in catalog.classes] != catalog.class_order:
        raise RuntimeError("class_catalog.json classes do not follow class_order")
    return catalog


@router.get("/classes", response_model=ClassCatalog, summary="Get Classes")
async def get_classes() -> ClassCatalog:
    return load_class_catalog()
