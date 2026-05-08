import { getChartData } from '../lib/api';
import type { ChartDataRequest } from '../types/api';

export function useChartData() {
  const fetchChartData = async (payload: ChartDataRequest) => getChartData(payload);

  return {
    fetchChartData,
  };
}