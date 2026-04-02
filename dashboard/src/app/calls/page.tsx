"use client";

import { CallLog } from "@/components/CallLog";
import { MetricsCards } from "@/components/MetricsCards";
import { useCalls } from "@/lib/queries";

export default function CallsPage() {
  const { data: calls } = useCalls();

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Call Log</h1>
        <p className="text-sm text-[#A1A1AA] font-mono">
          AI agent call history
        </p>
      </div>
      <MetricsCards calls={calls ?? []} />
      <CallLog />
    </div>
  );
}
