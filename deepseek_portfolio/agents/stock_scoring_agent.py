import re
from dataclasses import dataclass

from .. import prompts
from ..data_sources import CompanyFinancials
from .base import Agent

_SCORE_RE = re.compile(r"Score:\s*(\d{1,3})", re.IGNORECASE)


@dataclass
class ScoreResult:
    company: CompanyFinancials
    report: str
    score: int


def _parse_score(text: str) -> int:
    match = _SCORE_RE.search(text)
    if not match:
        return 0
    return max(1, min(100, int(match.group(1))))


def _format_financials(financials: dict) -> str:
    return "\n".join(f"- {key}: {value}" for key, value in financials.items())


class StockScoringAgent(Agent):
    """Scores a single company from 1-100 for the coming month (Exhibit 1)."""

    name = "stock_scoring_agent"

    def run(self, company: CompanyFinancials, macro_report: str) -> ScoreResult:
        user = prompts.FIRM_SCORING_PROMPT.format(
            macro_news=macro_report,
            company_name=company.company_name,
            industry=company.sector,
            financials=_format_financials(company.financials),
            news="\n".join(company.recent_news),
        )
        text = self.llm.complete(prompts.FIRM_SYSTEM_PROMPT, user, max_tokens=800)
        return ScoreResult(company=company, report=text, score=_parse_score(text))
