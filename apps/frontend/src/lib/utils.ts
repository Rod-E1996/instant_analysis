import type { AnalysisSuggestion } from '../types/api';

export function buildDashboardItemId(suggestion: AnalysisSuggestion): string {
  return `${suggestion.chart_type}:${suggestion.title}:${JSON.stringify(suggestion.parameters)}`;
}

export function readableChartType(value: string): string {
  const normalized = value.toLowerCase();

  if (normalized === 'bar') return 'BAR';
  if (normalized === 'line') return 'LINE';
  if (normalized === 'pie') return 'PIE';
  if (normalized === 'scatter') return 'SCAT';

  return value.toUpperCase().slice(0, 4);
}