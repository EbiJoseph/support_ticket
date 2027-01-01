import os
import json
from typing import Protocol
import httpx
from pydantic import BaseModel, ConfigDict, Field
from src.support_ticket.ai.prompts import SYSTEM_PROMPT

class ProviderFailure(Exception):
    """Raised when the provider fails to generate a response."""
    pass

class ProviderTimeout(ProviderFailure):
    """Raised when the provider times out."""
    pass

class AnalysisContent(BaseModel):
    """Represents the content of an analysis."""
    model_config = ConfigDict(extra="forbid")
    suspected_cause: str = Field(min_length=1, max_length=2000)
    recommended_steps: list[str] = Field(min_length=1, max_length=10)
    evidence: list[str] = Field(max_length=10)
    limitations: list[str] = Field(min_length=1, max_length=10)

class Provider(Protocol):
    model: str
    def generate(self, inicident: dict, history: list[dict]) -> AnalysisContent: ...

class MockProvider:
    model = "mock"
    def generate(self, inicident, history):
        """Generates a mock analysis content."""
        return AnalysisContent(
            suspected_cause="Unverified hypothesis: service or configuration issue.",
            recommended_steps=[
                "Inspect service health and relevant logs",
                "Verify configuration with the service owner"],
            evidence=[inicident["title"]],
            limitations=["Mock output; no real diagnositic evidence or model inference"],
        )

class OpenAICompatibleProvider:
    def __init__(self):
        self.model = os.environ["LLM_MODEL"]
        self.url = os.environ["LLM_BASE_COMPLETEION_URL"]
        self.key = os.environ["LLM_API_KEY"]

    def generate(self, inicident, history):
        payload = {"model": self.model, "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps({"incident": inicident, "approved_history": history})},
        ], "response_format": {"type": "json_object"}}

        for attempt in range(2):
            try:
                response = httpx.post(self.url, json=payload, headers={"Authorization": f"Bearer {self.key}"}, timeout=20)
                if response.status_code in (429, 502, 503, 504) and attempt == 0:
                    continue
                raw = response.json()["choices"][0]["message"]["content"]
                return AnalysisContent.model_validate_json(raw)
            except httpx.TimeoutException as exc:
                if attempt == 0:
                    continue
                raise ProviderTimeout("Model request timed out") from exc
            except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as exc:
                raise ProviderFailure("Model request failed") from exc
        raise ProviderFailure("Model request failed after retries")

def get_provider() -> Provider:
    mode = os.getenv("LLM_PROVIDER")
    if mode == "mock":
        return MockProvider()
    if mode != "groq":
        raise ProviderFailure(f"Unsupported provider mode: {mode}")
    try:
        return OpenAICompatibleProvider()
    except KeyError as exc:
        raise ProviderFailure(f"Missing required environment variable: {exc}") from exc