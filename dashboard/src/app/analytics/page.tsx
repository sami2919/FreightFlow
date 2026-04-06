"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useEvalAnalytics, useCalls } from "@/lib/queries";
import { EvalRadar } from "@/components/EvalRadar";
import { SentimentChart } from "@/components/SentimentChart";
import { MetricsSkeleton, ChartSkeleton } from "@/components/Skeleton";

export default function AnalyticsPage() {
  const { data: analytics, isLoading: analyticsLoading } = useEvalAnalytics();
  const { data: calls, isLoading: callsLoading } = useCalls();

  if (analyticsLoading || callsLoading) {
    return (
      <div>
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold">Analytics</h1>
        </div>
        <MetricsSkeleton count={4} />
        <div className="grid grid-cols-2 gap-6">
          <ChartSkeleton />
          <ChartSkeleton />
        </div>
      </div>
    );
  }

  const total = calls?.length ?? 0;
  const booked =
    calls?.filter((c) => c.classification === "booked").length ?? 0;
  const bookingRate = total > 0 ? ((booked / total) * 100).toFixed(1) : "0";

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Analytics</h1>
        <p className="text-sm text-[#A1A1AA] font-mono">
          Agent performance metrics
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        <Card className="bg-[#111111] border-[#1A1A1A]">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-normal text-[#A1A1AA]">
              Total Calls
            </CardTitle>
          </CardHeader>
          <CardContent>
            <span className="text-2xl font-mono font-bold">{total}</span>
          </CardContent>
        </Card>
        <Card className="bg-[#111111] border-[#1A1A1A]">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-normal text-[#A1A1AA]">
              Avg Eval Score
            </CardTitle>
          </CardHeader>
          <CardContent>
            <span className="text-2xl font-mono font-bold text-green-400">
              {analytics?.avg_composite_score ?? "—"}
            </span>
          </CardContent>
        </Card>
        <Card className="bg-[#111111] border-[#1A1A1A]">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-normal text-[#A1A1AA]">
              Booking Rate
            </CardTitle>
          </CardHeader>
          <CardContent>
            <span className="text-2xl font-mono font-bold text-amber-400">
              {bookingRate}%
            </span>
          </CardContent>
        </Card>
        <Card className="bg-[#111111] border-[#1A1A1A]">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-normal text-[#A1A1AA]">
              Total Evals
            </CardTitle>
          </CardHeader>
          <CardContent>
            <span className="text-2xl font-mono font-bold">
              {analytics?.total_evals ?? 0}
            </span>
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-2 gap-6">
        <Card className="bg-[#111111] border-[#1A1A1A]">
          <CardHeader>
            <CardTitle className="text-sm text-[#A1A1AA]">
              Eval Dimensions
            </CardTitle>
          </CardHeader>
          <CardContent>
            {analytics?.dimensions ? (
              <EvalRadar dimensions={analytics.dimensions} />
            ) : (
              <p className="text-[#A1A1AA] text-sm">No eval data yet.</p>
            )}
          </CardContent>
        </Card>
        <Card className="bg-[#111111] border-[#1A1A1A]">
          <CardHeader>
            <CardTitle className="text-sm text-[#A1A1AA]">
              Sentiment Distribution
            </CardTitle>
          </CardHeader>
          <CardContent>
            {calls && calls.length > 0 ? (
              <SentimentChart calls={calls} />
            ) : (
              <p className="text-[#A1A1AA] text-sm">No call data yet.</p>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
