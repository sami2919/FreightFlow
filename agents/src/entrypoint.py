"""LiveKit voice agent entrypoint — bridges voice to LangGraph."""
from __future__ import annotations

import logging
import uuid

from livekit import agents
from livekit.agents import AgentSession, Agent, function_tool, RunContext, JobContext
from livekit.plugins import openai as oai_plugin
from livekit.plugins import deepgram
from livekit.plugins import silero

from .config import config
from .tools.negotiate import evaluate_counteroffer as negotiate_engine, NegotiationResult

logger = logging.getLogger("freightflow")


class FreightFlowAgent(Agent):
    """Voice agent that wraps LangGraph for reasoning."""

    def __init__(self) -> None:
        super().__init__(
            instructions=self._load_prompt(),
        )
        self._state = {
            "call_id": str(uuid.uuid4()),
            "carrier_mc": None,
            "carrier_verified": False,
            "carrier_info": None,
            "matched_loads": [],
            "selected_load": None,
            "negotiation_rounds": [],
            "final_rate": None,
        }

    def _load_prompt(self) -> str:
        from pathlib import Path
        prompt_path = Path(__file__).parent / "prompts" / "sales.md"
        return prompt_path.read_text()

    @function_tool()
    async def verify_carrier(self, context: RunContext, mc_number: str) -> dict:
        """Verify a carrier's MC number via FMCSA."""
        from .tools.fmcsa import verify_mc
        result = await verify_mc.ainvoke({"mc_number": mc_number})
        self._state["carrier_mc"] = mc_number
        self._state["carrier_verified"] = result.get("eligible", False)
        self._state["carrier_info"] = result
        return result

    @function_tool()
    async def search_available_loads(
        self,
        context: RunContext,
        origin_state: str | None = None,
        destination_state: str | None = None,
        equipment_type: str | None = None,
    ) -> list[dict]:
        """Search for available loads matching carrier preferences."""
        from .tools.loads import search_loads
        result = await search_loads.ainvoke({
            "origin_state": origin_state,
            "destination_state": destination_state,
            "equipment_type": equipment_type,
        })
        self._state["matched_loads"] = result
        return result

    @function_tool()
    async def negotiate_rate(
        self,
        context: RunContext,
        loadboard_rate: float,
        counteroffer: float,
        round_num: int,
    ) -> dict:
        """Evaluate a carrier's rate counteroffer."""
        result: NegotiationResult = negotiate_engine(
            loadboard_rate=loadboard_rate,
            counteroffer=counteroffer,
            round_num=round_num,
            max_rounds=config.negotiation_max_rounds,
            ceiling_multiplier=config.negotiation_ceiling,
        )
        self._state["negotiation_rounds"].append({
            "round": round_num,
            "carrier_offer": counteroffer,
            "agent_response": result.rate,
            "action": result.action,
        })
        if result.action == "accept":
            self._state["final_rate"] = result.rate
        return {"action": result.action, "rate": result.rate, "message": result.message}

    @function_tool()
    async def book_carrier_load(
        self,
        context: RunContext,
        load_id: str,
        carrier_id: str,
        rate: float,
    ) -> dict:
        """Book a load for a carrier at the agreed rate."""
        from .tools.loads import book_load
        result = await book_load.ainvoke({
            "load_id": load_id,
            "carrier_id": carrier_id,
            "rate": rate,
        })
        self._state["selected_load"] = result
        return result

    @function_tool()
    async def lookup_freight_knowledge(self, context: RunContext, query: str) -> str:
        """Look up freight industry knowledge — rates, FMCSA rules, procedures."""
        from .tools.knowledge import get_freight_knowledge
        return get_freight_knowledge.invoke({"query": query})


async def entrypoint(ctx: JobContext) -> None:
    await ctx.connect()

    session = AgentSession(
        stt=deepgram.STT(model="nova-2"),
        llm=oai_plugin.LLM(model=config.voice.llm_model),
        tts=oai_plugin.TTS(model=config.voice.tts_model, voice=config.voice.tts_voice),
        vad=silero.VAD.load(),
    )

    agent = FreightFlowAgent()
    await session.start(room=ctx.room, agent=agent)


if __name__ == "__main__":
    agents.cli.run_app(
        agents.WorkerOptions(
            entrypoint_fnc=entrypoint,
            api_key=config.livekit_api_key,
            api_secret=config.livekit_api_secret,
            ws_url=config.livekit_url,
        )
    )
