# FreightFlow Architecture

Deep-dive into system design, data flow, and trade-offs.

---

## System Overview

FreightFlow is a three-subsystem platform: a FastAPI backend (source of truth), a LangGraph agent layer (reasoning + voice), and a Next.js dashboard (observability). All three are independently deployable containers connected via REST, WebSocket, and HTTP tool calls.

```
                    Browser (Next.js 15)
                        |           |
                   REST (TanStack)  WS (transcripts)
                        |           |
                 +------v-----------v------+
                 |      FastAPI Server     |
                 |  +---------+  +------+  |
                 |  | Routes  |  |  WS  |  |
                 |  | (9 grp) |  |broker|  |
                 |  +----+----+  +--+---+  |
                 |       |          |       |
                 |   aiosqlite      |       |
                 |       |          |       |
                 |  +----v----+     |       |
                 |  | SQLite  |     |       |
                 |  | 7 tables|     |       |
                 |  +---------+     |       |
                 +------------------+-------+
                        ^
                   HTTP tool calls
                        |
                 +------+------------------+
                 |  Agent Layer             |
                 |  +--------+  +--------+ |
                 |  |LangGraph| |LiveKit | |
                 |  |StateGraph| |Voice  | |
                 |  +----+----+ +---+----+ |
                 |       |          |       |
                 |  +----v----+ +---v----+ |
                 |  | Tools   | |Deepgram| |
                 |  | (8 fns) | |STT     | |
                 |  +---------+ +--------+ |
                 |  +--------+  +--------+ |
                 |  |ChromaDB|  |OpenAI  | |
                 |  | (RAG)  |  |TTS     | |
                 |  +--------+  +--------+ |
                 +-------------------------+
```

### Why three subsystems?

1. **Separation of concerns**: The API is a pure data layer. Agents are stateless reasoners. The dashboard is a read-heavy client. Each can scale independently.
2. **Pillar architecture**: The system separates "Build" (agent config and tools), "Bridge" (operations dashboard), and "Trust" (post-call auditor) into distinct subsystems. FreightFlow mirrors this with agents, dashboard, and eval.
3. **Operator workflow**: Operators configure AI workers and build integrations. Keeping tools, prompts, and model config in the agent layer (not the API) means they can iterate on agent behavior without touching the data layer.

---

## Data Flow: Anatomy of a Call

### Inbound carrier sales call

```
1. Carrier calls in (phone/WebRTC)
   |
2. LiveKit room created, FreightFlowAgent instantiated
   |  - Deepgram STT transcribes speech to text
   |  - Silero VAD detects end of turn
   |
3. GPT-4o processes transcript with sales prompt
   |
4. Agent calls tools via @function_tool decorators:
   |
   |-- verify_carrier(mc_number)
   |     POST /api/fmcsa/verify/{mc} --> FMCSA lookup
   |
   |-- search_available_loads(origin, dest, equipment)
   |     GET /api/loads?status=posted&equipment_type=flatbed
   |
   |-- lookup_freight_knowledge(query)
   |     ChromaDB similarity search --> top 3 chunks
   |
   |-- negotiate_rate(loadboard_rate, counteroffer, round)
   |     Deterministic engine (no API call)
   |
   |-- book_carrier_load(load_id, carrier_id, rate)
   |     PATCH /api/loads/{id} --> status=covered
   |
5. OpenAI TTS synthesizes agent response
   |
6. Transcript chunks broadcast via WebSocket
   |  POST /ws/transcripts --> ConnectionManager.broadcast()
   |
7. Call ends --> LangGraph classify node runs
   |  GPT-4o-mini extracts: classification, sentiment, params
   |
8. Post-call auditor scores the call
   |  Rule-based: data_accuracy, task_completion, autonomy
   |  LLM-judge: negotiation_quality, communication
   |  PATCH /api/calls/{id} with eval_score + eval_details
```

### Agent handoff flow

When a sales call results in a booking, the system hands off to scheduling:

```
Sales Agent (booked) --> generate_handoff(call_id)
                              |
                         GET /api/handoff/{call_id}
                              |
                         Structured payload:
                         - carrier name + MC
                         - load details + lane
                         - agreed rate
                         - negotiation round count
                         - sentiment
                              |
                         Scheduler Agent picks up
                         - books pickup appointment
                         - confirms with facility
```

