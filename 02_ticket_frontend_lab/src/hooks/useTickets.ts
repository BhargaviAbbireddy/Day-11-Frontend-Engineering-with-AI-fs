import { useCallback, useEffect, useState } from "react";
import { listTickets } from "../api/tickets";
import type {
  PaginatedResponse,
  TicketFilterState,
  TicketRead,
} from "../types/ticket";

export type ListLoadState = "loading" | "ready" | "error";

const EMPTY_PAGE: PaginatedResponse<TicketRead> = {
  items: [],
  total: 0,
  page: 1,
  page_size: 6,
  total_pages: 0,
  has_next: false,
  has_prev: false,
};

export function useTickets(
  filters: TicketFilterState,
  simulateApiDown: boolean
) {
  const [data, setData] = useState<PaginatedResponse<TicketRead>>(EMPTY_PAGE);
  const [loadState, setLoadState] = useState<ListLoadState>("loading");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [refreshTick, setRefreshTick] = useState(0);

  const reload = useCallback(() => {
    setRefreshTick((t) => t + 1);
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    setLoadState("loading");
    setErrorMessage(null);

    if (simulateApiDown) {
      setData(EMPTY_PAGE);
      setLoadState("error");
      setErrorMessage(
        "Simulated API outage: Support Ticket API (port 8000) is unreachable."
      );
      return () => controller.abort();
    }

    listTickets(filters, controller.signal)
      .then((res) => {
        setData(res);
        setLoadState("ready");
      })
      .catch((err) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        const msg =
          err instanceof Error
            ? err.message
            : "Failed to load tickets from API.";
        setData(EMPTY_PAGE);
        setLoadState("error");
        setErrorMessage(
          `${msg} Verify FastAPI Ticket API on port 8000 is running with CORSMiddleware.`
        );
      });

    return () => controller.abort();
  }, [filters, simulateApiDown, refreshTick]);

  return { data, loadState, errorMessage, reload };
}
