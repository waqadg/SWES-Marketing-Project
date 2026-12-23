# SWES AI-Based Marketing Management System
**Academic MVP — Project 3: LangGraph multi-agent system with human-in-the-loop**

SustainWise Eco Solutions (SWES) needs a controlled industrial waste and scrap marketing workflow. The project uses nine logical agents, a LangGraph supervisor, an explicit TypedDict state, persistent SQLite checkpoints, and human interrupts before each proposed critical action.

## What's working
- A green/white SWES-branded, 12-section Streamlit app.
- A synthetic 10-company dataset with editable assumptions and city/industry filters.
- Authorized CSV/XLSX import in Live mode (company, city and industry required; additional template fields supported).
- Industry-based waste research, evidence and confidence labels, lead scoring, transparent profitability estimates, English/Urdu introduction drafts.
- Four approval choices: Approve, Edit & Approve, Reject, Regenerate; simulated action, persistent reply interrupt, classification, meeting/follow-up approval.
- Local SQLite CRM, audit history, persistent thread checkpoints, duplicate company/city and recipient/action prevention, opt-out blocking, hazard-review restriction in Live mode, local calendar collision prevention, CSV and XLSX export.
- Optional OpenAI-compatible LLM draft rewriting; the supervisor and default non-LLM demo are deterministic, economical and reproducible.
- Actual automated backend and Streamlit UI tests.

## Windows setup (beginner)
1. Install Python 3.12 from https://www.python.org/downloads/ and select **Add Python to PATH** during installation.
2. Extract the project zip. Open the extracted `swes_marketing` folder in File Explorer.
3. Click the address bar, type `cmd`, and press Enter. Run:
```bat
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
4. Open http://localhost:8501 if your browser does not open automatically. No API key is needed.
5. Later, run the last two commands from the same folder to reopen. Do not delete `runtime/` if you want to recover saved workflows.

Linux/macOS:
```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Viva demo (3–5 minutes)
1. Select **Demo** mode, then **Client Discovery**. Filter Lahore or Textile, pick Demo Loom Textile Mill, and start the supervisor. All demo data are fictional.
2. In **Pending Human Approvals**, inspect the pitch. Confirm no simulated action existed before approval. Select Regenerate to see a revised draft, then Edit & Approve or Approve.
3. The graph pauses at Awaiting reply. Demonstrate restart recovery: stop Streamlit with Ctrl+C, relaunch with the same folder/data directory, see the same pending thread in Communication Center.
4. Choose the simulated interested reply. The communication agent classifies it and meeting agent proposes an unused local slot.
5. Approve the meeting in Pending Human Approvals; see its record in Meetings Calendar. This does not make a real booking.
6. Show CRM, qualification score, audit trail and actual graph diagram in Agent Control Center.
7. Run another demo lead, Reject its pitch, and demonstrate that no action is recorded. Try starting the same lead again to show duplicate protection.
8. Run automated tests: `python -m pytest -q`. Explain that demo external API cost is zero, not including hosting.

## Real-data mode and limits
Live mode can import authorized contacts, qualify leads and prepare drafts. It never autonomously searches the internet, scrapes LinkedIn, sends an email/WhatsApp message, attaches the profile, sends quotations, books a calendar event or makes a commitment. The approved-action LangChain tool creates a manual handoff record. Actual provider integrations, calendar availability, contact verification, automated follow-up scheduling and access control are future integration tasks. An operator must verify authorization and external delivery before taking action; do not treat an approved draft as sent. Any hazardous waste opportunity requires qualified review. No certifications, licenses or contractual claims are generated as facts.

The supplied SWES logo and company profile are included for private use. The PDF is ignored by Git; add it privately to assets if authorized. No credentials are bundled. Synthetic domain example.invalid is intentionally non-deliverable.

## Optional LLM
Copy `.env.example` to `.env`; configure OPENAI_API_KEY and model (or OpenAI-compatible endpoint). Check the optional LLM box only if desired and authorized to transmit the selected draft to the configured model provider. Default demo uses local templates and rule-based decisions. LLM draft calls are not required by default and have not been tested against a live key. Failures fall back to a clearly marked local template. Human review is mandatory; do not supply confidential information.

## Technical details
- core.py: TypedDict, nodes, supervisor routing, SqliteSaver, interrupts, Command resume, tool and CRM.
- app.py: Streamlit UI.
- company.py: company profile facts; no licensing claims.
- data/demo_leads.csv: synthetic dataset and import template.
- tests/: backend and UI automation; test_results.txt is actual execution output.
- docs/: architecture, actual graph, state/database schema, evaluation, and viva Q&A.
- runtime/checkpoints.db persists intermediate graph state by thread_id.
- runtime/crm.db maintains the lead and workflow index plus actions/meetings/opt-outs/audit log.

## Hosting and GitHub
Create a new repository and push these source files (prefer private if adding real records or confidential files; do not commit .env, runtime, secrets, or company PDF). Deploy app.py with requirements.txt on Streamlit-compatible hosting. For persistent online checkpoint recovery, mount the SWES_DATA_DIR on a persistent disk, not ephemeral storage. A separate authenticated environment and external connectors must be implemented before commercial use. This version is single-operator; do not publicly expose a live CRM without access control. A public synthetic-only demo is appropriate after deployment verification.
