from io import BytesIO
from pathlib import Path

import pandas as pd
from fastapi import HTTPException, UploadFile, status

from app.core.config import Settings


def _validate_extension(filename: str | None, settings: Settings) -> str:
    if not filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required.",
        )

    extension = Path(filename).suffix.lower()
    if extension not in settings.allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{extension}'. Allowed: {', '.join(settings.allowed_extensions)}.",
        )
    return extension


async def parse_upload_to_dataframe(file: UploadFile, settings: Settings) -> pd.DataFrame:
    extension = _validate_extension(file.filename, settings)
    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    if len(content) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds max size of {settings.max_upload_size_bytes} bytes.",
        )

    try:
        if extension == ".csv":
            df = pd.read_csv(BytesIO(content))
        else:
            df = pd.read_excel(BytesIO(content), engine="openpyxl")
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unable to parse file: {exc}",
        ) from exc

    if df.empty:
        if len(df.columns) > 0:
            detail = (
                "No data rows detected. The first row is interpreted as column headers. "
                "Add at least one row of data below the headers."
            )
        else:
            detail = "The dataset has no rows and no columns."

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )

    # Keep API contracts stable by ensuring all column names are strings.
    df.columns = [str(column).strip() for column in df.columns]

    return df