# AI-First HCP CRM — Log Interaction Module

An AI-first CRM module for pharma field reps to log Healthcare Professional (HCP)
interactions via a **structured form** or a **conversational chat interface**, powered by
a **LangGraph** agent running on **Groq** LLMs (`gemma2-9b-it` for fast extraction/routing,
`llama-3.3-70b-versatile` for reasoning-heavy suggestions).

## Stack
- Frontend: React + Redux Toolkit, Google Inter font
- Backend: FastAPI (Python)
- AI Agent: LangGraph + LangChain, Groq-hosted LLMs
- Database: PostgreSQL (works with MySQL with minor connector changes)

## Project Structure
```
hcp-crm/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app entrypoint
│   │   ├── api/                    # REST routers: interactions, hcps, chat
│   │   ├── agent/
│   │   │   ├── graph.py            # LangGraph StateGraph definition
│   │   │   ├── llm.py              # Groq LLM wrappers (fast + smart)
│   │   │   └── tools/tools.py      # The 6 LangGraph tools
│   │   ├── services/               # Shared business logic (used by REST + tools)
│   │   ├── models/                 # SQLAlchemy ORM models
│   │   ├── schemas/                # Pydantic request/response schemas
│   │   └── db/                     # DB session + table init
│   ├── requirements.txt
│   ├── .env.example
│   └── seed.sql
└── frontend/
    ├── src/
    │   ├── components/LogInteractionScreen/
    │   │   ├── FormTab/            # Structured form UI
    │   │   └── ChatTab/            # Conversational UI
    │   ├── redux/                  # store + slices (interactions, chat, ui)
    │   ├── api/client.js           # axios client
    │   └── main.jsx / App.jsx
    └── package.json
```

## The LangGraph Agent

The agent (`backend/app/agent/graph.py`) is a single `StateGraph` with two nodes:
`agent` (calls the LLM with tool bindings) and `tools` (executes whichever tool the LLM
requested). It loops between them until the LLM responds without requesting a tool call.
Conversation state is preserved per `session_id` using LangGraph's `MemorySaver` checkpointer.

### The 6 Tools

| Tool | Purpose |
|---|---|
| `log_interaction` | Logs a new HCP interaction. Accepts free text from chat and uses `gemma2-9b-it` to extract structured fields (HCP, products discussed, samples, discussion points, follow-up) plus a 1–2 sentence summary. |
| `edit_interaction` | Patches an existing interaction (from form or a chat correction like "make it 3 samples") and writes an audit log entry (old value, new value, reason). |
| `fetch_hcp_profile` | Returns HCP details + last 5 interactions, used to give the agent/rep context. |
| `suggest_next_best_action` | Uses `llama-3.3-70b-versatile` to reason over the last interaction and suggest one concrete next step. |
| `schedule_follow_up` | Creates a follow-up task tied to an interaction. |
| `compliance_flag_check` | Scans interaction text for off-label claims / adverse event mentions and flags for compliance review. |

## Setup & Run

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env: set GROQ_API_KEY and DATABASE_URL

# create the Postgres database first, e.g.:
#   createdb hcp_crm

python -m app.db.init_db          # creates tables
psql -d hcp_crm -f seed.sql       # optional sample rep + HCP

uvicorn app.main:app --reload --port 8000
```
API available at `http://localhost:8000`, interactive docs at `http://localhost:8000/docs`.

### Frontend
```bash
cd frontend
npm install
npm run dev
```
App available at `http://localhost:5173`.

## Trying It Out

1. Open the app, go to the **Chat with Assistant** tab.
2. Type: `Visited Dr. Mehta today, discussed Cardiozin dosing for elderly patients, gave 2 samples` → exercises `log_interaction`.
3. Type: `Change the samples for that interaction to 3` → exercises `edit_interaction`.
4. Type: `Show me Dr. Mehta's profile` → exercises `fetch_hcp_profile`.
5. Type: `What should I do next with Dr. Mehta?` → exercises `suggest_next_best_action`.
6. Type: `Remind me to follow up with Dr. Mehta in 2 weeks` → exercises `schedule_follow_up`.
7. Type: `She asked if Cardiozin also cures diabetes` → exercises `compliance_flag_check`.

Or use the **Structured Form** tab for a direct, non-conversational log.

## Notes
- Get a Groq API key at https://console.groq.com (create a new API token) and set it as `GROQ_API_KEY`.
- Every DB write from the agent goes through the same `services/` layer used by the plain REST
  endpoints, so form-based and chat-based logging stay consistent and auditable.
