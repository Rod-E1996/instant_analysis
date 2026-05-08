import math

import pandas as pd


def profile_dataframe(df: pd.DataFrame, sample_rows: int = 5) -> dict:
    columns_profile: list[dict] = []
    null_counts = df.isnull().sum()

    for column in df.columns:
        series = df[column]
        dtype = str(series.dtype)
        unique_count = int(series.nunique(dropna=True))
        null_count = int(null_counts[column])

        column_info = {
            "name": column,
            "dtype": dtype,
            "unique_count": unique_count,
            "null_count": null_count,
        }

        if pd.api.types.is_numeric_dtype(series):
            desc = series.describe().to_dict()
            column_info["stats"] = {
                "min": _safe_number(desc.get("min")),
                "max": _safe_number(desc.get("max")),
                "mean": _safe_number(desc.get("mean")),
                "std": _safe_number(desc.get("std")),
            }

        columns_profile.append(column_info)

    sample_records = df.head(sample_rows).to_dict(orient="records")

    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "column_profiles": columns_profile,
        "sample_records": sample_records,
    }


def _safe_number(value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
            return None
        return float(value)
    return None