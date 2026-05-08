import type { AnalysisResponse, ChartDataRequest, ChartDataResponse } from '../types/api';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, '') ?? 'http://127.0.0.1:8000';

async function parseApiResponse<T>(response: Response): Promise<T> {
  if (response.ok) {
    return (await response.json()) as T;
  }

  let message = `Request failed with status ${response.status}.`;
  try {
    const errorPayload = (await response.json()) as { detail?: string };
    if (errorPayload.detail) {
      message = errorPayload.detail;
    }
  } catch {
    // Ignore JSON parsing failures and use default message.
  }

  throw new Error(message);
}

export async function analyzeFile(file: File): Promise<AnalysisResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/api/analysis/analyze-file`, {
    method: 'POST',
    body: formData,
  });

  return parseApiResponse<AnalysisResponse>(response);
}

export async function getChartData(
  payload: ChartDataRequest,
): Promise<ChartDataResponse> {
  const response = await fetch(`${API_BASE_URL}/api/charts/chart-data`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });

  return parseApiResponse<ChartDataResponse>(response);
}