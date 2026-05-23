# Data models: Pydantic request/response schemas and typed intent definitions.
from typing import Any, Literal

from pydantic import BaseModel, Field


Intent = Literal["scheduling", "leave", "compliance", "clarification"]
MemoryType = Literal["STM", "LTM"]


class RequestIn(BaseModel):
    """Incoming HR request payload."""

    user_id: str = Field(..., examples=["u001"])
    message: str = Field(..., min_length=1, examples=["I need leave tomorrow"])


class RequestOut(BaseModel):
    """Response returned by the orchestration engine."""

    request_id: str
    user_id: str
    intent: Intent
    confidence: float
    agent: str
    response: str
    used_memory: list[str] = Field(default_factory=list)
    status: str


class IntentResult(BaseModel):
    """Intent classifier result."""

    intent: Intent
    confidence: float
    reason: str


class AgentResult(BaseModel):
    """Sub-agent execution result."""

    agent: str
    response: str
    status: str = "success"


class MemoryItem(BaseModel):
    """Memory item returned through the API."""

    id: int
    user_id: str
    memory_type: MemoryType
    content: str
    significance: int
    metadata: dict[str, Any] | None = None
    created_at: str


class MemoryOut(BaseModel):
    """Memory response grouped into STM and LTM."""

    user_id: str
    stm: list[MemoryItem]
    ltm: list[MemoryItem]


class AuditItem(BaseModel):
    """Audit log entry returned through the API."""

    id: int
    request_id: str
    user_id: str
    request: str
    intent: str
    confidence: float
    agent: str
    response: str
    status: str
    error: str | None
    created_at: str


class HealthOut(BaseModel):
    """Health endpoint response."""

    status: str
    app: str
    database: str
