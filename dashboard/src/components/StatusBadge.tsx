import { Badge } from "@/components/ui/badge";
import type { LoadStatus, Classification, Sentiment } from "@/lib/types";

const STATUS_STYLES: Record<LoadStatus, string> = {
  posted: "bg-blue-500/20 text-blue-400 border-blue-500/30",
  covered: "bg-amber-500/20 text-amber-400 border-amber-500/30",
  in_transit: "bg-green-500/20 text-green-400 border-green-500/30",
  delivered: "bg-zinc-500/20 text-zinc-400 border-zinc-500/30",
  invoiced: "bg-purple-500/20 text-purple-400 border-purple-500/30",
};

const CLASSIFICATION_STYLES: Record<Classification, string> = {
  booked: "bg-green-500/20 text-green-400 border-green-500/30",
  declined: "bg-red-500/20 text-red-400 border-red-500/30",
  negotiation: "bg-amber-500/20 text-amber-400 border-amber-500/30",
  transferred: "bg-blue-500/20 text-blue-400 border-blue-500/30",
  failed_verification: "bg-red-500/20 text-red-400 border-red-500/30",
  dropped: "bg-zinc-500/20 text-zinc-400 border-zinc-500/30",
};

const SENTIMENT_STYLES: Record<Sentiment, string> = {
  positive: "bg-green-500/20 text-green-400 border-green-500/30",
  neutral: "bg-zinc-500/20 text-zinc-400 border-zinc-500/30",
  negative: "bg-amber-500/20 text-amber-400 border-amber-500/30",
  frustrated: "bg-red-500/20 text-red-400 border-red-500/30",
};

export function StatusBadge({ status }: { status: LoadStatus }) {
  return (
    <Badge variant="outline" className={STATUS_STYLES[status]}>
      {status.replace("_", " ")}
    </Badge>
  );
}

export function ClassificationBadge({ classification }: { classification: Classification }) {
  return (
    <Badge variant="outline" className={CLASSIFICATION_STYLES[classification]}>
      {classification.replace("_", " ")}
    </Badge>
  );
}

export function SentimentBadge({ sentiment }: { sentiment: Sentiment }) {
  return (
    <Badge variant="outline" className={SENTIMENT_STYLES[sentiment]}>
      {sentiment}
    </Badge>
  );
}

export function EquipmentBadge({ type }: { type: string }) {
  return (
    <Badge variant="outline" className="bg-zinc-800 text-zinc-300 border-zinc-700">
      {type.replace("_", " ")}
    </Badge>
  );
}
