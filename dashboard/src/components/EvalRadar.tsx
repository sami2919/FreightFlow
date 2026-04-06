"use client";

import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer,
} from "recharts";

interface EvalRadarProps {
  dimensions: {
    data_accuracy: number;
    task_completion: number;
    negotiation_quality: number;
    communication: number;
    autonomy: number;
  };
}

export function EvalRadar({ dimensions }: EvalRadarProps) {
  const allZero = Object.values(dimensions).every((v) => v === 0);

  if (allZero) {
    return (
      <div className="flex items-center justify-center h-[300px] text-[#A1A1AA] text-sm">
        No eval data available yet.
      </div>
    );
  }

  const data = [
    { dimension: "Data Accuracy", score: dimensions.data_accuracy },
    { dimension: "Task Completion", score: dimensions.task_completion },
    { dimension: "Negotiation", score: dimensions.negotiation_quality },
    { dimension: "Communication", score: dimensions.communication },
    { dimension: "Autonomy", score: dimensions.autonomy },
  ];

  return (
    <div role="img" aria-label={`Eval scores: Data Accuracy ${dimensions.data_accuracy}, Task Completion ${dimensions.task_completion}, Negotiation ${dimensions.negotiation_quality}, Communication ${dimensions.communication}, Autonomy ${dimensions.autonomy}`}>
      <ResponsiveContainer width="100%" height={300}>
        <RadarChart data={data}>
          <PolarGrid stroke="#1A1A1A" />
          <PolarAngleAxis
            dataKey="dimension"
            tick={{ fill: "#A1A1AA", fontSize: 11 }}
          />
          <PolarRadiusAxis
            angle={90}
            domain={[0, 100]}
            tick={{ fill: "#A1A1AA", fontSize: 10 }}
            axisLine={false}
          />
          <Radar
            name="Score"
            dataKey="score"
            stroke="#22C55E"
            fill="#22C55E"
            fillOpacity={0.2}
            strokeWidth={2}
          />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
