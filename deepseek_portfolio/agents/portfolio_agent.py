from .. import prompts
from .base import Agent


def _format_top_scores(top_scores: list) -> str:
    blocks = []
    for result in top_scores:
        blocks.append(
            f"### {result.company.company_name} ({result.company.ticker}) - Score: {result.score}\n"
            f"{result.report}"
        )
    return "\n\n".join(blocks)


def _format_etf_candidates(etf_candidates: dict) -> str:
    return "\n".join(f"- {sector}: {suggestion}" for sector, suggestion in etf_candidates.items())


class PortfolioConstructionAgent(Agent):
    """Builds the final 15-asset weighted portfolio (Exhibit 2E)."""

    name = "portfolio_construction_agent"

    def run(self, macro_report: str, top_scores: list, etf_candidates: dict) -> str:
        user = prompts.ALLOCATION_PROMPT.format(
            macro_info=macro_report,
            top_scores=_format_top_scores(top_scores),
            etf_candidates=_format_etf_candidates(etf_candidates),
        )
        return self.llm.complete(prompts.ALLOCATION_SYSTEM_PROMPT, user, max_tokens=3000)
