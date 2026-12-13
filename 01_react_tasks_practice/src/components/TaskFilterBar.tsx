import type { CompletionFilter, TaskPriority } from "../types/task";

interface TaskFilterBarProps {
  search: string;
  priority: "all" | TaskPriority;
  completion: CompletionFilter;
  totalCount: number;
  visibleCount: number;
  onSearchChange: (value: string) => void;
  onPriorityChange: (value: "all" | TaskPriority) => void;
  onCompletionChange: (value: CompletionFilter) => void;
  onReset: () => void;
}

const COMPLETION_TABS: { value: CompletionFilter; label: string }[] = [
  { value: "all", label: "All" },
  { value: "pending", label: "Pending" },
  { value: "completed", label: "Completed" },
];

export function TaskFilterBar({
  search,
  priority,
  completion,
  totalCount,
  visibleCount,
  onSearchChange,
  onPriorityChange,
  onCompletionChange,
  onReset,
}: TaskFilterBarProps) {
  return (
    <div className="filter-bar" role="region" aria-label="Task filters">
      <div className="filter-controls">
        <div className="field">
          <label htmlFor="tasks-search">Search Tasks</label>
          <input
            id="tasks-search"
            type="search"
            value={search}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Filter by title or category..."
          />
        </div>

        <div className="field">
          <label htmlFor="tasks-priority-filter">Priority Filter</label>
          <select
            id="tasks-priority-filter"
            value={priority}
            onChange={(e) =>
              onPriorityChange(e.target.value as "all" | TaskPriority)
            }
          >
            <option value="all">All Priorities</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
        </div>

        <div className="field">
          <span className="field-label-text" id="completion-group-label">
            Completion Status
          </span>
          <div
            className="segmented-group"
            role="group"
            aria-labelledby="completion-group-label"
          >
            {COMPLETION_TABS.map((tab) => (
              <button
                key={tab.value}
                type="button"
                className={
                  completion === tab.value
                    ? "segment-btn active"
                    : "segment-btn"
                }
                aria-pressed={completion === tab.value}
                onClick={() => onCompletionChange(tab.value)}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="filter-summary">
        <span>
          Showing <strong>{visibleCount}</strong> of <strong>{totalCount}</strong> tasks
        </span>
        {(search || priority !== "all" || completion !== "all") && (
          <button type="button" className="btn btn-ghost" onClick={onReset}>
            Clear Filters
          </button>
        )}
      </div>
    </div>
  );
}
