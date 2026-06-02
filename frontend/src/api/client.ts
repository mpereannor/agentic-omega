import type { ActiveRunResponse } from "./types";

const BASE = (import.meta.env.VITE_API_URL as string | undefined) ?? "http://localhost:8000";

export const api = {
  base: BASE,

  async get<T>(path: string): Promise<T> {
    const res = await fetch(`${BASE}${path}`);
    if (!res.ok) {
      let detail = "";
      try {
        const json = await res.json();
        detail = json?.detail ?? JSON.stringify(json);
      } catch {
        detail = await res.text().catch(() => "");
      }
      throw new Error(detail || `GET ${path} → ${res.status}`);
    }
    return res.json() as Promise<T>;
  },

  async post<T>(path: string, body: unknown): Promise<T> {
    const res = await fetch(`${BASE}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!res.ok) {
      let detail = "";
      try {
        const json = await res.json();
        detail = json?.detail ?? JSON.stringify(json);
      } catch {
        detail = await res.text().catch(() => "");
      }
      throw new Error(detail || `POST ${path} → ${res.status}`);
    }
    return res.json() as Promise<T>;
  },

  sseUrl(path: string): string {
    return `${BASE}${path}`;
  },

  async getActiveRun(): Promise<ActiveRunResponse> {
    return this.get<ActiveRunResponse>("/run/active");
  },

  async stopRun(mode?: "pipeline" | "manual"): Promise<{ stopped: boolean; scenario_id: string }> {
    return this.post<{ stopped: boolean; scenario_id: string }>("/run/stop", { run_mode: mode ?? "pipeline" });
  },
};
