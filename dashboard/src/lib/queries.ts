"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "./api";

export function useLoads(params?: Record<string, string>) {
  return useQuery({
    queryKey: ["loads", params],
    queryFn: () => api.loads.list(params),
    refetchInterval: 10000,
  });
}

export function useLoad(id: string) {
  return useQuery({
    queryKey: ["loads", id],
    queryFn: () => api.loads.get(id),
    refetchInterval: 5000,
  });
}

export function useCalls(params?: Record<string, string>) {
  return useQuery({
    queryKey: ["calls", params],
    queryFn: () => api.calls.list(params),
    refetchInterval: 5000,
  });
}

export function useCallEvents(callId: string) {
  return useQuery({
    queryKey: ["calls", callId, "events"],
    queryFn: () => api.calls.events(callId),
    refetchInterval: 2000,
  });
}

export function useEvalAnalytics() {
  return useQuery({
    queryKey: ["evals", "analytics"],
    queryFn: () => api.evals.analytics(),
    refetchInterval: 30000,
  });
}

export function useEvals() {
  return useQuery({
    queryKey: ["evals"],
    queryFn: () => api.evals.list(),
    refetchInterval: 10000,
  });
}

export function useCarriers() {
  return useQuery({
    queryKey: ["carriers"],
    queryFn: () => api.carriers.list(),
  });
}
