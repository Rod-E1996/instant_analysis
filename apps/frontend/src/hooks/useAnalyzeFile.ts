import { useState } from 'react';

import { analyzeFile } from '../lib/api';
import type { AnalysisResponse } from '../types/api';

export function useAnalyzeFile() {
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runAnalysis = async (file: File) => {
    setIsLoading(true);
    setError(null);

    try {
      const result = await analyzeFile(file);
      setAnalysis(result);
      return result;
    } catch (requestError) {
      const message =
        requestError instanceof Error
          ? requestError.message
          : 'No se pudo analizar el archivo.';
      setError(message);
      return null;
    } finally {
      setIsLoading(false);
    }
  };

  return {
    analysis,
    error,
    isLoading,
    analyze: runAnalysis,
    clearError: () => setError(null),
  };
}