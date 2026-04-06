"use client";

import { useState, useCallback } from "react";
import { Button } from "@/components/ui/button";

export function VoiceConnect() {
  const [status, setStatus] = useState<
    "disconnected" | "connecting" | "connected"
  >("disconnected");
  const [muted, setMuted] = useState(false);

  const handleConnect = useCallback(async () => {
    if (status === "connected") {
      setStatus("disconnected");
      return;
    }

    setStatus("connecting");
    // In production, this would:
    // 1. Fetch a LiveKit token from the API
    // 2. Connect to a LiveKit room via livekit-client
    // 3. Publish the user's microphone
    // For the demo, we simulate the connection
    setTimeout(() => setStatus("connected"), 1000);
  }, [status]);

  return (
    <div className="flex items-center gap-3">
      <Button
        onClick={handleConnect}
        variant={status === "connected" ? "destructive" : "default"}
        size="sm"
        className={
          status === "connected"
            ? "bg-red-500/20 text-red-400 border-red-500/30 hover:bg-red-500/30"
            : "bg-green-500/20 text-green-400 border-green-500/30 hover:bg-green-500/30"
        }
      >
        {status === "disconnected" && "Talk to Agent"}
        {status === "connecting" && "Connecting..."}
        {status === "connected" && "End Call"}
      </Button>
      {status === "connected" && (
        <Button
          onClick={() => setMuted(!muted)}
          variant="outline"
          size="sm"
          className="border-[#1A1A1A] text-[#A1A1AA]"
        >
          {muted ? "Unmute" : "Mute"}
        </Button>
      )}
      <div className="flex items-center gap-1.5">
        <div
          className={`w-2 h-2 rounded-full ${
            status === "connected"
              ? "bg-green-500 animate-pulse"
              : status === "connecting"
                ? "bg-amber-500 animate-pulse"
                : "bg-zinc-600"
          }`}
        />
        <span className="text-xs text-[#A1A1AA]">{status}</span>
      </div>
    </div>
  );
}
