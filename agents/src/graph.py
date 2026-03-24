from __future__ import annotations

from typing import Any
from uuid import uuid4

from langchain_core.messages import HumanMessage, BaseMessage
from langgraph.graph import StateGraph, START, END

from .state import FreightFlowState
from .nodes.sales import build_sales_agent
from .nodes.scheduler import build_scheduler_agent
from .nodes.check_call import build_check_call_agent
from .nodes.classify import classify_call


async def sales_node(state: FreightFlowState) -> dict[str, Any]:
    """Run the sales agent on the current messages."""
    agent = build_sales_agent()
    result = await agent.ainvoke({"messages": state["messages"]})
    return {"messages": result["messages"]}


async def scheduler_node(state: FreightFlowState) -> dict[str, Any]:
    """Run the scheduler agent on the current messages."""
    agent = build_scheduler_agent()
    result = await agent.ainvoke({"messages": state["messages"]})
    return {"messages": result["messages"]}


async def check_call_node(state: FreightFlowState) -> dict[str, Any]:
    """Run the check call agent on the current messages."""
    agent = build_check_call_agent()
    result = await agent.ainvoke({"messages": state["messages"]})
    return {"messages": result["messages"]}


async def classify_node(state: FreightFlowState) -> dict[str, Any]:
    """Post-call classification."""
    result = await classify_call(state["messages"])
    return {
        "classification": result["classification"],
        "sentiment": result["sentiment"],
        "sentiment_reason": result["sentiment_reason"],
        "extracted_params": result["extracted_params"],
    }


def route_entry(state: FreightFlowState) -> str:
    """Route to the appropriate agent based on call type."""
    agent = state.get("current_agent", "sales")
    if agent in ("sales", "scheduler", "check_call"):
        return agent
    return "sales"


def build_graph():
    """Build the FreightFlow LangGraph workflow."""
    graph = StateGraph(FreightFlowState)

    # Add nodes
    graph.add_node("sales", sales_node)
    graph.add_node("scheduler", scheduler_node)
    graph.add_node("check_call", check_call_node)
    graph.add_node("classify", classify_node)

    # Entry routing
    graph.add_conditional_edges(START, route_entry)

    # All agent nodes go to classify when done
    graph.add_edge("sales", "classify")
    graph.add_edge("scheduler", "classify")
    graph.add_edge("check_call", "classify")

    # Classification is terminal
    graph.add_edge("classify", END)

    return graph.compile()


def initial_state(
    call_id: str | None = None,
    agent_type: str = "sales",
) -> FreightFlowState:
    """Create initial state for a new call."""
    return FreightFlowState(
        call_id=call_id or str(uuid4()),
        messages=[],
        carrier_mc=None,
        carrier_verified=False,
        carrier_info=None,
        carrier_preferences=None,
        matched_loads=[],
        selected_load=None,
        negotiation_rounds=[],
        final_rate=None,
        appointment=None,
        classification=None,
        sentiment=None,
        sentiment_reason=None,
        current_agent=agent_type,
        handoff_payload=None,
        extracted_params={},
    )
