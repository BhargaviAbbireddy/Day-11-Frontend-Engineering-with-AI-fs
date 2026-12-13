import { useCallback, useEffect, useState } from "react";
import { createTicket } from "../api/tickets";
import { AlertBanner } from "../components/common/AlertBanner";
import { DashboardHeader } from "../components/common/DashboardHeader";
import { LoadingSkeleton } from "../components/common/LoadingSkeleton";
import { PaginationControls } from "../components/common/PaginationControls";
import { CreateTicketForm } from "../components/tickets/CreateTicketForm";
import { TicketDetailPanel } from "../components/tickets/TicketDetailPanel";
import { TicketFilters } from "../components/tickets/TicketFilters";
import { TicketList } from "../components/tickets/TicketList";
import { useTicketDetail } from "../hooks/useTicketDetail";
import { useTickets } from "../hooks/useTickets";
import { useUsers } from "../hooks/useUsers";
import type { TicketCreatePayload, TicketFilterState } from "../types/ticket";

const DEFAULT_FILTERS: TicketFilterState = {
  status: "",
  priority: "",
  category: "",
  search: "",
  page: 1,
  pageSize: 6,
};

export function TicketsDashboardPage() {
  const [activeView, setActiveView] = useState<"queue" | "create">("queue");
  const [filters, setFilters] = useState<TicketFilterState>(DEFAULT_FILTERS);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [simulateApiDown, setSimulateApiDown] = useState(false);
  const [flashMessage, setFlashMessage] = useState<string | null>(null);

  const { users } = useUsers(simulateApiDown);
  const { data, loadState, errorMessage, reload } = useTickets(filters, simulateApiDown);

  useEffect(() => {
    if (loadState === "ready" && data.items.length > 0) {
      const stillVisible = data.items.some((t) => t.id === selectedId);
      if (!stillVisible) {
        setSelectedId(data.items[0].id);
      }
    } else if (loadState === "ready" && data.items.length === 0) {
      setSelectedId(null);
    }
  }, [loadState, data.items, selectedId]);

  const detailHook = useTicketDetail(selectedId, simulateApiDown, reload);

  const handleResetFilters = useCallback(() => {
    setFilters(DEFAULT_FILTERS);
  }, []);

  const handleCreateTicket = useCallback(
    async (payload: TicketCreatePayload) => {
      const created = await createTicket(payload);
      setFlashMessage(`Created ticket #${created.id}: "${created.title}"`);
      setFilters(DEFAULT_FILTERS);
      setSelectedId(created.id);
      setActiveView("queue");
      reload();
    },
    [reload]
  );

  return (
    <div className="app-shell">
      <DashboardHeader
        activeView={activeView}
        totalTickets={data.total}
        simulateApiDown={simulateApiDown}
        onViewChange={setActiveView}
        onToggleSimulateApiDown={() => setSimulateApiDown((v) => !v)}
      />

      <main className="main-container">
        {flashMessage && (
          <AlertBanner
            variant="success"
            message={flashMessage}
            actionLabel="Dismiss"
            onAction={() => setFlashMessage(null)}
          />
        )}

        {activeView === "create" ? (
          <CreateTicketForm
            users={users}
            disabled={simulateApiDown}
            onCreate={handleCreateTicket}
            onCancel={() => setActiveView("queue")}
          />
        ) : (
          <div className="workspace-grid">
            <div className="queue-column">
              <TicketFilters filters={filters} onChange={setFilters} onReset={handleResetFilters} />

              {loadState === "loading" && (
                <LoadingSkeleton label="Fetching paginated tickets..." rows={4} />
              )}

              {loadState === "error" && errorMessage && (
                <AlertBanner
                  variant="error"
                  title="API Connection Error"
                  message={errorMessage}
                  actionLabel={simulateApiDown ? "Restore API" : "Retry"}
                  onAction={() => (simulateApiDown ? setSimulateApiDown(false) : reload())}
                />
              )}

              {loadState === "ready" && (
                <>
                  <TicketList
                    tickets={data.items}
                    selectedTicketId={selectedId}
                    onSelectTicket={setSelectedId}
                    onResetFilters={handleResetFilters}
                  />
                  <PaginationControls
                    page={data.page}
                    totalPages={data.total_pages}
                    total={data.total}
                    hasPrev={data.has_prev}
                    hasNext={data.has_next}
                    onPageChange={(nextPage) => setFilters((prev) => ({ ...prev, page: nextPage }))}
                  />
                </>
              )}
            </div>

            <TicketDetailPanel
              detail={detailHook.detail}
              loading={detailHook.loading}
              errorMessage={detailHook.errorMessage}
              mutationError={detailHook.mutationError}
              users={users}
              onRetry={detailHook.reload}
              onUpdateTicket={detailHook.updateTicket}
              onPostComment={detailHook.postComment}
            />
          </div>
        )}
      </main>
    </div>
  );
}
