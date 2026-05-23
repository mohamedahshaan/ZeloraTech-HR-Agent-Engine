# Technical Report: ZeloraTech HR Agent Engine

## 1. Overview

This project implements a multi-agent task routing and memory engine for an HR automation platform. A central Orchestrator Agent receives natural-language HR requests, classifies intent with confidence scores, retrieves user memory, routes the request to the correct specialist sub-agent, stores the result in an append-only audit log, and returns a structured API response.

## 2. Backend Stack

- Python 3.11+ compatible; tested with Python 3.12
- FastAPI for REST API endpoints and Swagger documentation
- LangGraph for orchestration workflow
- SQLite for audit and memory persistence
- Pydantic for request/response validation
- `.env` configuration through pydantic-settings
- Optional LLM integration through OpenAI API or Ollama

## 3. API Endpoints

The system includes all required endpoints:

1. `POST /request` - handles HR requests
2. `GET /audit` - retrieves audit history
3. `GET /memory/{user_id}` - retrieves STM/LTM memory
4. `DELETE /memory/{user_id}` - clears user memory while preserving audit logs
5. `GET /health` - checks app and database health

## 4. Agent Architecture

The LangGraph workflow follows this path:

```text
START
  -> classify_intent
  -> retrieve_memory
  -> route_agent
  -> write_audit_and_memory
END
```

The Orchestrator is responsible for pipeline coordination. The specialist agents are separated into clean boundaries:

- Leave Agent
- Scheduling Agent
- Compliance Agent
- Clarification Agent

The Clarification Agent handles uncertain or ambiguous requests when confidence is below the configured threshold.

## 5. Intent Classification

The classifier uses a deterministic rule-based layer first for reliable local evaluation. It returns:

- intent
- confidence score
- reason

If `ENABLE_LLM=true`, uncertain messages can be sent to the configured LLM provider:

- OpenAI API
- Ollama open-source local model

LLM output is validated before use. If the LLM fails or is not configured, the system falls back safely to the rule classifier.

## 6. Memory System

The memory system has two tiers:

- STM: short-term memory for recent interactions
- LTM: long-term memory for significant interactions

Memory is retrieved before routing and injected into the sub-agent call. This gives the agent historical context while keeping the implementation simple and testable.

## 7. Significance Scoring

The significance score is calculated using transparent heuristics, such as:

- HR intent type
- date/time expressions
- message length
- important keywords such as urgent, approved, manager, policy, sick, leave, meeting

If the score reaches the LTM threshold, the interaction is stored in LTM; otherwise it is stored in STM. This is explainable and easy to justify during review.

## 8. Audit Log

Audit logging is append-only. The audit table stores:

- request ID
- user ID
- request text
- classified intent
- confidence score
- selected agent
- response
- status
- error field
- timestamp

Database triggers prevent update and delete operations on audit records. This supports traceability and debugging.

## 9. Retry, Timeout, and Failure Handling

The router uses retry logic and timeout protection around agent execution. If an agent takes too long, a polite timeout response is returned. Global exception handling prevents raw Python stack traces from being exposed to users.

## 10. User Interface

A simple web interface is included at `/`. It allows the evaluator to:

- send HR requests
- view latest result
- refresh audit logs
- manually search memory by user ID
- clear memory

The footer includes the company name and year 2026 as requested.

## 11. Trade-offs

- Deterministic rule classification is used by default to ensure the system runs locally without API keys.
- LLM integration is implemented as an optional provider layer rather than forced, because evaluators may not have OpenAI or Ollama configured.
- Sub-agents use mock HR data to avoid using real employee data.
- The UI is intentionally simple and professional rather than highly stylized.

## 12. Conclusion

The project satisfies the requested backend, orchestration, memory, audit, and documentation requirements. It is designed to be easy to run, test, explain, and extend.
