from fastapi import APIRouter, HTTPException, status

from app.schemas.analysis import ChartParameters
from app.schemas.chart import ChartDataRequest, ChartDataResponse
from app.services.chart_data_service import build_chart_data
from app.services.dataset_store import get_dataframe


router = APIRouter(prefix="/charts", tags=["charts"])


@router.post("/chart-data", response_model=ChartDataResponse, status_code=status.HTTP_200_OK)
async def get_chart_data(payload: ChartDataRequest) -> ChartDataResponse:
    dataframe = get_dataframe(payload.analysis_id)
    response_chart_type = payload.chart_type
    response_message = "Chart data generated successfully."

    try:
        chart_data = build_chart_data(dataframe, payload)
    except HTTPException as exc:
        if exc.status_code != status.HTTP_400_BAD_REQUEST:
            raise

        fallback_payload = _build_bar_fallback_payload(payload, dataframe.columns.tolist())

        try:
            chart_data = build_chart_data(dataframe, fallback_payload)
        except HTTPException:
            raise exc

        response_chart_type = "bar"
        response_message = (
            "Chart suggestion was incompatible with the dataset and was downgraded to bar."
        )

    return ChartDataResponse(
        analysis_id=payload.analysis_id,
        chart_type=response_chart_type,
        title=payload.title,
        data=chart_data,
        message=response_message,
    )


def _build_bar_fallback_payload(payload: ChartDataRequest, columns: list[str]) -> ChartDataRequest:
    x_axis = payload.parameters.x_axis or payload.parameters.group_by
    if not x_axis and columns:
        x_axis = columns[0]

    fallback_parameters = ChartParameters(
        x_axis=x_axis,
        y_axis="count",
        group_by=x_axis,
        limit=payload.parameters.limit or 10,
    )

    return ChartDataRequest(
        analysis_id=payload.analysis_id,
        title=payload.title,
        chart_type="bar",
        parameters=fallback_parameters,
    )