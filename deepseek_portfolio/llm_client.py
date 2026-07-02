import os

from anthropic import Anthropic

from . import config


class LLMClient:
    """Thin wrapper around the chat-completions call every sub-agent uses.

    Swappable: point PORTFOLIO_LLM_MODEL at any model the configured API key
    can reach (e.g. a DeepSeek- or GPT-compatible endpoint) without touching
    agent code.
    """

    def __init__(self, model: str | None = None):
        self.model = model or config.DEFAULT_MODEL
        self._client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    def complete(self, system: str, user: str, max_tokens: int = 1024) -> str:
        response = self._client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return "".join(block.text for block in response.content if block.type == "text")