The handoff is a structured JSON document, not a raw transcript dump. This ensures the receiving agent has clean, validated data rather than having to re-parse conversation.

---

## Agent Orchestration

### LangGraph StateGraph

```
                        START
                          |
                    route_entry()
                    /     |      \
                   v      v       v
               sales  scheduler  check_call
                   \      |      /
                    v     v     v
                      classify
                          |
                         END
```

**State**: A `FreightFlowState` TypedDict shared across all nodes. Contains the conversation messages, carrier info, matched loads, negotiation rounds, extracted params, and classification. Each node reads from state and returns a partial update dict -- LangGraph merges it immutably.

**Routing**: `route_entry()` reads `state["current_agent"]` to dispatch to the correct agent node. This is set at call initiation based on call type (inbound = sales, outbound = check_call, handoff = scheduler).

**Agent nodes**: Each node builds a `create_react_agent` from LangGraph's prebuilt module -- a ReAct loop with tool calling. The LLM (GPT-4o, temperature 0.3) reasons over the conversation and invokes tools as needed.

**Classify node**: Runs post-call on the full transcript. Uses GPT-4o-mini (cheaper, sufficient for extraction) to produce classification, sentiment, sentiment reason, and extracted parameters.

### Tool Architecture

Eight tools, all defined as `@tool` decorated async functions:

| Tool | Agent | Backend Call |
|------|-------|-------------|
| `verify_mc` | Sales | `GET /api/fmcsa/verify/{mc}` |
| `search_loads` | Sales | `GET /api/loads` (filtered) |
| `get_load` | Sales | `GET /api/loads/{id}` |
| `book_load` | Sales | `PATCH /api/loads/{id}` |
| `get_carrier_by_mc` | Sales | `GET /api/carriers?mc={mc}` |
| `create_carrier` | Sales | `POST /api/carriers` |
| `get_freight_knowledge` | All | ChromaDB query (no API) |
| `generate_handoff` | Sales | `GET /api/handoff/{call_id}` |

Plus three appointment tools for the scheduler and call-logging tools for the check call agent.

All tools that touch the database go through the API -- agents never access SQLite directly. This enforces validation, keeps a single source of truth, and means agents could run on a different machine from the API.

### LiveKit Voice Bridge

The `entrypoint.py` bridges LiveKit's voice SDK to the LangGraph reasoning:

```python
session = AgentSession(
    stt=deepgram.STT(model="nova-2"),
    llm=oai_plugin.LLM(model="gpt-4o"),
    tts=oai_plugin.TTS(model="tts-1", voice="alloy"),
    vad=silero.VAD.load(),
)
```

The `FreightFlowAgent` class extends LiveKit's `Agent` base class and declares tools as `@function_tool()` decorated methods. LiveKit handles the voice pipeline (STT -> LLM -> TTS), turn-taking (VAD), and WebRTC transport. The agent class provides the tools and system prompt.

This is a thin bridge by design -- the heavy orchestration logic lives in LangGraph (for the text/API path), while LiveKit handles the voice-specific concerns (latency, interruption, audio encoding).

---

## RAG Implementation

### Knowledge Base

Four domain documents in `agents/src/rag/documents/`:

| Document | Content | Why |
|----------|---------|-----|
| `fmcsa_rules.md` | FMCSA compliance, MC number requirements, insurance minimums | Agents need accurate regulatory answers |
| `rate_benchmarks.md` | Lane-specific rate ranges, seasonal adjustments, fuel surcharges | Grounds negotiation in market data |
| `carrier_vetting.md` | Safety rating criteria, insurance verification, authority checks | Sales agent vetting workflow |
| `warehouse_sops.md` | Dock scheduling, check-in procedures, appointment windows | Scheduler agent facility knowledge |

### Chunking Strategy

Markdown is split by `## ` headers using regex. Each section becomes one chunk with metadata (source file, section header). Chunks shorter than 50 characters are dropped (e.g., bare headers without content).

This is a simple but effective strategy for structured domain docs:
- Headers provide natural topic boundaries
- Metadata enables source attribution in agent responses
- Chunk size stays reasonable (typically 200-800 tokens per section)

**Trade-off**: Section-based chunking can produce uneven sizes. A production system would add recursive splitting for oversized sections and overlap for context continuity. For 4 documents, this is sufficient.

