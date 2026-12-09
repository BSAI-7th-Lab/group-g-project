import { apiRequest } from "./client";
import type { HealthStatus, RootInfo } from "../types/api";

export const systemApi = {
  getRoot: (baseUrl?: string) =>
    apiRequest<RootInfo>("/", { baseUrl }),

  getHealth: (baseUrl?: string) =>
    apiRequest<HealthStatus>("/health", { baseUrl }),
};
