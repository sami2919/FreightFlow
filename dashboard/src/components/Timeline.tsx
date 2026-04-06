import { Card, CardContent } from "@/components/ui/card";
import { EmptyState } from "./EmptyState";
import type { Call } from "@/lib/types";

export function Timeline({ calls }: { calls: Call[] }) {
  if (calls.length === 0) {
    return (
      <EmptyState
        title="No communication history"
        description="Calls and events for this load will appear here in chronological order."
      />
    );
  }

  return (
    <div className="space-y-4">
      {calls.map((call) => (
        <div key={call.id} className="relative pl-6 border-l border-[#1A1A1A]">
          <div className="absolute -left-1.5 top-1 w-3 h-3 rounded-full bg-[#1A1A1A] border-2 border-green-500" />
          <Card className="bg-[#111111] border-[#1A1A1A]">
            <CardContent className="p-3">
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-mono text-[#A1A1AA]">
                  {new Date(call.created_at).toLocaleString("en-US", {
                    month: "short",
                    day: "numeric",
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </span>
                <span className="text-xs text-[#A1A1AA]">
                  {call.agent_type.replace("_", " ")} · {call.direction}
                </span>
              </div>
              <div className="text-sm">
                {call.classification && (
                  <span className={`font-medium ${
                    call.classification === "booked" ? "text-green-400" :
                    call.classification === "declined" ? "text-red-400" :
                    "text-amber-400"
                  }`}>
                    {call.classification.replace("_", " ")}
                  </span>
                )}
                {call.final_rate && (
                  <span className="ml-2 font-mono text-amber-400">
                    ${call.final_rate.toFixed(2)}/mi
                  </span>
                )}
              </div>
              {call.transcript && (
                <pre className="mt-2 text-xs font-mono text-[#A1A1AA] whitespace-pre-wrap max-h-32 overflow-y-auto">
                  {call.transcript.slice(0, 500)}
                  {call.transcript.length > 500 ? "..." : ""}
                </pre>
              )}
            </CardContent>
          </Card>
        </div>
      ))}
    </div>
  );
}
