from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NegotiationResult:
    action: str  # "accept", "counter", "best_and_final", "decline"
    rate: float
    message: str


def evaluate_counteroffer(
    loadboard_rate: float,
    counteroffer: float,
    round_num: int,
    max_rounds: int = 3,
    ceiling_multiplier: float = 1.25,
) -> NegotiationResult:
    """Deterministic negotiation engine with configurable guardrails."""
    ceiling = loadboard_rate * ceiling_multiplier

    if counteroffer <= loadboard_rate:
        return NegotiationResult(
            action="accept",
            rate=counteroffer,
            message=f"That works for us at ${counteroffer:.2f} per mile.",
        )

    if counteroffer > ceiling:
        if round_num >= max_rounds:
            return NegotiationResult(
                action="decline",
                rate=ceiling,
                message=(
                    f"I appreciate your time, but ${counteroffer:.2f} is above "
                    f"what we can do on this lane. Our best rate is ${ceiling:.2f}/mi."
                ),
            )
        return NegotiationResult(
            action="best_and_final",
            rate=ceiling,
            message=(
                f"I understand you're looking for ${counteroffer:.2f}, but the best "
                f"I can offer on this lane is ${ceiling:.2f} per mile. Can we make that work?"
            ),
        )

    if round_num >= max_rounds:
        return NegotiationResult(
            action="accept",
            rate=counteroffer,
            message=f"Alright, let's lock it in at ${counteroffer:.2f} per mile.",
        )

    midpoint = loadboard_rate + (counteroffer - loadboard_rate) * 0.5
    return NegotiationResult(
        action="counter",
        rate=round(midpoint, 2),
        message=(
            f"How about we meet closer to ${midpoint:.2f} per mile? "
            f"That's a fair rate for this lane."
        ),
    )
