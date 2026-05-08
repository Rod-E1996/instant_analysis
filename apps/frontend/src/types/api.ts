export type ChartType = 'bar' | 'line' | 'pie' | 'scatter';

export interface ChartParameters {
  x_axis?: string | null;
  y_axis?: string | null;
  group_by?: string | null;
  limit?: number | null;
}

export interface AnalysisSuggestion {
  title: string;
  chart_type: ChartType;
  parameters: ChartParameters;
  insight: string;
  metadata: Record<string, unknown>;
}

export interface DatasetColumnProfile {
  name: string;
  dtype: string;
  unique_count: number;
  null_count: number;
  stats?: {
    min?: number | null;
    max?: number | null;
    mean?: number | null;
    std?: number | null;
  };
}

export interface DatasetProfile {
  rows: number;
  columns: number;
  column_profiles: DatasetColumnProfile[];
  sample_records: Array<Record<string, unknown>>;
}

export interface AnalysisResponse {
  analysis_id: string;
  filename: string;
  message: string;
  dataset_profile: DatasetProfile;
  suggestions: AnalysisSuggestion[];
}

export interface ChartDataPoint {
  [key: string]: string | number | null;
}

export interface ChartDataRequest {
  analysis_id: string;
  title: string;
  chart_type: ChartType;
  parameters: ChartParameters;
}

export interface ChartDataResponse {
  analysis_id: string;
  title: string;
  chart_type: ChartType;
  data: ChartDataPoint[];
  message: string;
}

export interface DashboardItem {
  id: string;
  suggestion: AnalysisSuggestion;
  status: 'loading' | 'ready' | 'error';
  chartData?: ChartDataResponse;
  error?: string;
}