### Embedding and Retrieval

- **Model**: OpenAI `text-embedding-3-small` (1536 dimensions, $0.02/1M tokens)
- **Store**: ChromaDB with persistent storage (`data/chroma/`)
- **Query**: Top 3 chunks by cosine similarity
- **Ingestion**: One-time CLI command (`python -m src.rag.ingest`), idempotent (deletes existing before re-ingesting)

**Why text-embedding-3-small?** It is the most cost-effective OpenAI embedding model with strong retrieval performance. For a 4-document knowledge base, embedding quality matters less than for a large corpus -- the documents are dense and well-structured.

**Why ChromaDB?** Zero-infrastructure vector store that runs in-process. For a demo with <100 chunks, a full vector database (Pinecone, Weaviate) adds complexity without benefit. ChromaDB's persistent client stores to disk, survives restarts, and requires no server.

---

## Post-Call Auditor

The auditor implements a "Trust" layer: automated evaluation of every AI agent call.

### Scoring Dimensions

| Dimension | Method | Weight | What it Measures |
|-----------|--------|--------|-----------------|
| Data Accuracy | Rule-based | 25% | Extracted params match ground truth (field-by-field comparison) |
| Task Completion | Rule-based | 25% | Agent-specific checklist (verified? matched? booked? appointment?) |
| Negotiation Quality | LLM-judge | 20% | Rate held, benchmarks used, final rate reasonableness |
| Communication | LLM-judge | 15% | Professionalism, freight terminology, clarity, no hallucinations |
| Autonomy | Rule-based | 15% | Resolved without human handoff, reasonable tool call count |

### Design Rationale

**Rule-based for objective metrics**: Data accuracy and task completion have clear right/wrong answers. A carrier either got verified or not. A load either got booked or not. Rules are fast, deterministic, and debuggable.

**LLM-judge for subjective metrics**: Negotiation quality and communication require nuanced judgment. Did the agent sound professional? Was the rate reasonable for the market? GPT-4o-mini scores these with structured JSON output.

**Weighted composite**: The 25/25/20/15/15 weighting prioritizes data accuracy and task completion (the "did it work?" dimensions) over style points. Autonomy is weighted lowest because some calls legitimately need human handoff.

### Scoring Details

**Data accuracy** (`rubrics.py`): For each field in ground truth, check if the extracted value matches (case-insensitive string comparison). Score = matches / total * 100.

**Task completion** (`rubrics.py`): Per-agent checklist:
- Sales: verified (25), load matched (25), booked (50) or partial outcome (25)
- Scheduler: appointment booked (100) or started (25)
- Check call: status updated (100) or started (25)

**Autonomy** (`rubrics.py`): Starts at 100. Deduct 50 if transferred to human. Deduct 2 per tool call above 10 (excessive tool use suggests confusion).

---

## Database Schema

### 7 Tables

```
loads ──────── carriers
  |                |
  |                |
  +── calls ───────+
  |     |
  |     +── call_events
  |
  +── appointments ── facilities
  |
  +── evals (via calls)
```

**loads**: Core entity. Status enum tracks the load lifecycle: `posted -> covered -> in_transit -> delivered -> invoiced`. Equipment type constrainted to `dry_van | flatbed | reefer | step_deck`.

**carriers**: Identified by MC number (unique). Stores equipment types and preferred lanes as JSON arrays in TEXT columns. `verified` flag set by FMCSA verification.

**calls**: Links a load to a carrier through a conversation. Stores the full transcript, extracted parameters (JSON), negotiation rounds (JSON array), classification, sentiment, and eval score.

**call_events**: Append-only event log for each call. Types: `transcript_chunk`, `tool_call`, `agent_handoff`, `status_change`. Enables the communication timeline in the dashboard.

**appointments**: Links loads to facilities with scheduling. Status tracks `pending -> confirmed -> rescheduled -> cancelled`.

**facilities**: Warehouses with operating hours, dock count, and supported equipment types.

**evals**: One-to-one with calls. Stores the 5 dimension scores and composite, plus LLM reasoning text.

### Why SQLite?

- **Zero infrastructure** -- no database server to configure, connect to, or keep running
- **Single file** -- the entire database lives at `data/freightflow.db`, easy to inspect, back up, reset
- **Good enough for demo scale** -- 12 loads, 8 carriers, <100 calls. SQLite handles this without breaking a sweat
- **aiosqlite** -- async wrapper preserves the FastAPI async pattern

