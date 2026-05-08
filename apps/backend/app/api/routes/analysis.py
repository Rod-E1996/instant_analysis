from fastapi import APIRouter, Depends, File, UploadFile, status

from app.core.config import Settings, get_settings
from app.schemas.analysis import AnalysisResponse
from app.services.dataset_store import save_dataframe
from app.services.dataframe_profiler import profile_dataframe
from app.services.file_parser import parse_upload_to_dataframe
from app.services.llm_service import LLMServiceError, generate_llm_suggestions
from app.services.suggestion_engine import generate_heuristic_suggestions


router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("/analyze-file", response_model=AnalysisResponse, status_code=status.HTTP_202_ACCEPTED)
async def analyze_file(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
) -> AnalysisResponse:
    dataframe = await parse_upload_to_dataframe(file, settings)
    analysis_id = save_dataframe(dataframe)
    dataset_profile = profile_dataframe(dataframe)
    fallback_suggestions = generate_heuristic_suggestions(dataframe)

    suggestion_source = "heuristic"
    suggestions = fallback_suggestions
    if settings.llm_api_key:
        try:
            llm_suggestions = generate_llm_suggestions(dataset_profile, settings)
            if llm_suggestions:
                suggestions = llm_suggestions
                suggestion_source = "llm"
        except LLMServiceError:
            suggestion_source = "heuristic_fallback"

    return AnalysisResponse(
        analysis_id=analysis_id,
        filename=file.filename or "unknown",
        message=(
            "File parsed successfully. Dataset profile and chart suggestions generated "
            f"using {suggestion_source}."
        ),
        dataset_profile=dataset_profile,
        suggestions=suggestions,
    )