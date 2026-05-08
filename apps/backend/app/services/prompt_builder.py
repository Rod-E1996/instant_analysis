import json


def build_analysis_prompt(dataset_profile: dict, max_suggestions: int = 5) -> str:
    compact_profile = {
        "rows": dataset_profile.get("rows"),
        "columns": dataset_profile.get("columns"),
        "column_profiles": dataset_profile.get("column_profiles", []),
        "sample_records": dataset_profile.get("sample_records", []),
    }

    profile_json = json.dumps(compact_profile, ensure_ascii=True)

    return (
        "You are a senior data analyst. Analyze the dataset profile and suggest visualizations.\n"
        f"Return ONLY a JSON array with 3 to {max_suggestions} objects.\n"
        "Each object must include: title, chart_type, parameters, insight, metadata.\n"
        "Allowed chart_type values: bar, line, pie, scatter.\n"
        "parameters keys can include: x_axis, y_axis, group_by, limit.\n"
        "Use concise, practical insights in Spanish.\n"
        "Do not include markdown, code fences, or extra commentary.\n"
        f"Dataset profile JSON: {profile_json}"
    )