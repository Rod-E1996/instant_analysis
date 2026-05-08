from collections.abc import MutableMapping
from uuid import uuid4

import pandas as pd
from fastapi import HTTPException, status


_DATASET_STORE: MutableMapping[str, pd.DataFrame] = {}


def save_dataframe(df: pd.DataFrame) -> str:
    analysis_id = str(uuid4())
    _DATASET_STORE[analysis_id] = df.copy()
    return analysis_id


def get_dataframe(analysis_id: str) -> pd.DataFrame:
    dataframe = _DATASET_STORE.get(analysis_id)
    if dataframe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="analysis_id not found. Upload and analyze a file first.",
        )
    return dataframe