### Migration Path to PostgreSQL

The schema uses standard SQL (no SQLite-specific features except `datetime('now')`). To migrate:

1. Replace `aiosqlite` with `asyncpg` in `db/client.py`
2. Change `TEXT` primary keys to `UUID`
3. Replace `datetime('now')` with `NOW()` or `CURRENT_TIMESTAMP`
4. Replace JSON-in-TEXT columns with native `JSONB`
5. Add connection pooling (asyncpg's built-in pool or PgBouncer)
6. Add migrations (Alembic)

The Pydantic models, route handlers, and agent tools require zero changes -- they operate on dicts returned by the database client, not on raw SQL.

---

## Voice Pipeline

### Component Chain

```
Caller's mic
    |
    v
Deepgram STT (nova-2)      -- speech to text, streaming
    |
    v
Silero VAD                  -- end-of-turn detection
    |
    v
GPT-4o                     -- reasoning + tool calling
    |
    v
OpenAI TTS (tts-1, alloy)  -- text to speech
    |
    v
Caller's speaker
```

### Latency Budget

Voice AI has a ~1.5 second latency budget before conversations feel unnatural:

| Component | Typical Latency |
|-----------|----------------|
| STT (streaming) | 200-400ms |
| VAD (end-of-turn) | 300-500ms |
| LLM (first token) | 300-800ms |
| TTS (streaming) | 200-300ms |
| **Total** | **1.0-2.0s** |

The LiveKit agents SDK handles streaming at every stage -- STT streams partial transcripts, LLM streams tokens, TTS streams audio chunks. This pipelining means the caller hears the first syllable of the response before the LLM has finished generating.

### Pluggable Model Adapters

The `AgentConfig` dataclass centralizes all model choices:

```python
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
```

Swapping Deepgram for Whisper or GPT-4o for Claude requires changing config values, not code. This enables per-worker model optimization — different workers can use different models based on cost/latency/quality trade-offs.

---

## WebSocket Architecture

### Transcript Streaming

The API runs a `ConnectionManager` that maintains a list of active WebSocket connections. When a transcript chunk arrives (from an agent tool call or a LiveKit webhook), it is broadcast to all connected dashboard clients.

```
Agent ---> POST transcript chunk ---> ConnectionManager.broadcast()
                                          |
                                    +-----+-----+
                                    |     |     |
                                 client client client
                                 (dashboard tabs)
```

This is a fan-out pattern: one producer (the agent), many consumers (dashboard tabs). The manager handles disconnection cleanup -- if a `send_json` fails, the connection is removed from the active list.

**Production upgrade**: Replace the in-memory connection list with Redis Pub/Sub for multi-process support. Add per-call channels so clients only receive transcripts for the call they are viewing.

---

## What Would Change for Production

### Infrastructure

| Current | Production |
|---------|-----------|
| SQLite (single file) | PostgreSQL with connection pooling (asyncpg + PgBouncer) |
| In-memory WebSocket manager | Redis Pub/Sub for multi-process broadcast |
| Single Docker Compose | Kubernetes with autoscaling (GPU nodes for voice) |
| File-based ChromaDB | Managed vector store (Pinecone, pgvector) |
| In-process eval | Async eval queue (Celery/RQ) -- non-blocking post-call |

### Observability

- Structured logging (structlog) with correlation IDs per call
- Distributed tracing (OpenTelemetry) across API, agents, and voice
- Metrics dashboard (Grafana) for call volume, latency percentiles, eval score distribution
- Alert on eval composite score dropping below threshold

### Reliability

- Circuit breakers on FMCSA API calls (external dependency)
- Retry with exponential backoff on tool call failures
- Dead letter queue for failed eval writes
- Graceful degradation: if RAG is down, agent continues without knowledge base (logs a warning)

### Security

- JWT auth on all API endpoints (currently open)
- Rate limiting on public-facing routes
- Carrier phone number verification (not just MC number)
- Transcript PII redaction before storage
- TLS on all internal service communication

### Scale

- Horizontal API scaling behind a load balancer
- Agent workers as Kubernetes pods with queue-based dispatch
- GPU node pool for voice processing (STT/TTS)
- Database read replicas for dashboard queries
- CDN for dashboard static assets
