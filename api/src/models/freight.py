from __future__ import annotations

import json
from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class LoadStatus(str, Enum):
    POSTED = "posted"
    COVERED = "covered"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    INVOICED = "invoiced"


class EquipmentType(str, Enum):
    DRY_VAN = "dry_van"
    FLATBED = "flatbed"
    REEFER = "reefer"
    STEP_DECK = "step_deck"


class AgentType(str, Enum):
    SALES = "sales"
    SCHEDULER = "scheduler"
    CHECK_CALL = "check_call"


class CallDirection(str, Enum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"


class CallStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    FAILED = "failed"
    TRANSFERRED = "transferred"


class Classification(str, Enum):
    FAILED_VERIFICATION = "failed_verification"
    DECLINED = "declined"
    BOOKED = "booked"
    NEGOTIATION = "negotiation"
    TRANSFERRED = "transferred"
    DROPPED = "dropped"


class Sentiment(str, Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    FRUSTRATED = "frustrated"


class EventType(str, Enum):
    TRANSCRIPT_CHUNK = "transcript_chunk"
    TOOL_CALL = "tool_call"
    AGENT_HANDOFF = "agent_handoff"
    STATUS_CHANGE = "status_change"


class Speaker(str, Enum):
    AGENT = "agent"
    CARRIER = "carrier"
    SYSTEM = "system"


class AppointmentType(str, Enum):
    PICKUP = "pickup"
    DELIVERY = "delivery"


class AppointmentStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    RESCHEDULED = "rescheduled"
    CANCELLED = "cancelled"


# --- Response Models ---


class Load(BaseModel):
    id: str
    status: LoadStatus
    origin_city: str
    origin_state: str
    origin_zip: str | None = None
    destination_city: str
    destination_state: str
    destination_zip: str | None = None
    pickup_datetime: str
    delivery_datetime: str
    equipment_type: EquipmentType
    loadboard_rate: float
    rate_per_mile: float
    miles: int
    weight: int | None = None
    commodity_type: str | None = None
    num_pieces: int | None = None
    dimensions: str | None = None
    notes: str | None = None
    carrier_id: str | None = None
    shipper_id: str | None = None
    created_at: str
    updated_at: str


class Carrier(BaseModel):
    id: str
    mc_number: str
    dot_number: str | None = None
    company_name: str
    contact_name: str | None = None
    contact_phone: str | None = None
    contact_email: str | None = None
    equipment_types: list[str] = Field(default_factory=list)
    preferred_lanes: list[dict[str, str]] = Field(default_factory=list)
    safety_rating: str | None = None
    insurance_expiry: str | None = None
    payment_terms: str | None = None
    verified: bool = False
    verified_at: str | None = None
    created_at: str | None = None

    @field_validator("equipment_types", "preferred_lanes", mode="before")
    @classmethod
    def parse_json_field(cls, v: Any) -> Any:
        if isinstance(v, str):
            return json.loads(v)
        return v


class Call(BaseModel):
    id: str
    load_id: str | None = None
    carrier_id: str | None = None
    agent_type: AgentType
    direction: CallDirection
    status: CallStatus
    classification: Classification | None = None
    sentiment: Sentiment | None = None
    sentiment_reason: str | None = None
    transcript: str = ""
    extracted_params: dict[str, Any] = Field(default_factory=dict)
    negotiation_rounds: list[dict[str, Any]] = Field(default_factory=list)
    final_rate: float | None = None
    handoff_payload: dict[str, Any] | None = None
    duration_seconds: int | None = None
    eval_score: float | None = None
    eval_details: dict[str, Any] | None = None
    created_at: str
    completed_at: str | None = None

    @field_validator("extracted_params", "negotiation_rounds", "handoff_payload", "eval_details", mode="before")
    @classmethod
    def parse_json_field(cls, v: Any) -> Any:
        if isinstance(v, str):
            return json.loads(v)
        return v


class CallEvent(BaseModel):
    id: int
    call_id: str
    timestamp: str
    event_type: EventType
    speaker: Speaker | None = None
    content: str
    created_at: str | None = None


class Appointment(BaseModel):
    id: str
    load_id: str
    facility_id: str
    type: AppointmentType
    scheduled_at: str
    confirmation_number: str | None = None
    status: AppointmentStatus
    notes: str | None = None
    created_at: str | None = None


class Eval(BaseModel):
    id: str
    call_id: str
    data_accuracy: float
    task_completion: float
    negotiation_quality: float
    communication: float
    autonomy: float
    composite_score: float
    llm_reasoning: str | None = None
    created_at: str | None = None


class Facility(BaseModel):
    id: str
    name: str
    city: str
    state: str
    zip: str | None = None
    open_time: str = "06:00"
    close_time: str = "18:00"
    dock_count: int = 4
    equipment_types: list[str] = Field(default_factory=list)
    notes: str | None = None


# --- Request Models ---


class LoadUpdate(BaseModel):
    status: LoadStatus | None = None
    carrier_id: str | None = None
    final_rate: float | None = None


class CallCreate(BaseModel):
    agent_type: AgentType
    direction: CallDirection
    load_id: str | None = None
    carrier_id: str | None = None


class CallUpdate(BaseModel):
    status: CallStatus | None = None
    classification: Classification | None = None
    sentiment: Sentiment | None = None
    sentiment_reason: str | None = None
    transcript: str | None = None
    extracted_params: dict[str, Any] | None = None
    negotiation_rounds: list[dict[str, Any]] | None = None
    final_rate: float | None = None
    handoff_payload: dict[str, Any] | None = None
    duration_seconds: int | None = None
    eval_score: float | None = None
    eval_details: dict[str, Any] | None = None
    completed_at: str | None = None


class CallEventCreate(BaseModel):
    event_type: EventType
    speaker: Speaker | None = None
    content: str


class AppointmentCreate(BaseModel):
    load_id: str
    facility_id: str
    type: AppointmentType
    scheduled_at: str
    notes: str | None = None


class AppointmentUpdate(BaseModel):
    scheduled_at: str | None = None
    status: AppointmentStatus | None = None
    confirmation_number: str | None = None
    notes: str | None = None


class CarrierCreate(BaseModel):
    mc_number: str
    dot_number: str | None = None
    company_name: str
    contact_name: str | None = None
    contact_phone: str | None = None
    contact_email: str | None = None
    equipment_types: list[str] = Field(default_factory=list)
    preferred_lanes: list[dict[str, str]] = Field(default_factory=list)
    safety_rating: str | None = None
    insurance_expiry: str | None = None
    payment_terms: str = "Net 30"
