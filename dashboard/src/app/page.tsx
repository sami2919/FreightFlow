"use client";

import { LoadBoard } from "@/components/LoadBoard";

export default function Home() {
  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Load Board</h1>
        <p className="text-sm text-[#A1A1AA] font-mono">
          Real-time freight operations
        </p>
      </div>
      <LoadBoard />
    </div>
  );
}
