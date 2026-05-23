# Intent classifier: rule-based classifier with optional LLM fallback.
import re

from app.models.schemas import IntentResult
from app.services.llm_service import LLMService


class IntentClassifier:
    """Classifies HR requests using rules first and optional LLM fallback.

    Rule-based classification keeps the assessment deterministic and testable.
    When ENABLE_LLM=true, uncertain messages are sent to OpenAI or Ollama through
    LLMService and the result is validated before use.
    """

    def __init__(self) -> None:
        self.llm = LLMService()

    async def classify(self, message: str) -> IntentResult:
        """Return intent, confidence score, and reason."""
        rule_result = self._classify_with_rules(message)
        if rule_result.confidence >= 0.80:
            return rule_result

        llm_result = await self.llm.classify_intent(message)
        if llm_result is not None:
            return llm_result

        return rule_result

    def _classify_with_rules(self, message: str) -> IntentResult:
        """Deterministic fallback classifier with transparent confidence scores."""
        text = message.lower().strip()

        leave_terms = ["leave", "vacation", "sick", "absent", "day off", "half day", "annual leave"]
        schedule_terms = ["meeting", "schedule", "calendar", "appointment", "book", "reschedule", "interview"]
        compliance_terms = ["policy", "compliance", "rule", "contract", "handbook", "legal", "gdpr", "disciplinary"]

        # Compliance/policy is checked before leave so phrases like
        # "company leave policy" are routed to ComplianceAgent, not LeaveAgent.
        if self._contains_any(text, compliance_terms):
            return IntentResult(intent="compliance", confidence=0.86, reason="Compliance or policy keyword detected.")

        if self._contains_any(text, leave_terms):
            return IntentResult(intent="leave", confidence=0.92, reason="Leave-related keyword detected.")

        if self._contains_any(text, schedule_terms) or re.search(r"\b\d{1,2}(:\d{2})?\s?(am|pm)\b", text):
            return IntentResult(intent="scheduling", confidence=0.88, reason="Scheduling keyword or time expression detected.")

        if len(text.split()) <= 3 or text in {"help", "do this", "that thing"}:
            return IntentResult(intent="clarification", confidence=0.40, reason="Request is too short or ambiguous.")

        return IntentResult(intent="clarification", confidence=0.55, reason="No reliable HR intent matched; LLM fallback may improve this when enabled.")

    @staticmethod
    def _contains_any(text: str, terms: list[str]) -> bool:
        """Return True if any term appears in text."""
        return any(term in text for term in terms)
