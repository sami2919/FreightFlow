"use client";

import { use } from "react";
import { useLoad } from "@/lib/queries";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Timeline } from "@/components/Timeline";
import { LiveTranscript } from "@/components/LiveTranscript";

export default function LoadDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const { data: load, isLoading } = useLoad(id);

  if (isLoading || !load) {
    return <div className="text-[#A1A1AA]">Loading load details...</div>;
  }

  const statusColor = {
    posted: "text-blue-400",
    covered: "text-amber-400",
    in_transit: "text-green-400",
    delivered: "text-zinc-400",
    invoiced: "text-purple-400",
  }[load.status];

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <h1 className="text-2xl font-bold">
            {load.origin_city}, {load.origin_state} → {load.destination_city}, {load.destination_state}
          </h1>
          <Badge variant="outline" className={`${statusColor} border-current/30 bg-current/10`}>
            {load.status.replace("_", " ")}
          </Badge>
        </div>
        <p className="text-sm text-[#A1A1AA] font-mono">
          {load.id} · {load.equipment_type.replace("_", " ")} · {load.miles} mi · ${load.rate_per_mile.toFixed(2)}/mi
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        <Card className="bg-[#111111] border-[#1A1A1A]">
          <CardHeader className="pb-1">
            <CardTitle className="text-xs text-[#A1A1AA]">Rate</CardTitle>
          </CardHeader>
          <CardContent>
            <span className="font-mono text-lg font-bold text-amber-400">
              ${load.loadboard_rate.toLocaleString("en-US", { minimumFractionDigits: 2 })}
            </span>
          </CardContent>
        </Card>
        <Card className="bg-[#111111] border-[#1A1A1A]">
          <CardHeader className="pb-1">
            <CardTitle className="text-xs text-[#A1A1AA]">Weight</CardTitle>
          </CardHeader>
          <CardContent>
            <span className="font-mono text-lg">
              {load.weight ? `${load.weight.toLocaleString()} lbs` : "\u2014"}
            </span>
          </CardContent>
        </Card>
        <Card className="bg-[#111111] border-[#1A1A1A]">
          <CardHeader className="pb-1">
            <CardTitle className="text-xs text-[#A1A1AA]">Pickup</CardTitle>
          </CardHeader>
          <CardContent>
            <span className="font-mono text-sm">
              {new Date(load.pickup_datetime).toLocaleDateString("en-US", {
                month: "short",
                day: "numeric",
                hour: "2-digit",
                minute: "2-digit",
              })}
            </span>
          </CardContent>
        </Card>
        <Card className="bg-[#111111] border-[#1A1A1A]">
          <CardHeader className="pb-1">
            <CardTitle className="text-xs text-[#A1A1AA]">Commodity</CardTitle>
          </CardHeader>
          <CardContent>
            <span className="text-sm">{load.commodity_type || "\u2014"}</span>
          </CardContent>
        </Card>
      </div>

      {/* Split Layout */}
      <div className="grid grid-cols-2 gap-6">
        <div>
          <h2 className="text-lg font-semibold mb-4">Communication Timeline</h2>
          <Timeline calls={load.calls || []} />
        </div>
        <div>
          <h2 className="text-lg font-semibold mb-4">Live Transcript</h2>
          <LiveTranscript />
        </div>
      </div>
    </div>
  );
}
