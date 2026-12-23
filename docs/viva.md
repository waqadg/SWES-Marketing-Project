# Viva quick answers
1. **Why LangGraph?** Graph-based orchestration allows explicit branching, durable state and pauses.
2. **Why a supervisor?** A central node examines workflow state, routes to the required worker and selects different next steps based on results and approval.
3. **How many agents?** Nine logical agents including supervisor; approval and tool nodes are additional orchestration nodes, not autonomous agents.
4. **What is a TypedDict state?** Named fields for lead, research, contacts, score, draft, approval, reply, and trace. It is passed from node to node.
5. **What does HITL mean?** A manager reviews an action at an actual LangGraph interrupt; approval, edited approval, rejection or regeneration determines the next branch.
6. **What is a thread ID?** A unique workflow key for a saved checkpoint, used to resume the same run.
7. **What happens if the app closes?** SQLite persists checkpoints; reopen the same database and load the thread. Tests include resuming across separate Python processes.
8. **Why not send actual emails in the demo?** Safety, economics, privacy and reproducibility; the tool records a simulated action only.
9. **How is a lead scored?** Evidence-weighted 0–100 scoring with explicit weights. Unknown inputs are not claimed as facts.
10. **How is client data verified?** Demo records are synthetic; live imports are operator-authorized and not independently verified. Industry waste categories are hypotheses.
11. **How does meeting scheduling work?** The meeting agent proposes the next unoccupied weekday slot in the local CRM. A second approval creates a simulated or proposed record, not an external booking.
12. **How are duplicates prevented?** A company/city/mode key, a unique recipient/action constraint, idempotent action IDs and opt-out records.
13. **Why is an LLM optional?** The workflow needs deterministic, reproducible demo behavior with no paid API; an optional configured LLM rewrites drafts. The local supervisor uses explicit rules.
14. **How do you calculate profit?** Revenue minus purchase, transport, handling and processing costs. Missing inputs return unknown; zero revenue has undefined margin.
15. **What are future improvements?** Authorized search/email/calendar integrations, independent verification, robust real-world classification evaluation, secure multi-user access and persistent online hosting.
