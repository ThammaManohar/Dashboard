from .. import prompts
from .base import Agent


class MacroAgent(Agent):
    """Produces the monthly economic/political outlook report (Exhibit 2D)
    that every other agent conditions on.
    """

    name = "macro_agent"

    def run(self, raw_macro_context: str) -> str:
        user = prompts.MACRO_FORECAST_PROMPT.format(context=raw_macro_context)
        return self.llm.complete(prompts.MACRO_SYSTEM_PROMPT, user, max_tokens=2000)
