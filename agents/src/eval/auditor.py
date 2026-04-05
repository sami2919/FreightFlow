from __future__ import annotations

import json
import uuid

import httpx
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI

from ..config import config
from .rubrics import score_data_accuracy, score_task_completion, score_autonomy

JUDGE_PROMPT = """You are evaluating an AI freight agent's call performance.

Score these dimensions from 0-100:

1. negotiation_quality: Did the agent negotiate effectively? Did it hold the rate floor?
   Was the final rate reasonable for the market? Did it use rate benchmarks?
   (Score 50 if no negotiation occurred)

2. communication: Was the agent professional? Did it use correct freight terminology?
   Were explanations clear? Did it avoid hallucinating load details?

Respond with JSON: {"negotiation_quality": <score>, "communication": <score>, "reasoning": "<brief explanation>"}"""


async def audit_call(
    call_id: str,
    transcript: str,
    agent_type: str,
    classification: str | None,
    extracted_params: dict,
    ground_truth: dict | None = None,
    negotiation_rounds: list[dict] | None = None,
    transferred: bool = False,
) -> dict:
    """Run the full post-call audit and store results."""

    # Rule-based scores
    data_score = score_data_accuracy(extracted_params, ground_truth or extracted_params)
    task_score = score_task_completion(
        agent_type=agent_type,
        classification=classification,
        verified=extracted_params.get("mc_number") is not None,
        load_matched=extracted_params.get("load_id") is not None,
        appointment_booked="appointment" in str(extracted_params),
        status_updated="location" in str(extracted_params),
    )
    autonomy_score = score_autonomy(
        transferred=transferred,
        tool_calls=len(negotiation_rounds or []) + 3,
        rounds=len(negotiation_rounds or []),
    )

    # LLM-as-judge scores
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    judge_response = await llm.ainvoke([
        SystemMessage(content=JUDGE_PROMPT),
        HumanMessage(content=f"Agent type: {agent_type}\nTranscript:\n{transcript}"),
    ])

    try:
        judge_scores = json.loads(judge_response.content)
    except json.JSONDecodeError:
        judge_scores = {
            "negotiation_quality": 50.0,
            "communication": 50.0,
            "reasoning": "Could not parse judge response",
        }

    neg_score = float(judge_scores.get("negotiation_quality", 50))
    comm_score = float(judge_scores.get("communication", 50))

    # Weighted composite
    composite = (
        data_score * 0.25
        + task_score * 0.25
        + neg_score * 0.20
        + comm_score * 0.15
        + autonomy_score * 0.15
    )

    eval_result = {
        "id": str(uuid.uuid4()),
        "call_id": call_id,
        "data_accuracy": round(data_score, 1),
        "task_completion": round(task_score, 1),
        "negotiation_quality": round(neg_score, 1),
        "communication": round(comm_score, 1),
        "autonomy": round(autonomy_score, 1),
        "composite_score": round(composite, 1),
        "llm_reasoning": judge_scores.get("reasoning", ""),
    }

    # Store via API
    try:
        async with httpx.AsyncClient() as client:
            await client.patch(
                f"{config.api_base_url}/api/calls/{call_id}",
                json={
                    "eval_score": eval_result["composite_score"],
                    "eval_details": eval_result,
                },
            )
    except Exception:
        pass  # Non-critical — eval storage failure shouldn't break the flow

    return eval_result
