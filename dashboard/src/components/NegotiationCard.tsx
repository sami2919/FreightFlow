import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface NegotiationRound {
  round: number;
  carrier_offer: number;
  agent_response: number;
  action: string;
}

export function NegotiationCard({
  rounds,
  loadboardRate,
  finalRate,
}: {
  rounds: NegotiationRound[];
  loadboardRate?: number;
  finalRate?: number | null;
}) {
  if (rounds.length === 0) {
    return null;
  }

  return (
    <Card className="bg-[#111111] border-[#1A1A1A]">
      <CardHeader className="pb-2">
        <CardTitle className="text-sm text-[#A1A1AA]">Negotiation</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex items-center gap-2 text-xs font-mono">
          {loadboardRate && (
            <>
              <span className="text-blue-400">${loadboardRate.toFixed(2)}</span>
              <span className="text-[#A1A1AA]">→</span>
            </>
          )}
          {rounds.map((round, i) => (
            <span key={i} className="flex items-center gap-1">
              <span className="text-red-400">${round.carrier_offer.toFixed(2)}</span>
              <span className="text-[#A1A1AA]">/</span>
              <span className="text-green-400">${round.agent_response.toFixed(2)}</span>
              {i < rounds.length - 1 && <span className="text-[#A1A1AA]">→</span>}
            </span>
          ))}
          {finalRate && (
            <>
              <span className="text-[#A1A1AA]">→</span>
              <span className="text-amber-400 font-bold">${finalRate.toFixed(2)}/mi</span>
            </>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
