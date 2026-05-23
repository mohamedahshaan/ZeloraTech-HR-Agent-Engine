# ZeloraTech HR Agent Engine

A complete FastAPI + LangGraph multi-agent HR automation project for the ZeloraTech AI Intern technical assessment.

The system accepts natural-language HR requests, classifies the intent, injects relevant user memory, routes the request to the correct specialist agent, stores audit logs in SQLite, and returns a clear response through both REST APIs and a simple web interface.

---

## 1. Main Features

- Python 3.11+ compatible. Tested with Python 3.12.
- FastAPI backend with Swagger documentation.
- LangGraph-based orchestrator workflow.
- SQLite database integration.
- `.env` environment configuration.
- Optional OpenAI or Ollama LLM integration.
- Deterministic fallback classifier for local testing without API keys.
- Intent classification with confidence scores.
- Routing to specialist sub-agents:
  - Leave Agent
  - Scheduling Agent
  - Compliance Agent
  - Clarification Agent
- Two-tier memory system:
  - STM: short-term memory
  - LTM: long-term memory
- Significance scoring for deciding memory importance.
- Memory retrieval and context injection into the agent response flow.
- Append-only audit log with immutability triggers.
- Safe error handling without exposing raw Python stack traces.
- Clean user-friendly web interface.
- Footer included: `ZeloraTech Pvt Ltd © 2026`.

---

## 2. Project Structure

```text
zeloratech_hr_agents/
├── app/
│   ├── agents/              # Specialist agents and router
│   ├── api/                 # FastAPI route handlers
│   ├── core/                # Config and exception handling
│   ├── db/                  # SQLite setup and database helpers
│   ├── memory/              # STM/LTM memory manager
│   ├── models/              # Pydantic schemas
│   ├── services/            # Orchestrator, classifier, audit, LLM service
│   ├── static/              # Web interface files
│   └── main.py              # FastAPI application entry point
├── report/
│   └── Technical_Report.md
├── tests/
│   └── test_api.py
├── .env.example
├── requirements.txt
├── pytest.ini
└── README.md
```

---

## 3. Requirements

### Required

- Python 3.11 or higher
- Recommended: Python 3.12

### Check Python Version

```bash
python --version
```

or on macOS:

```bash
python3.12 --version
```

---

## 4. Setup on macOS / MacBook

Open Terminal inside the project folder and run:

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Then open:

```text
http://127.0.0.1:8000/
```

Swagger API docs:

```text
http://127.0.0.1:8000/docs
```

---

## 5. Setup on Windows

Open Command Prompt or PowerShell inside the project folder.

### Create virtual environment

```bash
python -m venv venv
```

### Activate virtual environment

Command Prompt:

```bash
venv\Scripts\activate
```

PowerShell:

```bash
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```bash
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then activate again.

### Install packages

```bash
pip install -r requirements.txt
```

### Create environment file

Copy `.env.example` and rename the copy to `.env`.

### Run server

```bash
uvicorn app.main:app --reload
```

Then open:

```text
http://127.0.0.1:8000/
```

Swagger API docs:

```text
http://127.0.0.1:8000/docs
```

---

## 6. If Port 8000 Is Already in Use

Use another port:

```bash
uvicorn app.main:app --reload --port 8001
```

Then open:

```text
http://127.0.0.1:8001/
```

---

## 7. Environment Configuration

The app uses `.env` for configuration.

Default local/mock mode works without any paid API key:

```env
APP_NAME=ZeloraTech HR Agent Engine
DATABASE_URL=hr_agents.db
ENABLE_LLM=false
LLM_PROVIDER=mock
LLM_TIMEOUT_SECONDS=8
```

### Optional OpenAI Setup

```env
ENABLE_LLM=true
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=your_key_here
```

### Optional Ollama Setup

Install and run Ollama locally, then use:

```env
ENABLE_LLM=true
LLM_PROVIDER=ollama
LLM_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434
```

If the LLM call fails, the system falls back to deterministic rule-based classification.

---

## 8. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check server and database status |
| POST | `/request` | Handle a natural-language HR request |
| GET | `/audit` | Retrieve append-only audit logs |
| GET | `/memory/{user_id}` | Retrieve STM/LTM memory for a user |
| DELETE | `/memory/{user_id}` | Clear memory for a user |

---

## 9. Example API Request

POST `/request`

```json
{
  "user_id": "u001",
  "message": "I need leave tomorrow"
}
```

Example response:

