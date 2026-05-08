import { buildDashboardItemId } from '../../lib/utils';
import type { AnalysisSuggestion } from '../../types/api';
import { AnalysisCard } from './AnalysisCard';

interface AnalysisCardsGridProps {
  suggestions: AnalysisSuggestion[];
  addedItemIds: Set<string>;
  onAddToDashboard: (suggestion: AnalysisSuggestion) => void;
}

export function AnalysisCardsGrid({
  suggestions,
  addedItemIds,
  onAddToDashboard,
}: AnalysisCardsGridProps) {
  return (
    <div className="analysis-grid">
      {suggestions.map((suggestion) => {
        const suggestionId = buildDashboardItemId(suggestion);
        return (
          <AnalysisCard
            key={suggestionId}
            suggestion={suggestion}
            isAdded={addedItemIds.has(suggestionId)}
            onAdd={onAddToDashboard}
          />
        );
      })}
    </div>
  );
}