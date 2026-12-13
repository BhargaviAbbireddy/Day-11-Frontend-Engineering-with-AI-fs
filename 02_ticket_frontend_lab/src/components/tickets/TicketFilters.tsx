import {
  TICKET_CATEGORIES,
  TICKET_PRIORITIES,
  TICKET_STATUSES,
  type TicketFilterState,
  type TicketPriority,
  type TicketStatus,
} from "../../types/ticket";

interface TicketFiltersProps {
  filters: TicketFilterState;
  onChange: (next: TicketFilterState) => void;
  onReset: () => void;
}

export function TicketFilters({
  filters,
  onChange,
  onReset,
}: TicketFiltersProps) {
  const hasFilters = Boolean(
    filters.status || filters.priority || filters.category || filters.search
  );

  return (
    <section className="filter-panel" aria-labelledby="filters-heading">
      <div className="filter-header">
        <h2 id="filters-heading">Filter Tickets</h2>
        {hasFilters && (
          <button type="button" className="btn btn-ghost" onClick={onReset}>
            Reset Filters
          </button>
        )}
      </div>

      <div className="filter-grid">
        <div className="field">
          <label htmlFor="filter-search">Search Title or Description</label>
          <input
            id="filter-search"
            type="search"
            value={filters.search}
            onChange={(e) =>
              onChange({ ...filters, search: e.target.value, page: 1 })
            }
            placeholder="Search e.g. VPN, printer..."
          />
        </div>

        <div className="field">
          <label htmlFor="filter-status">Status</label>
          <select
            id="filter-status"
            value={filters.status}
            onChange={(e) =>
              onChange({
                ...filters,
                status: e.target.value as "" | TicketStatus,
                page: 1,
              })
            }
          >
            <option value="">All Statuses</option>
            {TICKET_STATUSES.map((st) => (
              <option key={st} value={st}>
                {st.replace("_", " ")}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="filter-priority">Priority</label>
          <select
            id="filter-priority"
            value={filters.priority}
            onChange={(e) =>
              onChange({
                ...filters,
                priority: e.target.value as "" | TicketPriority,
                page: 1,
              })
            }
          >
            <option value="">All Priorities</option>
            {TICKET_PRIORITIES.map((pr) => (
              <option key={pr} value={pr}>
                {pr}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="filter-category">Category</label>
          <select
            id="filter-category"
            value={filters.category}
            onChange={(e) =>
              onChange({ ...filters, category: e.target.value, page: 1 })
            }
          >
            <option value="">All Categories</option>
            {TICKET_CATEGORIES.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
        </div>
      </div>
    </section>
  );
}
