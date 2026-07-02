from .. import prompts
from .base import Agent


class ETFAgent(Agent):
    """Sources a representative ETF for a given sector (Exhibit 3)."""

    name = "etf_agent"

    def run(self, industry: str) -> str:
        user = prompts.ETF_PROMPT.format(industry=industry)
        return self.llm.complete(prompts.ETF_SYSTEM_PROMPT, user, max_tokens=300)
