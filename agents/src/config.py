from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class VoiceConfig:
    stt_provider: str = "deepgram"
    stt_model: str = "nova-2"
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o"
    tts_provider: str = "openai"
    tts_model: str = "tts-1"
    tts_voice: str = "alloy"
    vad_provider: str = "silero"


@dataclass(frozen=True)
class AgentConfig:
    api_base_url: str = "http://localhost:8000"
    openai_api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    deepgram_api_key: str = field(default_factory=lambda: os.getenv("DEEPGRAM_API_KEY", ""))
    livekit_url: str = field(default_factory=lambda: os.getenv("LIVEKIT_URL", "ws://localhost:7880"))
    livekit_api_key: str = field(default_factory=lambda: os.getenv("LIVEKIT_API_KEY", "devkey"))
    livekit_api_secret: str = field(default_factory=lambda: os.getenv("LIVEKIT_API_SECRET", "devsecret"))
    voice: VoiceConfig = field(default_factory=VoiceConfig)
    negotiation_ceiling: float = 1.25
    negotiation_max_rounds: int = 3


config = AgentConfig()
