import type { DashboardItem } from '../../types/api';
import { ChartRenderer } from './ChartRenderer';

interface DashboardGridProps {
  items: DashboardItem[];
  onRemove: (itemId: string) => void;
  onRetry: (item: DashboardItem) => void;
}

export function DashboardGrid({ items, onRemove, onRetry }: DashboardGridProps) {
  return (
    <div className="dashboard-grid">
      {items.map((item) => (
        <article key={item.id} className="dashboard-card">
          <div className="dashboard-card-header">
            <div>
              <h3>{item.suggestion.title}</h3>
              <p>{item.suggestion.insight}</p>
            </div>
            <button className="ghost-button" type="button" onClick={() => onRemove(item.id)}>
              Quitar
            </button>
          </div>

          {item.status === 'loading' ? (
            <div className="chart-status">Consultando datos agregados...</div>
          ) : null}

          {item.status === 'error' ? (
            <div className="chart-status chart-status-error">
              <span>{item.error}</span>
              <button className="secondary-button" type="button" onClick={() => onRetry(item)}>
                Reintentar
              </button>
            </div>
          ) : null}

          {item.status === 'ready' && item.chartData ? (
            <ChartRenderer chartType={item.chartData.chart_type} data={item.chartData.data} />
          ) : null}
        </article>
      ))}
    </div>
  );
}