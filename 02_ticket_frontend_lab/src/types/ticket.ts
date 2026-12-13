export type UserRole = "employee" | "agent" | "admin";

export type TicketStatus = "open" | "in_progress" | "resolved" | "closed";

export type TicketPriority = "low" | "medium" | "high" | "critical";

export const TICKET_STATUSES: TicketStatus[] = [
  "open",
  "in_progress",
  "resolved",
  "closed",
];

export const TICKET_PRIORITIES: TicketPriority[] = [
  "low",
  "medium",
  "high",
  "critical",
];

export const TICKET_CATEGORIES: string[] = [
  "network",
  "software",
  "infrastructure",
  "hardware",
  "access",
  "devops",
];

export const ALLOWED_STATUS_TRANSITIONS: Record<TicketStatus, TicketStatus[]> = {
  open: ["open", "in_progress", "resolved", "closed"],
  in_progress: ["in_progress", "open", "resolved", "closed"],
  resolved: ["resolved", "in_progress", "closed"],
  closed: ["closed", "open"],
};

export interface UserRead {
  id: number;
  name: string;
  email: string;
  role: UserRole;
  created_at: string;
}

export interface CommentRead {
  id: number;
  ticket_id: number;
  author_id: number;
  body: string;
  created_at: string;
  author: UserRead | null;
}

export interface TicketRead {
  id: number;
  title: string;
  description: string;
  category: string;
  status: TicketStatus;
  priority: TicketPriority;
  reporter_id: number;
  assignee_id: number | null;
  created_at: string;
  updated_at: string;
  reporter: UserRead | null;
  assignee: UserRead | null;
}

export interface TicketDetailRead extends TicketRead {
  comments: CommentRead[];
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  has_next: boolean;
  has_prev: boolean;
}

export interface TicketCreatePayload {
  title: string;
  description: string;
  category: string;
  priority: TicketPriority;
  reporter_id: number;
  assignee_id?: number | null;
}

export interface TicketPatchPayload {
  title?: string;
  description?: string;
  category?: string;
  status?: TicketStatus;
  priority?: TicketPriority;
  assignee_id?: number | null;
}

export interface CommentCreatePayload {
  author_id: number;
  body: string;
}

export interface TicketFilterState {
  status: "" | TicketStatus;
  priority: "" | TicketPriority;
  category: string;
  search: string;
  page: number;
  pageSize: number;
}
