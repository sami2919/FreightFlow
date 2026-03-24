from __future__ import annotations

from typing import TypedDict, Any

from langchain_core.messages import BaseMessage


class FreightFlowState(TypedDict):
    """Shared state across all agent nodes in the LangGraph workflow."""
    call_id: str
    messages: list[BaseMessage]
    carrier_mc: str | None
    carrier_verified: bool
    carrier_info: dict[str, Any] | None
    carrier_preferences: dict[str, Any] | None
    matched_loads: list[dict[str, Any]]
    selected_load: dict[str, Any] | None
    negotiation_rounds: list[dict[str, Any]]
    final_rate: float | None
    appointment: dict[str, Any] | None
    classification: str | None
    sentiment: str | None
    sentiment_reason: str | None
    current_agent: str
    handoff_payload: dict[str, Any] | None
    extracted_params: dict[str, Any]
