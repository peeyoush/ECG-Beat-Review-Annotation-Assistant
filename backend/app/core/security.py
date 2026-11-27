from fastapi import HTTPException, UploadFile
from app.core.config import get_settings


async def enforce_upload_size(upload: UploadFile) -> None:
    """B3 will enforce the configured request/file limit while streaming bytes.

    Do not trust Content-Length alone. This starter helper is intentionally not
    used until the streaming ingestion implementation is added.
    """
    if upload.filename is None:
        raise HTTPException(status_code=400, detail="An uploaded file must have a filename.")
    _ = get_settings().upload_max_bytes
