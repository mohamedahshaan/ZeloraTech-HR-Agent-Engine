# Optional LLM adapter: supports OpenAI and Ollama when enabled in .env.
import json
from typing import Any

import httpx

from app.core.config import get_settings
from app.models.schemas import IntentResult


class LLMService:
    """Optional LLM adapter for intent classification and agent response support.

    The adapter supports:
    - mock mode: no external dependency, safe for local assessment testing
    - OpenAI API mode: ENABLE_LLM=true, LLM_PROVIDER=openai, OPENAI_API_KEY=...
    - Ollama mode: ENABLE_LLM=true, LLM_PROVIDER=ollama, LLM_MODEL=llama3.2 or similar
    """

    async def classify_intent(self, message: str) -> IntentResult | None:
        """Classify intent with an LLM and return None if unavailable or invalid."""
        settings = get_settings()
        if not settings.enable_llm or settings.llm_provider == "mock":
            return None

        prompt = (
            "Classify this HR request into exactly one intent: "
            "scheduling, leave, compliance, clarification. "
            "Return only JSON with keys intent, confidence, reason. "
            "confidence must be a number between 0 and 1.\n\n"
            f"Request: {message}"
        )

        try:
            if settings.llm_provider == "ollama":
                return await self._classify_with_ollama(prompt)
            if settings.llm_provider == "openai":
                return await self._classify_with_openai(prompt)
        except Exception:
            return None
        return None

    async def _classify_with_ollama(self, prompt: str) -> IntentResult | None:
        """Call a local Ollama model for classification."""
        settings = get_settings()
        url = f"{settings.ollama_base_url.rstrip('/')}/api/generate"
        payload = {
            "model": settings.llm_model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        }
        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
        data = response.json()
        return self._parse_intent_json(data.get("response", ""))

    async def _classify_with_openai(self, prompt: str) -> IntentResult | None:
        """Call OpenAI Chat Completions through HTTPX without hard dependency on SDK."""
        settings = get_settings()
        if not settings.openai_api_key:
            return None
        payload: dict[str, Any] = {
            "model": settings.llm_model,
            "messages": [
                {"role": "system", "content": "You are a strict JSON-only HR intent classifier."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0,
            "response_format": {"type": "json_object"},
        }
        headers = {
            "Authorization": f"Bearer {settings.openai_api_key}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            response = await client.post("https://api.openai.com/v1/chat/completions", json=payload, headers=headers)
            response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return self._parse_intent_json(content)

    @staticmethod
    def _parse_intent_json(raw: str) -> IntentResult | None:
        """Parse and validate LLM JSON output."""
        try:
            parsed = json.loads(raw)
            intent = str(parsed.get("intent", "clarification")).lower().strip()
            if intent not in {"scheduling", "leave", "compliance", "clarification"}:
                intent = "clarification"
            confidence = float(parsed.get("confidence", 0.5))
            confidence = max(0.0, min(1.0, confidence))
            reason = str(parsed.get("reason", "LLM classification."))
            return IntentResult(intent=intent, confidence=confidence, reason=reason)
        except Exception:
            return None