```json
{
  "request_id": "unique-request-id",
  "user_id": "u001",
  "intent": "leave",
  "confidence": 0.92,
  "agent": "leave_agent",
  "response": "Leave request noted for tomorrow. Please confirm manager approval if required.",
  "used_memory": [],
  "status": "success"
}
```

---

## 10. Web Interface Usage

Open:

```text
http://127.0.0.1:8000/
```

Steps:

1. Enter a User ID manually. Example: `u001`.
2. Type an HR request message.
3. Click `Run Orchestrator`.
4. Check the latest result panel.
5. Use `Audit Logs` to view request history.
6. Use `User Memory` by typing a User ID and clicking `Load`.

User memory does not auto-load. It only loads after manually entering a User ID and pressing `Load`.

---

## 11. Sample Messages for Testing

```text
I need leave tomorrow
```

```text
Schedule a meeting with HR tomorrow at 10 AM
```

```text
What is the company leave policy?
```

```text
Can you do it?
```

Expected routing:

| Message Type | Expected Agent |
|---|---|
| Leave request | Leave Agent |
| Meeting request | Scheduling Agent |
| Policy question | Compliance Agent |
| Unclear message | Clarification Agent |

---

## 12. Run Tests

```bash
pytest
```

---

## 13. Database Notes

- SQLite database is created automatically when the app starts.
- Default database file: `hr_agents.db`.
- Audit logs are append-only.
- Audit update/delete operations are blocked by SQLite triggers.
- Memory records can be cleared by user ID.

To start with a fresh local database:

macOS/Linux:

```bash
rm hr_agents.db
```

Windows Command Prompt:

```bash
del hr_agents.db
```

Then restart the server.

---

## 14. Code File Purpose Map

| File/Folder | Purpose |
|---|---|
| `app/main.py` | Starts the FastAPI app, mounts the UI, registers routes, and initializes the database |
| `app/api/routes.py` | Defines `/health`, `/request`, `/audit`, `/memory/{user_id}` endpoints |
| `app/services/orchestrator.py` | Main LangGraph workflow for classification, memory retrieval, routing, and logging |
| `app/services/classifier.py` | Classifies intent and produces confidence scores |
| `app/services/llm_service.py` | Optional OpenAI/Ollama integration with fallback handling |
| `app/agents/router.py` | Selects the correct specialist agent based on classified intent |
| `app/agents/sub_agents.py` | Contains Leave, Scheduling, Compliance, and Clarification agent behavior |
| `app/memory/manager.py` | Handles STM/LTM memory storage, retrieval, and significance scoring |
| `app/services/audit.py` | Writes and reads append-only audit log records |
| `app/db/database.py` | Creates SQLite tables, seeds mock data, and enforces audit immutability |
| `app/models/schemas.py` | Pydantic request and response validation models |
| `app/core/config.py` | Loads settings from `.env` |
| `app/core/exceptions.py` | Handles errors safely without exposing stack traces |
| `app/static/index.html` | Main web interface layout |
| `app/static/styles.css` | Web interface styling |
| `app/static/app.js` | Frontend API calls and UI behavior |
| `tests/test_api.py` | Basic API tests |
| `report/Technical_Report.md` | Architecture explanation, tradeoffs, and evaluation notes |

---

## 15. Assessment Requirement Coverage

| Requirement | Status |
|---|---|
| Python 3.11+ | Completed |
| FastAPI | Completed |
| LangGraph | Completed |
| SQLite | Completed |
| `.env` configuration | Completed |
| Request handling endpoint | Completed |
| Audit retrieval endpoint | Completed |
| Memory management endpoints | Completed |
| Health monitoring endpoint | Completed |
| Intent classification with confidence | Completed |
| Routing to sub-agents | Completed |
| STM/LTM memory | Completed |
| Memory context injection | Completed |
| Append-only audit log | Completed |
| Retry and timeout logic | Completed |
| Polite error handling | Completed |
| Mock data for testing | Completed |
| Technical report | Completed |
| User-friendly interface | Completed |

---

## 16. Important Tradeoff

The project runs by default in deterministic mock mode so reviewers can test it locally without API keys. Optional OpenAI/Ollama integration is included through `.env`. If the LLM provider is unavailable, the system falls back safely to the deterministic classifier.

---

## 17. Footer

The web interface footer displays:

```text
ZeloraTech Pvt Ltd © 2026
```


## Timestamp Note

Audit and memory timestamps are saved in Sri Lanka local time using the `Asia/Colombo` timezone for clear local testing and demo output.
