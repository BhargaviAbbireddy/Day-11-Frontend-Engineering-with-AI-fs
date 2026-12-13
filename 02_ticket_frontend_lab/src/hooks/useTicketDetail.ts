import { useCallback, useEffect, useState } from "react";
import {
  addTicketComment,
  getTicketDetail,
  patchTicket,
} from "../api/tickets";
import type {
  CommentCreatePayload,
  TicketDetailRead,
  TicketPatchPayload,
} from "../types/ticket";

export function useTicketDetail(
  ticketId: number | null,
  simulateApiDown: boolean,
  onTicketMutated: () => void
) {
  const [detail, setDetail] = useState<TicketDetailRead | null>(null);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [mutationError, setMutationError] = useState<string | null>(null);
  const [refreshTick, setRefreshTick] = useState(0);

  const reload = useCallback(() => {
    setRefreshTick((t) => t + 1);
  }, []);

  useEffect(() => {
    if (ticketId === null) {
      setDetail(null);
      setErrorMessage(null);
      setMutationError(null);
      return;
    }
    if (simulateApiDown) {
      setLoading(false);
      setErrorMessage(
        "Ticket detail unavailable while API connection is offline."
      );
      return;
    }

    const controller = new AbortController();
    setLoading(true);
    setErrorMessage(null);
    setMutationError(null);

    getTicketDetail(ticketId, controller.signal)
      .then((res) => {
        setDetail(res);
      })
      .catch((err) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setErrorMessage(
          err instanceof Error ? err.message : "Failed to load ticket detail."
        );
      })
      .finally(() => {
        setLoading(false);
      });

    return () => controller.abort();
  }, [ticketId, simulateApiDown, refreshTick]);

  const updateTicket = useCallback(
    async (payload: TicketPatchPayload) => {
      if (ticketId === null) return;
      setMutationError(null);
      try {
        await patchTicket(ticketId, payload);
        reload();
        onTicketMutated();
      } catch (err) {
        const msg =
          err instanceof Error ? err.message : "Failed to update ticket.";
        setMutationError(msg);
        throw err;
      }
    },
    [ticketId, reload, onTicketMutated]
  );

  const postComment = useCallback(
    async (payload: CommentCreatePayload) => {
      if (ticketId === null) return;
      setMutationError(null);
      try {
        await addTicketComment(ticketId, payload);
        reload();
      } catch (err) {
        const msg =
          err instanceof Error ? err.message : "Failed to submit comment.";
        setMutationError(msg);
        throw err;
      }
    },
    [ticketId, reload]
  );

  return {
    detail,
    loading,
    errorMessage,
    mutationError,
    clearMutationError: () => setMutationError(null),
    reload,
    updateTicket,
    postComment,
  };
}
