import { useMemo, useState } from 'react';

import { AnalysisCardsGrid } from '../components/analysis/AnalysisCardsGrid';
import { DashboardGrid } from '../components/dashboard/DashboardGrid';
import { FileDropzone } from '../components/upload/FileDropzone';
import { EmptyState } from '../components/ui/EmptyState';
import { ErrorState } from '../components/ui/ErrorState';
import { LoadingState } from '../components/ui/LoadingState';
import { useAnalyzeFile } from '../hooks/useAnalyzeFile';
import { useChartData } from '../hooks/useChartData';
import { buildDashboardItemId } from '../lib/utils';
import type { AnalysisSuggestion, DashboardItem } from '../types/api';

export function HomePage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [dashboardItems, setDashboardItems] = useState<DashboardItem[]>([]);

  const { analysis, error, isLoading, analyze, clearError } = useAnalyzeFile();
  const { fetchChartData } = useChartData();

  const dashboardIds = useMemo(
    () => new Set(dashboardItems.map((item) => item.id)),
    [dashboardItems],
  );

  const handleSelectFile = (file: File | null) => {
    setSelectedFile(file);
    clearError();
  };

  const handleAnalyze = async () => {
    if (!selectedFile) {
      return;
    }

    const nextAnalysis = await analyze(selectedFile);
    if (nextAnalysis) {
      setDashboardItems([]);
    }
  };

  const handleAddToDashboard = async (suggestion: AnalysisSuggestion) => {
    if (!analysis) {
      return;
    }

    const itemId = buildDashboardItemId(suggestion);
    if (dashboardIds.has(itemId)) {
      return;
    }

    setDashboardItems((current) => [
      ...current,
      {
        id: itemId,
        suggestion,
        status: 'loading',
      },
    ]);

    try {
      const chartData = await fetchChartData({
        analysis_id: analysis.analysis_id,
        title: suggestion.title,
        chart_type: suggestion.chart_type,
        parameters: suggestion.parameters,
      });

      setDashboardItems((current) =>
        current.map((item) =>
          item.id === itemId
            ? {
                ...item,
                chartData,
                status: 'ready',
              }
            : item,
        ),
      );
    } catch (requestError) {
      const message =
        requestError instanceof Error
          ? requestError.message
          : 'No se pudo construir el grafico.';

      setDashboardItems((current) =>
        current.map((item) =>
          item.id === itemId
            ? {
                ...item,
                status: 'error',
                error: message,
              }
            : item,
        ),
      );
    }
  };

  const handleRemoveItem = (itemId: string) => {
    setDashboardItems((current) => current.filter((item) => item.id !== itemId));
  };

  const handleRetryItem = async (item: DashboardItem) => {
    setDashboardItems((current) =>
      current.map((entry) =>
        entry.id === item.id
          ? {
              ...entry,
              error: undefined,
              status: 'loading',
            }
          : entry,
      ),
    );

    try {
      const chartData = await fetchChartData({
        analysis_id: analysis?.analysis_id ?? '',
        title: item.suggestion.title,
        chart_type: item.suggestion.chart_type,
        parameters: item.suggestion.parameters,
      });

      setDashboardItems((current) =>
        current.map((entry) =>
          entry.id === item.id
            ? {
                ...entry,
                chartData,
                status: 'ready',
              }
            : entry,
        ),
      );
    } catch (requestError) {
      const message =
        requestError instanceof Error
          ? requestError.message
          : 'No se pudo reconstruir el grafico.';

      setDashboardItems((current) =>
        current.map((entry) =>
          entry.id === item.id
            ? {
                ...entry,
                status: 'error',
                error: message,
              }
            : entry,
        ),
      );
    }
  };

  return (
    <main className="page-shell">
      <section className="hero-panel">
        <div className="hero-copy">
          <span className="eyebrow">Dashboard Builder con IA</span>
          <h1>Convierte una hoja de calculo en un dashboard util en segundos.</h1>
          <p>
            Sube tu archivo, deja que el backend perfila el dataset y genera
            sugerencias con IA, y arma un dashboard sin tocar SQL ni software BI.
          </p>
        </div>

        <div className="hero-actions">
          <FileDropzone
            file={selectedFile}
            onFileSelect={handleSelectFile}
            onAnalyze={handleAnalyze}
            disabled={isLoading}
          />
        </div>
      </section>

      {isLoading ? <LoadingState /> : null}
      {error ? <ErrorState message={error} /> : null}

      {analysis ? (
        <section className="content-grid">
          <div className="panel">
            <div className="panel-header">
              <div>
                <span className="eyebrow">Analisis</span>
                <h2>Tarjetas sugeridas</h2>
              </div>
              <p>{analysis.message}</p>
            </div>

            <div className="dataset-meta">
              <span>{analysis.filename}</span>
              <span>{analysis.dataset_profile.rows} filas</span>
              <span>{analysis.dataset_profile.columns} columnas</span>
            </div>

            <AnalysisCardsGrid
              suggestions={analysis.suggestions}
              addedItemIds={dashboardIds}
              onAddToDashboard={handleAddToDashboard}
            />
          </div>

          <div className="panel panel-dashboard">
            <div className="panel-header">
              <div>
                <span className="eyebrow">Dashboard</span>
                <h2>Visualizaciones seleccionadas</h2>
              </div>
              <p>
                Cada tarjeta se alimenta desde <strong>chart-data</strong>, sin
                enviar el dataset crudo al navegador.
              </p>
            </div>

            {dashboardItems.length > 0 ? (
              <DashboardGrid
                items={dashboardItems}
                onRemove={handleRemoveItem}
                onRetry={handleRetryItem}
              />
            ) : (
              <EmptyState
                title="Aun no hay graficos en el dashboard"
                description="Selecciona una tarjeta del analisis y agregala para visualizar datos agregados en tiempo real."
              />
            )}
          </div>
        </section>
      ) : null}

      {!analysis && !isLoading && !error ? (
        <section className="panel panel-empty">
          <EmptyState
            title="Carga un CSV o XLSX para empezar"
            description="El backend ya esta listo para perfilar el dataset, generar sugerencias con LLM y servir datos listos para graficos."
          />
        </section>
      ) : null}
    </main>
  );
}