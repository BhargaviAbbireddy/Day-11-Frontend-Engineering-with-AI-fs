export const API_BASE_URL: string =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export interface ValidationFieldError {
  loc?: (string | number)[];
  msg?: string;
  type?: string;
}

export interface ProblemDetailPayload {
  type?: string;
  title?: string;
  status?: number;
  detail?: string;
  instance?: string;
  errors?: ValidationFieldError[];
}

export class ApiProblemError extends Error {
  status: number;
  title: string;
  detail: string;
  fieldErrors: Record<string, string>;

  constructor(
    status: number,
    title: string,
    detail: string,
    fieldErrors: Record<string, string> = {}
  ) {
    super(detail);
    this.name = "ApiProblemError";
    this.status = status;
    this.title = title;
    this.detail = detail;
    this.fieldErrors = fieldErrors;
  }
}

function extractFieldErrors(
  errors: ValidationFieldError[] | undefined
): Record<string, string> {
  if (!Array.isArray(errors)) return {};
  const mapped: Record<string, string> = {};
  for (const item of errors) {
    const loc = item.loc ?? [];
    const fieldName = String(loc[loc.length - 1] ?? "");
    if (fieldName && item.msg && !mapped[fieldName]) {
      mapped[fieldName] = item.msg;
    }
  }
  return mapped;
}

async function toProblemError(response: Response): Promise<ApiProblemError> {
  try {
    const body = (await response.json()) as ProblemDetailPayload;
    const title = body.title || `HTTP ${response.status} Error`;
    const detail = body.detail || title;
    const fieldErrors = extractFieldErrors(body.errors);
    return new ApiProblemError(response.status, title, detail, fieldErrors);
  } catch {
    return new ApiProblemError(
      response.status,
      `HTTP ${response.status}`,
      response.statusText || "Unexpected server error response."
    );
  }
}

export async function apiRequest<T>(
  path: string,
  init?: RequestInit
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    throw await toProblemError(response);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}
