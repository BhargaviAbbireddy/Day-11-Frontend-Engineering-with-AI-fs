import type { Category, TaskCreatePayload, TaskItem } from "../types/task";

export const TASKS_API_BASE_URL: string =
  import.meta.env.VITE_TASKS_API_URL || "http://127.0.0.1:8001";

export class ApiError extends Error {
  status: number;
  detail: string;

  constructor(status: number, message: string, detail?: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail ?? message;
  }
}

async function parseErrorResponse(response: Response): Promise<ApiError> {
  try {
    const body = (await response.json()) as {
      title?: string;
      detail?: string;
      message?: string;
    };
    const msg = body.title || `Request failed (${response.status})`;
    const detail = body.detail || body.message || msg;
    return new ApiError(response.status, msg, detail);
  } catch {
    return new ApiError(
      response.status,
      `HTTP ${response.status} ${response.statusText}`,
      "Unable to parse server error payload."
    );
  }
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${TASKS_API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    throw await parseErrorResponse(response);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

export function fetchTasks(signal?: AbortSignal): Promise<TaskItem[]> {
  return requestJson<TaskItem[]>("/tasks", { signal });
}

export function fetchCategories(signal?: AbortSignal): Promise<Category[]> {
  return requestJson<Category[]>("/categories", { signal });
}

export function createTask(payload: TaskCreatePayload): Promise<TaskItem> {
  return requestJson<TaskItem>("/tasks", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function patchTaskCompleted(
  taskId: number,
  completed: boolean
): Promise<TaskItem> {
  return requestJson<TaskItem>(`/tasks/${taskId}`, {
    method: "PATCH",
    body: JSON.stringify({ completed }),
  });
}

export function deleteTask(taskId: number): Promise<void> {
  return requestJson<void>(`/tasks/${taskId}`, {
    method: "DELETE",
  });
}
