"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  ResponsiveContainer,
  Cell,
} from "recharts";
import type { Call } from "@/lib/types";

const SENTIMENT_COLORS: Record<string, string> = {
  positive: "#22C55E",
  neutral: "#A1A1AA",
  negative: "#F59E0B",
  frustrated: "#EF4444",
};

export function SentimentChart({ calls }: { calls: Call[] }) {
  const counts: Record<string, number> = {
    positive: 0,
    neutral: 0,
    negative: 0,
    frustrated: 0,
  };

  calls.forEach((call) => {
    if (call.sentiment && call.sentiment in counts) {
      counts[call.sentiment]++;
    }
  });

  const data = Object.entries(counts).map(([sentiment, count]) => ({
    sentiment,
    count,
  }));

  const allZero = data.every((d) => d.count === 0);

  if (allZero) {
    return (
      <div className="flex items-center justify-center h-[300px] text-[#A1A1AA] text-sm">
        No sentiment data available yet.
      </div>
    );
  }

  const labelParts = data.map((d) => `${d.sentiment}: ${d.count}`).join(", ");

  return (
    <div role="img" aria-label={`Sentiment distribution: ${labelParts}`}>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <XAxis
            dataKey="sentiment"
            tick={{ fill: "#A1A1AA", fontSize: 12 }}
            axisLine={{ stroke: "#1A1A1A" }}
            tickLine={false}
          />
          <YAxis
            tick={{ fill: "#A1A1AA", fontSize: 12 }}
            axisLine={{ stroke: "#1A1A1A" }}
            tickLine={false}
            allowDecimals={false}
          />
          <Bar dataKey="count" radius={[4, 4, 0, 0]}>
            {data.map((entry) => (
              <Cell
                key={entry.sentiment}
                fill={SENTIMENT_COLORS[entry.sentiment] || "#A1A1AA"}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
