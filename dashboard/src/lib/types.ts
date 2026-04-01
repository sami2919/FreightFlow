// Enums
export type LoadStatus = "posted" | "covered" | "in_transit" | "delivered" | "invoiced";
export type EquipmentType = "dry_van" | "flatbed" | "reefer" | "step_deck";
export type AgentType = "sales" | "scheduler" | "check_call";
export type CallDirection = "inbound" | "outbound";
export type CallStatus = "active" | "completed" | "failed" | "transferred";
export type Classification = "failed_verification" | "declined" | "booked" | "negotiation" | "transferred" | "dropped";
export type Sentiment = "positive" | "neutral" | "negative" | "frustrated";
export type EventType = "transcript_chunk" | "tool_call" | "agent_handoff" | "status_change";
export type Speaker = "agent" | "carrier" | "system";
export type AppointmentType = "pickup" | "delivery";
export type AppointmentStatus = "pending" | "confirmed" | "rescheduled" | "cancelled";

// Models
export interface Load {
  id: string;
  status: LoadStatus;
  origin_city: string;
  origin_state: string;
  origin_zip: string | null;
  destination_city: string;
  destination_state: string;
  destination_zip: string | null;
  pickup_datetime: string;
  delivery_datetime: string;
  equipment_type: EquipmentType;
  loadboard_rate: number;
  rate_per_mile: number;
  miles: number;
  weight: number | null;
  commodity_type: string | null;
  num_pieces: number | null;
  dimensions: string | null;
  notes: string | null;
  carrier_id: string | null;
  shipper_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface LoadDetail extends Load {
  calls: Call[];
  appointments: Appointment[];
}

export interface Carrier {
  id: string;
  mc_number: string;
  dot_number: string | null;
  company_name: string;
  contact_name: string | null;
  contact_phone: string | null;
  contact_email: string | null;
  equipment_types: string[];
  preferred_lanes: Array<{ origin: string; destination: string }>;
  safety_rating: string | null;
  insurance_expiry: string | null;
  payment_terms: string | null;
  verified: boolean;
  verified_at: string | null;
  created_at: string | null;
}

export interface Call {
  id: string;
  load_id: string | null;
  carrier_id: string | null;
  agent_type: AgentType;
  direction: CallDirection;
  status: CallStatus;
  classification: Classification | null;
  sentiment: Sentiment | null;
  sentiment_reason: string | null;
  transcript: string;
  extracted_params: Record<string, unknown>;
  negotiation_rounds: Array<Record<string, unknown>>;
  final_rate: number | null;
  handoff_payload: Record<string, unknown> | null;
  duration_seconds: number | null;
  eval_score: number | null;
  eval_details: Record<string, unknown> | null;
  created_at: string;
  completed_at: string | null;
}

export interface CallEvent {
  id: number;
  call_id: string;
  timestamp: string;
  event_type: EventType;
  speaker: Speaker | null;
  content: string;
  created_at: string | null;
}

export interface Appointment {
  id: string;
  load_id: string;
  facility_id: string;
  type: AppointmentType;
  scheduled_at: string;
  confirmation_number: string | null;
  status: AppointmentStatus;
  notes: string | null;
  created_at: string | null;
}

export interface Eval {
  id: string;
  call_id: string;
  data_accuracy: number;
  task_completion: number;
  negotiation_quality: number;
  communication: number;
  autonomy: number;
  composite_score: number;
  llm_reasoning: string | null;
  created_at: string | null;
}

export interface EvalAnalytics {
  total_evals: number;
  avg_composite_score: number;
  dimensions: {
    data_accuracy: number;
    task_completion: number;
    negotiation_quality: number;
    communication: number;
    autonomy: number;
  };
}

export interface HandoffPayload {
  call_id: string;
  summary: string;
  carrier: { name: string | null; mc_number: string | null };
  load: Record<string, unknown> | null;
  pricing: { final_rate: number | null; negotiation_rounds: number };
  sentiment: string | null;
  classification: string | null;
}
