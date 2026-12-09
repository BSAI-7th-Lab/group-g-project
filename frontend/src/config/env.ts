/**
 * Environment configuration shared across the Admin and Teacher portals.
 * Works seamlessly in Vite browser builds and Node/Vitest integration tests.
 */
export function getApiBaseUrl(): string {
  const viteEnv =
    typeof import.meta !== "undefined"
      ? (import.meta as unknown as { env?: Record<string, string | undefined> }).env
      : undefined;

  const globalWithProcess = globalThis as unknown as {
    process?: { env?: Record<string, string | undefined> };
  };
  const nodeEnv = globalWithProcess.process?.env;

  const raw =
    viteEnv?.VITE_API_BASE_URL ??
    nodeEnv?.VITE_API_BASE_URL ??
    "http://127.0.0.1:8000";

  return raw.replace(/\/+$/, "");
}
