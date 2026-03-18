CREATE TABLE IF NOT EXISTS loads (
    id TEXT PRIMARY KEY,
    status TEXT NOT NULL DEFAULT 'posted' CHECK(status IN ('posted', 'covered', 'in_transit', 'delivered', 'invoiced')),
    origin_city TEXT NOT NULL,
    origin_state TEXT NOT NULL,
    origin_zip TEXT,
    destination_city TEXT NOT NULL,
    destination_state TEXT NOT NULL,
    destination_zip TEXT,
    pickup_datetime TEXT NOT NULL,
    delivery_datetime TEXT NOT NULL,
    equipment_type TEXT NOT NULL CHECK(equipment_type IN ('dry_van', 'flatbed', 'reefer', 'step_deck')),
    loadboard_rate REAL NOT NULL,
    rate_per_mile REAL NOT NULL,
    miles INTEGER NOT NULL,
    weight INTEGER,
    commodity_type TEXT,
    num_pieces INTEGER,
    dimensions TEXT,
    notes TEXT,
    carrier_id TEXT REFERENCES carriers(id),
    shipper_id TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS carriers (
    id TEXT PRIMARY KEY,
    mc_number TEXT UNIQUE NOT NULL,
    dot_number TEXT,
    company_name TEXT NOT NULL,
    contact_name TEXT,
    contact_phone TEXT,
    contact_email TEXT,
    equipment_types TEXT NOT NULL DEFAULT '[]',
    preferred_lanes TEXT NOT NULL DEFAULT '[]',
    safety_rating TEXT CHECK(safety_rating IN ('Satisfactory', 'Conditional', 'Unsatisfactory')),
    insurance_expiry TEXT,
    payment_terms TEXT DEFAULT 'Net 30',
    verified INTEGER NOT NULL DEFAULT 0,
    verified_at TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS facilities (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    state TEXT NOT NULL,
    zip TEXT,
    open_time TEXT NOT NULL DEFAULT '06:00',
    close_time TEXT NOT NULL DEFAULT '18:00',
    dock_count INTEGER NOT NULL DEFAULT 4,
    equipment_types TEXT NOT NULL DEFAULT '[]',
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS calls (
    id TEXT PRIMARY KEY,
    load_id TEXT REFERENCES loads(id),
    carrier_id TEXT REFERENCES carriers(id),
    agent_type TEXT NOT NULL CHECK(agent_type IN ('sales', 'scheduler', 'check_call')),
    direction TEXT NOT NULL CHECK(direction IN ('inbound', 'outbound')),
    status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active', 'completed', 'failed', 'transferred')),
    classification TEXT CHECK(classification IN ('failed_verification', 'declined', 'booked', 'negotiation', 'transferred', 'dropped')),
    sentiment TEXT CHECK(sentiment IN ('positive', 'neutral', 'negative', 'frustrated')),
    sentiment_reason TEXT,
    transcript TEXT DEFAULT '',
    extracted_params TEXT DEFAULT '{}',
    negotiation_rounds TEXT DEFAULT '[]',
    final_rate REAL,
    handoff_payload TEXT,
    duration_seconds INTEGER,
    eval_score REAL,
    eval_details TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    completed_at TEXT
);

CREATE TABLE IF NOT EXISTS call_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    call_id TEXT NOT NULL REFERENCES calls(id),
    timestamp TEXT NOT NULL DEFAULT (datetime('now')),
    event_type TEXT NOT NULL CHECK(event_type IN ('transcript_chunk', 'tool_call', 'agent_handoff', 'status_change')),
    speaker TEXT CHECK(speaker IN ('agent', 'carrier', 'system')),
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS appointments (
    id TEXT PRIMARY KEY,
    load_id TEXT NOT NULL REFERENCES loads(id),
    facility_id TEXT NOT NULL REFERENCES facilities(id),
    type TEXT NOT NULL CHECK(type IN ('pickup', 'delivery')),
    scheduled_at TEXT NOT NULL,
    confirmation_number TEXT,
    status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'confirmed', 'rescheduled', 'cancelled')),
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS evals (
    id TEXT PRIMARY KEY,
    call_id TEXT UNIQUE NOT NULL REFERENCES calls(id),
    data_accuracy REAL NOT NULL,
    task_completion REAL NOT NULL,
    negotiation_quality REAL NOT NULL,
    communication REAL NOT NULL,
    autonomy REAL NOT NULL,
    composite_score REAL NOT NULL,
    llm_reasoning TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
