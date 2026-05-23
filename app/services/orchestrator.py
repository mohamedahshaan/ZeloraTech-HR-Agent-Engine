# Orchestrator service: LangGraph workflow for classify, memory, route, and log steps.
from typing import TypedDict
from uuid import uuid4

from langgraph.graph import END, START, StateGraph

from app.agents.router import AgentRouter
from app.core.config import get_settings
from app.memory.manager import MemoryManager
from app.models.schemas import AgentResult, IntentResult, RequestIn, RequestOut
from app.services.audit import AuditLogger
from app.services.classifier import IntentClassifier


class OrchestratorState(TypedDict, total=False):
    """Shared LangGraph state passed between orchestration nodes."""

    request_id: str
    user_id: str
    message: str
    intent_result: IntentResult
    memory: list[str]
    agent_result: AgentResult
    error: str | None


class Orchestrator:
    """Central HR orchestrator using LangGraph for task routing workflow."""

    def __init__(self) -> None:
        self.classifier = IntentClassifier()
        self.memory_manager = MemoryManager()
        self.router = AgentRouter()
        self.audit = AuditLogger()
        self.graph = self._build_graph()

    def _build_graph(self):
        """Build and compile LangGraph workflow."""
        graph = StateGraph(OrchestratorState)
        graph.add_node("classify_intent", self._classify_intent)
        graph.add_node("retrieve_memory", self._retrieve_memory)
        graph.add_node("route_agent", self._route_agent)
        graph.add_node("write_audit_and_memory", self._write_audit_and_memory)

        graph.add_edge(START, "classify_intent")
        graph.add_edge("classify_intent", "retrieve_memory")
        graph.add_edge("retrieve_memory", "route_agent")
        graph.add_edge("route_agent", "write_audit_and_memory")
        graph.add_edge("write_audit_and_memory", END)
        return graph.compile()

    async def handle(self, payload: RequestIn) -> RequestOut:
        """Execute the end-to-end orchestration pipeline."""
        initial_state: OrchestratorState = {
            "request_id": str(uuid4()),
            "user_id": payload.user_id,
            "message": payload.message,
            "error": None,
        }
        final_state = await self.graph.ainvoke(initial_state)
        intent_result = final_state["intent_result"]
        agent_result = final_state["agent_result"]

        return RequestOut(
            request_id=final_state["request_id"],
            user_id=final_state["user_id"],
            intent=intent_result.intent,
            confidence=intent_result.confidence,
            agent=agent_result.agent,
            response=agent_result.response,
            used_memory=final_state.get("memory", []),
            status=agent_result.status,
        )

    async def _classify_intent(self, state: OrchestratorState) -> OrchestratorState:
        """Classify intent and force clarification when confidence is too low."""
        result = await self.classifier.classify(state["message"])
        if result.confidence < get_settings().classifier_confidence_threshold:
            result.intent = "clarification"
        return {"intent_result": result}

    def _retrieve_memory(self, state: OrchestratorState) -> OrchestratorState:
        """Retrieve memory for context injection."""
        memory = self.memory_manager.retrieve_context(state["user_id"])
        return {"memory": memory}

    async def _route_agent(self, state: OrchestratorState) -> OrchestratorState:
        """Route request to specialist sub-agent."""
        result = await self.router.route(
            intent=state["intent_result"].intent,
            message=state["message"],
            memory=state.get("memory", []),
            user_id=state["user_id"],
        )
        return {"agent_result": result}

    def _write_audit_and_memory(self, state: OrchestratorState) -> OrchestratorState:
        """Persist audit log and memory after agent response."""
        intent_result = state["intent_result"]
        agent_result = state["agent_result"]

        self.audit.log(
            request_id=state["request_id"],
            user_id=state["user_id"],
            request=state["message"],
            intent=intent_result.intent,
            confidence=intent_result.confidence,
            agent=agent_result.agent,
            response=agent_result.response,
            status=agent_result.status,
            error=state.get("error"),
        )
        self.memory_manager.store_interaction(
            user_id=state["user_id"],
            message=state["message"],
            response=agent_result.response,
            intent=intent_result.intent,
        )
        return {}
