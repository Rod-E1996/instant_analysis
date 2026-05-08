from datetime import datetime

import pandas as pd
from fastapi import HTTPException, status

from app.schemas.chart import ChartDataRequest


def build_chart_data(df: pd.DataFrame, payload: ChartDataRequest) -> list[dict]:
    chart_type = payload.chart_type.lower()

    if chart_type in {"bar", "pie"}:
        return _build_categorical_aggregation(df, payload)
    if chart_type == "line":
        return _build_line_data(df, payload)
    if chart_type == "scatter":
        return _build_scatter_data(df, payload)

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Unsupported chart_type '{payload.chart_type}'.",
    )


def _build_categorical_aggregation(df: pd.DataFrame, payload: ChartDataRequest) -> list[dict]:
    params = payload.parameters
    requested_group_col = params.group_by or params.x_axis
    if not requested_group_col:
        raise HTTPException(status_code=400, detail="x_axis or group_by is required for bar/pie charts.")

    group_col = _resolve_column_name(requested_group_col, df.columns)
    if not group_col:
        raise HTTPException(status_code=400, detail=f"Column '{requested_group_col}' not found.")

    limit = params.limit or 10
    y_axis = (params.y_axis or "count").lower()

    if y_axis == "count":
        agg = df[group_col].value_counts(dropna=False).head(limit)
        return [{"label": _to_json_value(index), "value": int(value)} for index, value in agg.items()]

    resolved_y_axis = _resolve_column_name(y_axis, df.columns)
    if not resolved_y_axis:
        raise HTTPException(status_code=400, detail=f"Column '{params.y_axis}' not found.")
    if not pd.api.types.is_numeric_dtype(df[resolved_y_axis]):
        raise HTTPException(status_code=400, detail=f"Column '{params.y_axis}' must be numeric.")

    agg = df.groupby(group_col, dropna=False)[resolved_y_axis].sum().sort_values(ascending=False).head(limit)
    return [{"label": _to_json_value(index), "value": _to_json_value(value)} for index, value in agg.items()]


def _build_line_data(df: pd.DataFrame, payload: ChartDataRequest) -> list[dict]:
    params = payload.parameters
    x_axis = params.x_axis
    y_axis = params.y_axis

    if not x_axis or not y_axis:
        raise HTTPException(status_code=400, detail="x_axis and y_axis are required for line charts.")

    resolved_y_axis = _resolve_column_name(y_axis, df.columns)
    if not resolved_y_axis:
        raise HTTPException(status_code=400, detail=f"Column '{y_axis}' not found.")
    if not pd.api.types.is_numeric_dtype(df[resolved_y_axis]):
        raise HTTPException(status_code=400, detail=f"Column '{y_axis}' must be numeric.")

    x_axis_is_index = x_axis.strip().lower() in {"index", "row_index", "indice", "id"}
    resolved_x_axis = None if x_axis_is_index else _resolve_column_name(x_axis, df.columns)
    if not x_axis_is_index and not resolved_x_axis:
        raise HTTPException(status_code=400, detail=f"Column '{x_axis}' not found.")

    limit = params.limit or 200
    if x_axis_is_index:
        frame = pd.DataFrame(
            {
                "__row_index__": range(len(df)),
                "__y__": df[resolved_y_axis],
            }
        ).dropna()
        grouped = frame.groupby("__row_index__", dropna=False)["__y__"].sum().sort_index().head(limit)
        return [{"x": _to_json_value(index), "y": _to_json_value(value)} for index, value in grouped.items()]

    frame = df[[resolved_x_axis, resolved_y_axis]].dropna().copy()

    x_as_datetime = pd.to_datetime(frame[resolved_x_axis], errors="coerce")
    datetime_ratio = x_as_datetime.notna().mean() if len(x_as_datetime) else 0.0

    if datetime_ratio >= 0.8:
        frame[resolved_x_axis] = x_as_datetime
        grouped = (
            frame.groupby(pd.Grouper(key=resolved_x_axis, freq="D"))[resolved_y_axis]
            .sum()
            .dropna()
            .sort_index()
            .head(limit)
        )
        return [{"x": _to_json_value(index), "y": _to_json_value(value)} for index, value in grouped.items()]

    grouped = frame.groupby(resolved_x_axis, dropna=False)[resolved_y_axis].sum().sort_index().head(limit)
    return [{"x": _to_json_value(index), "y": _to_json_value(value)} for index, value in grouped.items()]


def _build_scatter_data(df: pd.DataFrame, payload: ChartDataRequest) -> list[dict]:
    params = payload.parameters
    x_axis = params.x_axis
    y_axis = params.y_axis

    if not x_axis or not y_axis:
        raise HTTPException(status_code=400, detail="x_axis and y_axis are required for scatter charts.")

    resolved_x_axis = _resolve_column_name(x_axis, df.columns)
    resolved_y_axis = _resolve_column_name(y_axis, df.columns)
    if not resolved_x_axis or not resolved_y_axis:
        raise HTTPException(status_code=400, detail="x_axis or y_axis column not found.")

    if not pd.api.types.is_numeric_dtype(df[resolved_x_axis]) or not pd.api.types.is_numeric_dtype(df[resolved_y_axis]):
        raise HTTPException(
            status_code=400,
            detail=f"Columns '{x_axis}' and '{y_axis}' must be numeric for scatter charts.",
        )

    limit = params.limit or 1000
    frame = df[[resolved_x_axis, resolved_y_axis]].dropna().head(limit)
    return [
        {"x": _to_json_value(row[resolved_x_axis]), "y": _to_json_value(row[resolved_y_axis])}
        for _, row in frame.iterrows()
    ]


def _resolve_column_name(column_name: str, columns: pd.Index) -> str | None:
    if column_name in columns:
        return column_name

    normalized_target = _normalize_column_key(column_name)
    if not normalized_target:
        return None

    for candidate in columns:
        if _normalize_column_key(str(candidate)) == normalized_target:
            return str(candidate)

    return None


def _normalize_column_key(value: str) -> str:
    return ''.join(ch.lower() for ch in value.strip() if ch.isalnum())


def _to_json_value(value: object) -> object:
    if value is None or pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if isinstance(value, datetime):
        return value.isoformat()
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            return str(value)
    return value