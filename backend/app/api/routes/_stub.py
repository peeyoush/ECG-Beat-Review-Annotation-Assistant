from fastapi import HTTPException


def not_implemented(endpoint_name: str) -> None:
    raise HTTPException(status_code=501, detail=f"{endpoint_name} is scheduled for a later backend phase; B1 scaffold only.")
