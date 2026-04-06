# FreightFlow

**Multi-agent voice AI platform for freight carrier operations — three specialized agents handle inbound sales calls, appointment scheduling, and check calls autonomously, with a real-time operations dashboard for observability.**

![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue) ![Next.js 15](https://img.shields.io/badge/Next.js-15-black) ![Tests 34 passing](https://img.shields.io/badge/tests-34%20passing-brightgreen) ![Docker](https://img.shields.io/badge/docker-compose-blue)

---

## The Problem

Freight brokerages handle thousands of carrier phone calls daily — inbound sales, appointment coordination, and check calls for in-transit loads. Each call follows a predictable workflow (verify carrier → match load → negotiate rate → book → schedule pickup), but the industry still relies on human dispatchers for every interaction.

The pain points compound:

- **33% of inbound carrier interest on posted lanes is missed** because dispatchers can't answer every call, and carriers move on to the next broker.
- **Rate negotiation is inconsistent.** Without guardrails, dispatchers either leave money on the table or lose carriers by being too aggressive. There's no systematic approach to floor/ceiling pricing.
- **Check calls are tedious but critical.** Missing a delay on an in-transit load cascades into missed appointments, detention fees, and angry shippers. But calling every carrier for a status update is pure operational overhead.
- **No post-call quality assurance.** Calls happen, outcomes get logged (maybe), but nobody systematically evaluates whether the agent was accurate, efficient, or professional.

**FreightFlow solves all four problems with three AI voice agents that coordinate through a shared backend, with every call scored by a 5-dimension post-call auditor.**

---

## What This Delivers

### Load Board — Real-Time Freight Operations Dashboard

A data-dense operations view showing all active loads across major freight corridors. Sortable by rate, RPM, miles, status, and pickup date. Click any row to drill into the full communication timeline.

![Load Board](docs/screenshots/01-load-board.png)

**12 seeded loads** across realistic corridors (Chicago→Dallas, Atlanta→Miami, LA→Phoenix, etc.) with accurate rates, weights, equipment types, and commodity descriptions. Statuses: posted, covered, in transit, delivered.

---

### Call Log — AI Agent Call History with Expandable Details

Every AI agent call logged with classification (booked, declined, failed verification, transferred), sentiment analysis, negotiation rate, duration, and eval score. Click any row to expand: full transcript, negotiation round visualization, and extracted parameters.

![Call Log](docs/screenshots/02-call-log.png)

**Key metrics at a glance:**
| Metric | Value |
|--------|-------|
| Total Calls | 6 (seeded) |
| Booking Rate | 50% |
| Avg Duration | 2m 47s |
| Avg Eval Score | 84.5 |

---

### Analytics — Agent Performance Intelligence

Composite eval scores on a radar chart across 5 dimensions, sentiment distribution bar chart, booking rate, and aggregate metrics. Every call is scored — not sampled.

![Analytics](docs/screenshots/03-analytics.png)

**Eval dimensions:**
- Data Accuracy — did extracted params match what the carrier actually said?
- Task Completion — did the agent achieve the goal? (verify → match → negotiate → book)
- Negotiation Quality — did the agent hold the rate floor? Was the final rate reasonable?
- Communication — professional tone, correct freight terminology, no hallucinated details
- Autonomy — resolved without human transfer? Efficient tool usage?

---

### Three Specialized Voice Agents — LangGraph Orchestration

Each agent is a node in a LangGraph StateGraph with shared state, conditional routing, and tool calling via `create_react_agent`. The graph handles the full lifecycle: carrier calls in → verified → matched → negotiated → booked → appointment scheduled → check called → classified → evaluated.

```
┌─────────────────────────────────────────────────────────────────┐
│                    LangGraph StateGraph                          │
│                                                                  │
│  ┌──────────────┐    Command     ┌───────────────┐              │
│  │ Sales Agent  │───────────────▶│  Scheduler    │              │
│  │              │                │    Agent      │              │
│  │ • verify MC  │                │ • check slots │              │
│  │ • search loads│               │ • book appt   │              │
│  │ • negotiate  │                └───────┬───────┘              │
│  │ • book load  │                        │                      │
│  └──────┬───────┘                        │                      │
│         │                                │                      │
│  ┌──────┴───────┐                        │                      │
│  │ Check Call   │  (scheduled, outbound) │                      │
│  │   Agent      │                        │                      │
│  │ • get status │                        │                      │
│  │ • update ETA │                        │                      │
│  └──────┬───────┘                        │                      │
│         │                                │                      │
│         ▼                                ▼                      │
│  ┌──────────────────────────────────────────────┐              │
│  │  Classify Node (GPT-4o-mini)                  │              │
│  │  → classification, sentiment, extracted_params │              │
│  └──────────────────────┬───────────────────────┘              │
│                         │                                       │
│                         ▼                                       │
│  ┌──────────────────────────────────────────────┐              │
│  │  Post-Call Auditor (LLM-judge + rules)        │              │
│  │  → 5-dimension score, composite, reasoning    │              │
│  └───────────────────────────────────────────────┘              │
└─────────────────────────────────────────────────────────────────┘
```

**Carrier Sales Agent** — Handles inbound calls. Verifies MC number via FMCSA, matches available loads by equipment/lane, negotiates rates using a deterministic engine (ceiling multiplier, midpoint counters, max 3 rounds), and books the load.

**Appointment Scheduler** — Receives handoff after booking. Checks facility dock availability, proposes time slots, books pickup/delivery appointments, confirms with carrier.

**Check Call Agent** — Outbound calls to carriers on in-transit loads. Gets current location, ETA, flags delays (2+ hours), escalates exceptions.

---

### Deterministic Negotiation Engine — Rules, Not Vibes

Rate negotiation involves real money. The engine uses configurable guardrails — no LLM involved in pricing decisions:

```
Ceiling = loadboard_rate × 1.25  (configurable)
Max rounds = 3

Round logic:
  if counteroffer ≤ loadboard_rate → accept
  if counteroffer ≤ ceiling → counter at midpoint
  if final round + within ceiling → accept
  if counteroffer > ceiling → best-and-final at ceiling
  if rejected after best-and-final → decline
```

The LLM handles conversation flow and natural language. The engine handles the math. **8 test cases cover every branch** — accept, counter, best-and-final, decline, custom ceiling.

---

### RAG Knowledge Base — Domain Intelligence

Four domain documents chunked by section headers and embedded into ChromaDB (`text-embedding-3-small`):

| Document | Content |
|----------|---------|
| FMCSA Rules | Hours of service, authority types, insurance minimums, OOS criteria |
| Rate Benchmarks | 2025-2026 rates by lane and equipment (Chicago→Dallas dry van: $2.10-$2.60/mi) |
| Carrier Vetting | Insurance verification, BASIC score thresholds, red flags, preferred indicators |
| Warehouse SOPs | Appointment windows, dock requirements, detention/demurrage, documentation |

Agents query the knowledge base via the `lookup_freight_knowledge` tool during calls — grounding negotiation in market reality and answering carrier questions about compliance or procedures.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  Dashboard (Next.js 15 + shadcn/ui + TanStack)               │
│  Load Board │ Call Log │ Load Detail │ Analytics              │
│  VoiceConnect (LiveKit WebRTC in-browser)                     │
└────────┬──────────────────────────┬──────────────────────────┘
         │ REST (TanStack Query)     │ WebSocket (transcripts)
         ▼                          ▼
┌──────────────────────────────────────────────────────────────┐
│  API (Python 3.12 + FastAPI)                                  │
│  /loads  /carriers  /calls  /appointments  /evals             │
│  /fmcsa/verify  /handoff  WebSocket broadcast                 │
└────────┬──────────────────────────┬──────────────────────────┘
         │ aiosqlite                 │ HTTP tool calls
         ▼                          │
┌────────────────┐    ┌─────────────┴──────────────────────────┐
│  SQLite        │    │  Agent Orchestration (LangGraph)        │
│  7 tables      │    │  Sales → Scheduler → Classify → Eval   │
│  12 loads      │    │  13 tools, 4 RAG docs, 3 prompts       │
│  8 carriers    │    └────────────────┬───────────────────────┘
│  6 calls       │                     │
│  4 evals       │    ┌────────────────┴───────────────────────┐
└────────────────┘    │  Voice Layer                            │
                      │  LiveKit + Deepgram STT + OpenAI TTS   │
                      └────────────────────────────────────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| API | Python 3.12, FastAPI, aiosqlite, Pydantic v2 |
| Agents | LangGraph StateGraph, langchain-openai, ChromaDB (RAG) |
| Voice | LiveKit agents SDK, Deepgram STT (nova-2), OpenAI TTS, Silero VAD |
| LLM | GPT-4o (reasoning), GPT-4o-mini (eval/classify) |
| Frontend | Next.js 15, React 19, shadcn/ui, TanStack Query + Table, Recharts |
| Deployment | Docker Compose |

---

## Get Running in 2 Minutes

### Prerequisites

- Python 3.12+
- Node.js 20+
- pnpm

### Option 1: Docker (recommended)

```bash
git clone https://github.com/sami2919/FreightFlow.git
cd FreightFlow
cp .env.example .env
# Add your OPENAI_API_KEY and DEEPGRAM_API_KEY to .env
docker compose up --build
```

Dashboard at `http://localhost:3000`, API at `http://localhost:8000`.

### Option 2: Local development

```bash
# API (terminal 1)
cd api && uv run uvicorn src.main:app --reload --port 8000

# Dashboard (terminal 2)
cd dashboard && pnpm install && pnpm dev

# Agents — text mode (terminal 3)
cd agents && uv run python -m src.rag.ingest   # One-time: ingest RAG docs
cd agents && uv run python -m src.cli sales    # Interactive CLI

# Agents — voice mode (requires LiveKit server)
cd agents && uv run python -m src.entrypoint
```

---

## Project Structure

```
FreightFlow/
├── api/                            # FastAPI backend
│   ├── src/
│   │   ├── main.py                 # App entrypoint, CORS, lifespan
│   │   ├── db/
│   │   │   ├── schema.sql          # 7 tables
│   │   │   └── seed.sql            # 12 loads, 8 carriers, 5 facilities, 6 calls
│   │   ├── models/freight.py       # Pydantic models + enums
│   │   ├── routes/                 # loads, carriers, calls, appointments,
│   │   │                           # evals, fmcsa, handoff
│   │   └── ws/transcripts.py       # WebSocket broadcast
│   └── tests/                      # 18 tests
├── agents/                         # LangGraph + LiveKit voice
│   ├── src/
│   │   ├── state.py                # FreightFlowState TypedDict
│   │   ├── graph.py                # StateGraph: nodes, edges, routing
│   │   ├── config.py               # Pluggable model adapters
│   │   ├── entrypoint.py           # LiveKit voice bridge
│   │   ├── cli.py                  # Text-mode testing
│   │   ├── nodes/                  # sales, scheduler, check_call, classify
│   │   ├── tools/                  # negotiate, fmcsa, loads, carriers,
│   │   │                           # appointments, calls, handoff, knowledge
│   │   ├── rag/                    # ChromaDB retriever + 4 domain docs
│   │   └── eval/                   # Post-call auditor + scoring rubrics
│   └── tests/                      # 16 tests
├── dashboard/                      # Next.js 15 frontend
│   └── src/
│       ├── app/                    # 4 pages: loads, calls, load detail, analytics
│       ├── components/             # 14 components: LoadBoard, CallLog, Timeline,
│       │                           # LiveTranscript, EvalRadar, VoiceConnect, etc.
│       └── lib/                    # api.ts, queries.ts, ws.ts, types.ts
├── docker-compose.yml
└── docs/
    └── architecture.md             # Deep-dive system design
```

## Design Decisions

**Why LangGraph over raw LangChain agents?** LangGraph's StateGraph gives explicit control over agent routing, shared state across nodes, and deterministic edges. When business logic (rate negotiation, FMCSA verification) must be rules-based, not left to LLM discretion, the graph structure makes the boundary between deterministic and probabilistic logic clear and auditable.

**Why FastAPI instead of Node.js?** The agents are Python (LangGraph, LiveKit SDK, ChromaDB). A Python API means a single language for the entire backend, simpler deployment, and native Pydantic model sharing between API and agents.

**Why SQLite?** Zero infrastructure overhead for development and demos. The migration path to PostgreSQL requires only swapping `aiosqlite` for `asyncpg` and adjusting SQL syntax — the Pydantic models and route logic stay the same.

**Why deterministic negotiation?** Rate negotiation involves contractual commitment. The engine uses ceiling multipliers, midpoint counters, and round limits — no LLM involved. The LLM handles conversation flow; the engine handles the math.

**Why 5-dimension eval instead of a single sentiment label?** A sentiment label tells you how the carrier felt. The auditor tells you whether the agent was accurate, completed its task, negotiated well, communicated professionally, and resolved autonomously. Each dimension uses the right tool — rules for measurable outcomes, LLM-as-judge for qualitative assessment.

---

## Testing

```bash
# API tests (18 passing)
cd api && uv run pytest -v

# Agent tests — negotiation engine + auditor (16 passing)
cd agents && uv run pytest -v

# Dashboard build + type check
cd dashboard && pnpm build
```
