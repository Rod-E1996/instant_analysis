from typing import Any

from pydantic import BaseModel, Field


class ChartParameters(BaseModel):
    x_axis: str | None = None
    y_axis: str | None = None
    group_by: str | None = None
    limit: int | None = None


class AnalysisSuggestion(BaseModel):
    title: str
    chart_type: str
    parameters: ChartParameters
    insight: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class AnalysisResponse(BaseModel):
    analysis_id: str
    filename: str
    message: str
    dataset_profile: dict[str, Any]
    suggestions: list[AnalysisSuggestion]