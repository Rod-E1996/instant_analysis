from typing import Any

from pydantic import BaseModel, Field

from app.schemas.analysis import ChartParameters


class ChartDataRequest(BaseModel):
    analysis_id: str
    title: str
    chart_type: str
    parameters: ChartParameters


class ChartDataResponse(BaseModel):
    analysis_id: str
    title: str
    chart_type: str
    data: list[dict[str, Any]] = Field(default_factory=list)
    message: str