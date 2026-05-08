import pandas as pd

from app.schemas.analysis import AnalysisSuggestion, ChartParameters


def generate_heuristic_suggestions(df: pd.DataFrame, max_suggestions: int = 5) -> list[AnalysisSuggestion]:
    suggestions: list[AnalysisSuggestion] = []
    dedupe_keys: set[tuple[str, str, str | None, str | None]] = set()

    df_working = _with_datetime_inference(df)

    numeric_cols = [col for col in df_working.columns if pd.api.types.is_numeric_dtype(df_working[col])]
    datetime_cols = [col for col in df_working.columns if pd.api.types.is_datetime64_any_dtype(df_working[col])]
    categorical_cols = [
        col
        for col in df_working.columns
        if not pd.api.types.is_numeric_dtype(df_working[col])
        and not pd.api.types.is_datetime64_any_dtype(df_working[col])
        and df_working[col].nunique(dropna=True) <= 40
    ]

    def add_suggestion(
        title: str,
        chart_type: str,
        parameters: ChartParameters,
        insight: str,
        metadata: dict | None = None,
    ) -> None:
        key = (chart_type, parameters.x_axis or "", parameters.y_axis, parameters.group_by)
        if key in dedupe_keys or len(suggestions) >= max_suggestions:
            return
        dedupe_keys.add(key)
        suggestions.append(
            AnalysisSuggestion(
                title=title,
                chart_type=chart_type,
                parameters=parameters,
                insight=insight,
                metadata=metadata or {},
            )
        )

    if categorical_cols and numeric_cols:
        cat = categorical_cols[0]
        num = numeric_cols[0]
        top = (
            df_working.groupby(cat, dropna=False)[num]
            .mean()
            .sort_values(ascending=False)
            .head(1)
        )
        top_label = str(top.index[0]) if not top.empty else "N/A"
        top_value = float(top.iloc[0]) if not top.empty else 0.0
        add_suggestion(
            title=f"Rendimiento de {num} por {cat}",
            chart_type="bar",
            parameters=ChartParameters(x_axis=cat, y_axis=num, group_by=cat, limit=10),
            insight=f"La categoria con mayor promedio de {num} es '{top_label}' ({top_value:.2f}).",
            metadata={"aggregation": "mean"},
        )

    if datetime_cols and numeric_cols:
        dt = datetime_cols[0]
        num = numeric_cols[0]
        add_suggestion(
            title=f"Tendencia temporal de {num}",
            chart_type="line",
            parameters=ChartParameters(x_axis=dt, y_axis=num, group_by=dt, limit=200),
            insight=f"Este grafico ayuda a detectar cambios de {num} a lo largo del tiempo usando {dt}.",
            metadata={"aggregation": "sum", "time_granularity": "auto"},
        )

    if categorical_cols:
        cat = categorical_cols[0]
        top_counts = df_working[cat].value_counts(dropna=False).head(1)
        top_label = str(top_counts.index[0]) if not top_counts.empty else "N/A"
        top_value = int(top_counts.iloc[0]) if not top_counts.empty else 0
        add_suggestion(
            title=f"Participacion por {cat}",
            chart_type="pie",
            parameters=ChartParameters(x_axis=cat, y_axis="count", group_by=cat, limit=8),
            insight=f"El valor mas frecuente en {cat} es '{top_label}' con {top_value} registros.",
            metadata={"aggregation": "count"},
        )

    if len(numeric_cols) >= 2:
        x_col = numeric_cols[0]
        y_col = numeric_cols[1]
        correlation = df_working[[x_col, y_col]].corr(numeric_only=True).iloc[0, 1]
        add_suggestion(
            title=f"Relacion entre {x_col} y {y_col}",
            chart_type="scatter",
            parameters=ChartParameters(x_axis=x_col, y_axis=y_col, limit=1000),
            insight=f"La correlacion estimada entre {x_col} y {y_col} es {correlation:.2f}.",
            metadata={"metric": "correlation"},
        )

    if numeric_cols:
        num = numeric_cols[0]
        stats = df_working[num].describe()
        add_suggestion(
            title=f"Resumen estadistico de {num}",
            chart_type="bar",
            parameters=ChartParameters(x_axis=num, y_axis="count", limit=20),
            insight=(
                f"{num} tiene promedio {float(stats.get('mean', 0.0)):.2f} "
                f"y desviacion estandar {float(stats.get('std', 0.0)):.2f}."
            ),
            metadata={"aggregation": "distribution"},
        )

    # Ensure a minimum of 3 cards for a consistent frontend experience.
    for column in df_working.columns:
        if len(suggestions) >= max_suggestions or len(suggestions) >= 3:
            break

        add_suggestion(
            title=f"Frecuencia de valores en {column}",
            chart_type="bar",
            parameters=ChartParameters(x_axis=column, y_axis="count", group_by=column, limit=10),
            insight=f"Este grafico permite revisar la distribucion de valores para {column}.",
            metadata={"aggregation": "count"},
        )

    return suggestions[:max_suggestions]


def _with_datetime_inference(df: pd.DataFrame) -> pd.DataFrame:
    df_copy = df.copy()
    for column in df_copy.columns:
        series = df_copy[column]
        if pd.api.types.is_datetime64_any_dtype(series) or pd.api.types.is_numeric_dtype(series):
            continue

        # Try datetime conversion only for object/string-like columns that look date-ish.
        if not (pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series)):
            continue

        non_null = series.dropna().astype(str).str.strip()
        if non_null.empty:
            continue

        sample = non_null.head(25)
        looks_date_like = sample.str.contains(r"[-/:]|\d{4}", regex=True).mean() >= 0.6
        if not looks_date_like:
            continue

        converted = pd.to_datetime(series, errors="coerce", format="mixed")
        valid_ratio = converted.notna().mean()
        if valid_ratio >= 0.8:
            df_copy[column] = converted
    return df_copy