# Specialist agents: mock HR agents for leave, scheduling, compliance, and clarification.
import asyncio
from datetime import timedelta

from app.core.time_utils import local_today
from app.models.schemas import AgentResult


class BaseAgent:
    """Base interface for specialist agents."""

    name: str = "base_agent"

    async def run(self, message: str, memory: list[str], user_id: str) -> AgentResult:
        """Execute agent logic."""
        raise NotImplementedError


class LeaveAgent(BaseAgent):
    """Handles leave-related HR requests."""

    name = "leave_agent"

    async def run(self, message: str, memory: list[str], user_id: str) -> AgentResult:
        await asyncio.sleep(0)
        target_date = "tomorrow" if "tomorrow" in message.lower() else "the requested date"
        if target_date == "tomorrow":
            actual_date = (local_today() + timedelta(days=1)).isoformat()
            target_date = f"tomorrow ({actual_date})"

        context_note = " I also checked available memory for previous HR context." if memory else ""
        return AgentResult(
            agent=self.name,
            response=f"Leave request noted for {target_date}. Please confirm manager approval if required.{context_note}",
        )


class SchedulingAgent(BaseAgent):
    """Handles meeting and calendar scheduling requests."""

    name = "scheduling_agent"

    async def run(self, message: str, memory: list[str], user_id: str) -> AgentResult:
        await asyncio.sleep(0)
        return AgentResult(
            agent=self.name,
            response="Scheduling request received. I can draft a meeting slot using the provided date, time, and attendees.",
        )


class ComplianceAgent(BaseAgent):
    """Handles policy and compliance questions using mock HR policy data."""

    name = "compliance_agent"

    async def run(self, message: str, memory: list[str], user_id: str) -> AgentResult:
        await asyncio.sleep(0)
        return AgentResult(
            agent=self.name,
            response="According to mock HR policy, leave should be requested at least 24 hours in advance unless it is urgent or sick leave.",
        )


class ClarificationAgent(BaseAgent):
    """Handles unclear or low-confidence requests politely."""

    name = "clarification_agent"

    async def run(self, message: str, memory: list[str], user_id: str) -> AgentResult:
        await asyncio.sleep(0)
        return AgentResult(
            agent=self.name,
            response="I’m not fully sure what HR task you need. Please clarify whether this is about leave, scheduling, or compliance.",
            status="needs_clarification",
        )
