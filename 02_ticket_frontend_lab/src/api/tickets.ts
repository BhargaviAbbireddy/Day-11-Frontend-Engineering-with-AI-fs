import { apiRequest } from "./client";
import type {
  CommentCreatePayload,
  CommentRead,
  PaginatedResponse,
  TicketCreatePayload,
  TicketDetailRead,
  TicketFilterState,
  TicketPatchPayload,
  TicketRead,
} from "../types/ticket";

export function listTickets(
  filters: TicketFilterState,
  signal?: AbortSignal
): Promise<PaginatedResponse<TicketRead>> {
  const params = new URLSearchParams();
  params.set("page", String(filters.page));
  params.set("page_size", String(filters.pageSize));
  if (filters.status) params.set("status", filters.status);
  if (filters.priority) params.set("priority", filters.priority);
  if (filters.category.trim()) params.set("category", filters.category.trim());
  if (filters.search.trim()) params.set("search", filters.search.trim());

  return apiRequest<PaginatedResponse<TicketRead>>(
    `/tickets?${params.toString()}`,
    { signal }
  );
}

export function getTicketDetail(
  ticketId: number,
  signal?: AbortSignal
): Promise<TicketDetailRead> {
  return apiRequest<TicketDetailRead>(`/tickets/${ticketId}`, { signal });
}

export function createTicket(
  payload: TicketCreatePayload
): Promise<TicketRead> {
  return apiRequest<TicketRead>("/tickets", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function patchTicket(
  ticketId: number,
  payload: TicketPatchPayload
): Promise<TicketRead> {
  return apiRequest<TicketRead>(`/tickets/${ticketId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function addTicketComment(
  ticketId: number,
  payload: CommentCreatePayload
): Promise<CommentRead> {
  return apiRequest<CommentRead>(`/tickets/${ticketId}/comments`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
