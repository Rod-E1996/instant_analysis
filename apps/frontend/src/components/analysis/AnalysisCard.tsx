import { readableChartType } from '../../lib/utils';
import type { AnalysisSuggestion } from '../../types/api';

interface AnalysisCardProps {
  suggestion: AnalysisSuggestion;
  isAdded: boolean;
  onAdd: (suggestion: AnalysisSuggestion) => void;
}

export function AnalysisCard({ suggestion, isAdded, onAdd }: AnalysisCardProps) {
  return (
    <article className="analysis-card">
      <div className="analysis-card-header">
        <span className="chart-badge">{readableChartType(suggestion.chart_type)}</span>
        <h3>{suggestion.title}</h3>
      </div>
      <p>{suggestion.insight}</p>
      <div className="analysis-card-footer">
        <code>{JSON.stringify(suggestion.parameters)}</code>
        <button
          className="secondary-button"
          type="button"
          disabled={isAdded}
          onClick={() => onAdd(suggestion)}
        >
          {isAdded ? 'Ya agregado' : 'Agregar al dashboard'}
        </button>
      </div>
    </article>
  );
}