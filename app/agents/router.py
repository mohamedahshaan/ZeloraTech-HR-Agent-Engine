# Agent router: sends classified intents to the correct specialist agent.
import asyncio
from tenacity import retry, stop_after_attempt, wait_fixed

from app.agents.sub_agents import ClarificationAgent, ComplianceAgent, LeaveAgent, SchedulingAgent
from app.core.config import get_settings
from app.models.schemas import AgentResult, Intent


class AgentRouter:
    """Routes classified intents to specialist sub-agents."""

    def __init__(self) -> None:
        self.agents = {
            "leave": LeaveAgent(),
            "scheduling": SchedulingAgent(),
            "compliance": ComplianceAgent(),
            "clarification": ClarificationAgent(),
        }

    @retry(stop=stop_after_attempt(2), wait=wait_fixed(0.25))
    async def route(self, intent: Intent, message: str, memory: list[str], user_id: str) -> AgentResult:
        """Run the selected agent with timeout and retry protection."""
        agent = self.agents.get(intent, self.agents["clarification"])
        try:
            return await asyncio.wait_for(
                agent.run(message=message, memory=memory, user_id=user_id),
                timeout=get_settings().agent_timeout_seconds,
            )
        except TimeoutError:
            return AgentResult(
                agent=agent.name,
                response="The HR agent took too long to respond. Please try again with a simpler request.",
                status="timeout",
            )
