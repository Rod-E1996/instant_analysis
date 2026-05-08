import type { AnalysisSuggestion } from '../../types/api';

interface AnalysisCardProps {
  suggestion: AnalysisSuggestion;
  isAdded: boolean;
  onAdd: (suggestion: AnalysisSuggestion) => void;
}

function ChartBadgeIcon({ chartType }: { chartType: AnalysisSuggestion['chart_type'] }) {
  if (chartType === 'bar') {
    return (
      <svg className="chart-badge-icon" viewBox="0 0 24 24" aria-hidden="true">
        <rect x="3" y="10" width="4" height="10" rx="1" />
        <rect x="10" y="6" width="4" height="14" rx="1" />
        <rect x="17" y="13" width="4" height="7" rx="1" />
      </svg>
    );
  }

  if (chartType === 'line') {
    return (
      <svg className="chart-badge-icon" viewBox="0 0 24 24" aria-hidden="true">
        <polyline points="3,16 8,11 12,13 21,4" fill="none" stroke="currentColor" strokeWidth="2" />
        <circle cx="8" cy="11" r="1.5" />
        <circle cx="12" cy="13" r="1.5" />
        <circle cx="21" cy="4" r="1.5" />
      </svg>
    );
  }

  if (chartType === 'pie') {
    return (
      <svg className="chart-badge-icon" viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" strokeWidth="2" />
        <path d="M12 12 L12 4 A8 8 0 0 1 20 12 Z" />
      </svg>
    );
  }

  return (
    <svg className="chart-badge-icon" viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="7" cy="16" r="2" />
      <circle cx="12" cy="10" r="2" />
      <circle cx="18" cy="6" r="2" />
      <circle cx="16" cy="15" r="2" />
    </svg>
  );
}

export function AnalysisCard({ suggestion, isAdded, onAdd }: AnalysisCardProps) {
  return (
    <article className="analysis-card">
      <div className="analysis-card-header">
        <span className="chart-badge">
          <ChartBadgeIcon chartType={suggestion.chart_type} />
        </span>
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