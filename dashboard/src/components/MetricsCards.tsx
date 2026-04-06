import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsSkeleton } from "./Skeleton";

interface MetricCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  accent?: "green" | "amber" | "red" | "default";
}

function MetricCard({ title, value, subtitle, accent = "default" }: MetricCardProps) {
  const accentColors = {
    green: "text-green-400",
    amber: "text-amber-400",
    red: "text-red-400",
    default: "text-[#FAFAFA]",
  };

  return (
    <Card className="bg-[#111111] border-[#1A1A1A]">
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-normal text-[#A1A1AA]">{title}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className={`text-2xl font-mono font-bold ${accentColors[accent]}`}>
          {value}
        </div>
        {subtitle && (
          <p className="text-xs text-[#A1A1AA] mt-1">{subtitle}</p>
        )}
      </CardContent>
    </Card>
  );
}

interface MetricsCardsProps {
  calls: Array<{
    classification: string | null;
    duration_seconds: number | null;
    eval_score: number | null;
  }>;
}

export function MetricsCards({ calls }: MetricsCardsProps) {
  if (calls.length === 0) {
    return <MetricsSkeleton count={4} />;
  }

  const total = calls.length;
  const booked = calls.filter((c) => c.classification === "booked").length;
  const bookingRate = total > 0 ? ((booked / total) * 100).toFixed(1) : "0";
  const avgDuration = total > 0
    ? Math.round(
        calls.reduce((sum, c) => sum + (c.duration_seconds || 0), 0) / total
      )
    : 0;
  const durationStr = avgDuration > 60
    ? `${Math.floor(avgDuration / 60)}m ${avgDuration % 60}s`
    : `${avgDuration}s`;
  const evalScores = calls.filter((c) => c.eval_score != null);
  const avgEval = evalScores.length > 0
    ? (evalScores.reduce((sum, c) => sum + (c.eval_score || 0), 0) / evalScores.length).toFixed(1)
    : "—";

  return (
    <div className="grid grid-cols-4 gap-4 mb-6">
      <MetricCard title="Total Calls" value={total} />
      <MetricCard
        title="Booking Rate"
        value={`${bookingRate}%`}
        accent={Number(bookingRate) > 30 ? "green" : "amber"}
      />
      <MetricCard title="Avg Duration" value={durationStr} />
      <MetricCard
        title="Avg Eval Score"
        value={avgEval}
        accent={Number(avgEval) > 70 ? "green" : Number(avgEval) > 50 ? "amber" : "red"}
      />
    </div>
  );
}
