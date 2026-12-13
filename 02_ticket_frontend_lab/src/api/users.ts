import { apiRequest } from "./client";
import type { PaginatedResponse, UserRead } from "../types/ticket";

export function listUsers(
  signal?: AbortSignal
): Promise<PaginatedResponse<UserRead>> {
  return apiRequest<PaginatedResponse<UserRead>>("/users?page=1&page_size=100", {
    signal,
  });
}
