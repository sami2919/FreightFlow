"use client";

import { useEffect, useRef, useState } from "react";
import { TranscriptSocket } from "@/lib/ws";
import type { CallEvent } from "@/lib/types";

export function LiveTranscript({ callId }: { callId?: string }) {
  const [events, setEvents] = useState<CallEvent[]>([]);
  const [connected, setConnected] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const socket = new TranscriptSocket();
    socket.connect();
    setConnected(true);

    const unsub = socket.subscribe((event) => {
      if (!callId || event.call_id === callId) {
        setEvents((prev) => [...prev, event]);
      }
    });

    return () => {
      unsub();
      socket.disconnect();
      setConnected(false);
    };
  }, [callId]);

  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [events]);

  return (
    <div className="rounded-lg border border-[#1A1A1A] bg-[#111111] p-4 h-[500px] overflow-y-auto">
      <div className="flex items-center gap-2 mb-3">
        <div className={`w-2 h-2 rounded-full ${connected ? "bg-green-500 animate-pulse" : "bg-red-500"}`} />
        <span className="text-xs text-[#A1A1AA]">
          {connected ? "Listening..." : "Disconnected"}
        </span>
      </div>
      <div className="space-y-2">
        {events.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <div className={`w-3 h-3 rounded-full mb-3 ${connected ? "bg-[#22C55E] animate-pulse" : "bg-red-500"}`} />
            <p className="text-sm text-[#A1A1AA]">
              {connected ? "Listening for transcript..." : "Connecting to live feed..."}
            </p>
            <p className="text-xs text-[#A1A1AA] mt-1">
              Speak to an agent to see real-time transcription here.
            </p>
          </div>
        )}
        {events.map((event, i) => (
          <div
            key={i}
            className={`flex ${event.speaker === "agent" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-[80%] rounded-lg px-3 py-2 text-sm ${
                event.speaker === "agent"
                  ? "bg-green-500/10 text-green-300 border border-green-500/20"
                  : "bg-zinc-800 text-zinc-300 border border-zinc-700"
              }`}
            >
              <span className="text-xs text-[#A1A1AA] block mb-0.5">
                {event.speaker || "system"}
              </span>
              {event.content}
            </div>
          </div>
        ))}
        <div ref={scrollRef} />
      </div>
    </div>
  );
}
