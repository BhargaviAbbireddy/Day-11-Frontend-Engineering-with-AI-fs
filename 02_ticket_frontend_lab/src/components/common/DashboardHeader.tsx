interface DashboardHeaderProps {
  activeView: "queue" | "create";
  totalTickets: number;
  simulateApiDown: boolean;
  onViewChange: (view: "queue" | "create") => void;
  onToggleSimulateApiDown: () => void;
}

export function DashboardHeader({
  activeView,
  totalTickets,
  simulateApiDown,
  onViewChange,
  onToggleSimulateApiDown,
}: DashboardHeaderProps) {
  return (
    <header className="site-header">
      <div className="header-inner">
        <div>
          <p className="eyebrow">Day 11 (FS03) • Connected to Day 10 FastAPI</p>
          <h1>Support Ticket Desk</h1>
        </div>
        <nav className="header-nav" aria-label="Primary views">
          <button
            type="button"
            className={activeView === "queue" ? "nav-btn nav-btn-active" : "nav-btn"}
            aria-current={activeView === "queue" ? "page" : undefined}
            onClick={() => onViewChange("queue")}
          >
            Ticket Queue ({totalTickets})
          </button>
          <button
            type="button"
            className={activeView === "create" ? "nav-btn nav-btn-active" : "nav-btn"}
            aria-current={activeView === "create" ? "page" : undefined}
            onClick={() => onViewChange("create")}
          >
            + New Ticket
          </button>
          <button
            type="button"
            className={simulateApiDown ? "btn btn-danger-outline" : "btn btn-secondary"}
            aria-pressed={simulateApiDown}
            onClick={onToggleSimulateApiDown}
          >
            {simulateApiDown ? "Restore Live API" : "Simulate API Down"}
          </button>
        </nav>
      </div>
    </header>
  );
}
