import type {
  Load,
  LoadDetail,
  Carrier,
  Call,
  CallEvent,
  Appointment,
  Eval,
  EvalAnalytics,
  HandoffPayload,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchApi<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...options?.headers },
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json() as Promise<T>;
}

export const api = {
  loads: {
    list: (params?: Record<string, string>) => {
      const qs = params ? "?" + new URLSearchParams(params) : "";
      return fetchApi<Load[]>(`/api/loads${qs}`);
    },
    get: (id: string) => fetchApi<LoadDetail>(`/api/loads/${id}`),
    update: (id: string, data: Partial<Load>) =>
      fetchApi<Load>(`/api/loads/${id}`, {
        method: "PATCH",
        body: JSON.stringify(data),
      }),
  },
  carriers: {
    list: () => fetchApi<Carrier[]>("/api/carriers"),
    getByMc: (mc: string) => fetchApi<Carrier>(`/api/carriers/mc/${mc}`),
  },
  calls: {
    list: (params?: Record<string, string>) => {
      const qs = params ? "?" + new URLSearchParams(params) : "";
      return fetchApi<Call[]>(`/api/calls${qs}`);
    },
    get: (id: string) => fetchApi<Call>(`/api/calls/${id}`),
    events: (id: string) => fetchApi<CallEvent[]>(`/api/calls/${id}/events`),
  },
  handoff: {
    get: (callId: string) =>
      fetchApi<HandoffPayload>(`/api/handoff/${callId}`),
  },
  appointments: {
    list: (loadId?: string) => {
      const qs = loadId ? `?load_id=${loadId}` : "";
      return fetchApi<Appointment[]>(`/api/appointments${qs}`);
    },
  },
  evals: {
    list: () => fetchApi<Eval[]>("/api/evals"),
    analytics: () => fetchApi<EvalAnalytics>("/api/evals/analytics"),
    get: (callId: string) => fetchApi<Eval>(`/api/evals/${callId}`),
  },
};
