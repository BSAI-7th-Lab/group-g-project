import { getApiBaseUrl } from "../config/env";
import type { BookingConflictItem } from "../types/api";

export interface ErrorDetailsPayload {
  conflicts?: BookingConflictItem[];
  conflicting_timetable_ids?: number[];
  [key: string]: unknown;
}

export class ApiClientError extends Error {
  status: number;
  code: string;
  details: unknown;

  constructor(
    status: number,
    code: string,
    message: string,
    details: unknown = null,
  ) {
    super(message);
    this.name = "ApiClientError";
    this.status = status;
    this.code = code;
    this.details = details;
  }

  getConflictMessages(): string[] {
    if (
      this.details &&
      typeof this.details === "object" &&
      "conflicts" in this.details
    ) {
      const raw = (this.details as ErrorDetailsPayload).conflicts;
      if (Array.isArray(raw)) {
        return raw
          .map((item) =>
            typeof item === "string" ? item : item?.message ?? "",
          )
          .filter(Boolean);
      }
    }
    return [];
  }
}

export interface RequestOptions {
  method?: "GET" | "POST" | "PATCH" | "DELETE";
  body?: unknown;
  query?: Record<string, string | number | boolean | undefined | null>;
  baseUrl?: string;
}

export function buildQueryString(
  query?: Record<string, string | number | boolean | undefined | null>,
): string {
  if (!query) return "";
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value !== undefined && value !== null && value !== "") {
      params.set(key, String(value));
    }
  }
  const encoded = params.toString();
  return encoded ? `?${encoded}` : "";
}

export async function apiRequest<T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const { method = "GET", body, query, baseUrl } = options;
  const root = (baseUrl ?? getApiBaseUrl()).replace(/\/+$/, "");
  const url = `${root}${path}${buildQueryString(query)}`;

  const headers: Record<string, string> = {};
  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
  }

  let response: Response;
  try {
    response = await fetch(url, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch (err) {
    throw new ApiClientError(
      0,
      "NETWORK_ERROR",
      `Unable to reach backend at ${root}. Make sure FastAPI/Uvicorn is running.`,
      err instanceof Error ? err.message : String(err),
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const text = await response.text();
  let parsed: unknown = null;
  if (text) {
    try {
      parsed = JSON.parse(text);
    } catch {
      parsed = text;
    }
  }

  if (!response.ok) {
    if (
      parsed &&
      typeof parsed === "object" &&
      "error" in parsed &&
      parsed.error &&
      typeof parsed.error === "object"
    ) {
      const errObj = parsed.error as {
        code?: string;
        message?: string;
        details?: unknown;
      };
      throw new ApiClientError(
        response.status,
        errObj.code ?? `HTTP_${response.status}`,
        errObj.message ?? `Request failed with status ${response.status}.`,
        errObj.details ?? null,
      );
    }

    throw new ApiClientError(
      response.status,
      `HTTP_${response.status}`,
      typeof parsed === "string" && parsed
        ? parsed
        : `Request failed with status ${response.status}.`,
      parsed,
    );
  }

  return parsed as T;
}

export function toErrorMessage(error: unknown): string {
  if (error instanceof ApiClientError) {
    const conflicts = error.getConflictMessages();
    if (conflicts.length > 0) {
      return `${error.message} (${conflicts.join(" | ")})`;
    }
    return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "An unexpected error occurred.";
}
