import json
import logging

import httpx

from app.core.config import Settings
from app.schemas.analysis import AnalysisSuggestion, ChartParameters
from app.services.prompt_builder import build_analysis_prompt

logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    pass


def generate_llm_suggestions(
    dataset_profile: dict,
    settings: Settings,
) -> list[AnalysisSuggestion]:
    if not settings.llm_api_key:
        raise LLMServiceError("LLM API key is not configured.")

    prompt = build_analysis_prompt(dataset_profile, max_suggestions=settings.llm_max_suggestions)
    content = _call_chat_completion(prompt, settings)
    raw_items = _extract_json_array(content)
    suggestions = _normalize_and_validate(raw_items)

    if not suggestions:
        raise LLMServiceError("LLM response did not contain valid suggestions.")

    return suggestions[: settings.llm_max_suggestions]


def _call_chat_completion(prompt: str, settings: Settings) -> str:
    url = f"{settings.llm_base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": settings.llm_model,
        "temperature": 0.2,
        "messages": [
            {
                "role": "system",
                "content": "You output strict JSON only.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
    }
    headers = {
        "Authorization": f"Bearer {settings.llm_api_key}",
        "Content-Type": "application/json",
    }

    try:
        with httpx.Client(timeout=settings.llm_timeout_seconds) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPStatusError as exc:
        error_detail = exc.response.text if hasattr(exc.response, 'text') else str(exc)
        logger.error(f"LLM API error (status {exc.response.status_code}): {error_detail}")
        raise LLMServiceError(f"LLM API error: {error_detail}") from exc
    except Exception as exc:
        logger.error(f"LLM request failed: {exc}")
        raise LLMServiceError(f"LLM request failed: {exc}") from exc

    try:
        return data["choices"][0]["message"]["content"]
    except Exception as exc:
        logger.error(f"LLM response format invalid: {data}")
        raise LLMServiceError("LLM response format is invalid.") from exc


def _extract_json_array(content: str) -> list[dict]:
    text = content.strip()

    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:].strip()

    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return parsed
    except json.JSONDecodeError:
        pass

    start = text.find("[")
    end = text.rfind("]")
    if start == -1 or end == -1 or end <= start:
        raise LLMServiceError("No JSON array found in LLM response.")

    try:
        parsed = json.loads(text[start : end + 1])
    except json.JSONDecodeError as exc:
        raise LLMServiceError("Could not parse LLM JSON array.") from exc

    if not isinstance(parsed, list):
        raise LLMServiceError("LLM response is not a JSON array.")

    return parsed


def _normalize_and_validate(items: list[dict]) -> list[AnalysisSuggestion]:
    allowed = {"bar", "line", "pie", "scatter"}
    suggestions: list[AnalysisSuggestion] = []

    for item in items:
        if not isinstance(item, dict):
            continue

        chart_type = str(item.get("chart_type", "")).lower().strip()
        if chart_type not in allowed:
            continue

        params = item.get("parameters", {})
        if not isinstance(params, dict):
            params = {}

        normalized_parameters = ChartParameters(
            x_axis=_as_optional_str(params.get("x_axis")),
            y_axis=_as_optional_str(params.get("y_axis")),
            group_by=_as_optional_str(params.get("group_by")),
            limit=_as_optional_int(params.get("limit")),
        )

        title = str(item.get("title", "")).strip()
        insight = str(item.get("insight", "")).strip()
        metadata = item.get("metadata", {}) if isinstance(item.get("metadata"), dict) else {}

        if not title or not insight:
            continue

        try:
            suggestion = AnalysisSuggestion(
                title=title,
                chart_type=chart_type,
                parameters=normalized_parameters,
                insight=insight,
                metadata=metadata,
            )
        except Exception:
            continue

        suggestions.append(suggestion)

    return suggestions


def _as_optional_str(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _as_optional_int(value: object) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except Exception:
        return None