# System architecture

```mermaid
flowchart TB
    UI[Streamlit dashboard] --> SUP[LangGraph supervisor]
    CSV[Demo dataset / authorized CSV-XLSX] --> SUP
    SUP --> D[Discovery]
    SUP --> R[Waste research]
    SUP --> C[Decision-maker]
    SUP --> Q[Qualification]
    SUP --> O[Outreach]
    SUP --> CM[Client communication]
    SUP --> M[Meeting scheduling]
    SUP --> CRM[CRM agent]
    O -. optional .-> API[Configured LLM]
    O --> HITL{Human approval interrupt}
    M --> HITL
    HITL -->|Approved / edited| TOOL[Approved action tool]
    HITL -->|Regenerate| SUP
    HITL -->|Reject| CRM
    TOOL -->|Simulated / manual handoff| CRM
    SUP <--> CP[(SQLite checkpoints)]
    CRM <--> DB[(SQLite CRM and audit)]
    UI <--> DB
```

The actual compiled state graph uses a central supervisor with conditional edges and individual worker nodes that return to it. The approval node invokes interrupt() and the app resumes the same thread via Command(resume=...). No external action is executed before approval. In this MVP, the tool records a simulated or manually approved action, not a real send.

## State schema (MarketingState TypedDict)
| Field | Purpose |
|---|---|
| thread_id, mode, stage | durable identity, simulation vs live import, current step |
| input, lead | source record and normalized lead data |
| research, contact | hypotheses, evidence, source URL, contact readiness and hazard flag |
| financials, qualification | editable numeric assumptions, score, component weights, estimated margin |
| language, llm, approved_profile | configured outreach options |
| draft, decision, revision | proposed action, reviewer choice, regeneration count |
| action_result, reply, classification, meeting | approved local action, client response, inferred intent and slot |
| trace, outcome, started_at | agent history, outcome and initial epoch time |

## SQLite schema
CRM database: workflows (thread_id PK, lead identity, mode, status, created/updated/elapsed); leads (id PK, company/city/industry, score, priority, mode, status, JSON state); actions (id PK, thread, kind, recipient, body JSON, status; unique mode/recipient/kind); meetings (id PK, thread, mode, slot, agenda, status; unique mode/slot); optouts (mode/email key); audit (deterministic event key, thread, event, detail, timestamp). The LangGraph SqliteSaver manages its own checkpoints database and serialization tables. Mode is part of lead identity.

## Score
Industry fit 25, provided waste evidence 15, contact readiness 15, recurrence 15, distance 10, margin 20. Unknowns receive no corresponding evidence points. High ≥75, Medium ≥45, otherwise Low. Scores and margin are indicative, not verified sales forecasts. Hazard review is independent of score.
