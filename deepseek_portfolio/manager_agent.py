from dataclasses import dataclass
from enum import Enum, auto

from .agents import ETFAgent, MacroAgent, PortfolioConstructionAgent, ScoreResult, StockScoringAgent
from .config import PORTFOLIO_SIZE, TOP_N_SCORED
from .data_sources import DataSource
from .llm_client import LLMClient


class Task(Enum):
    """The stages of the monthly DeepSeek Portfolio process, in order."""

    MACRO_ANALYSIS = auto()
    STOCK_SCORING = auto()
    ETF_SELECTION = auto()
    PORTFOLIO_CONSTRUCTION = auto()


@dataclass
class PortfolioResult:
    macro_report: str
    scored_companies: list
    top_companies: list
    etf_candidates: dict
    portfolio_text: str


class ManagerAgent:
    """Owns the monthly pipeline and routes each stage to the sub-agent
    responsible for it, per the process in the DeepSeek Portfolio White
    Paper (Indian Market Edition):

      1. Macro analysis        -> MacroAgent
      2. Individual stock scoring -> StockScoringAgent (per company)
      3. ETF sourcing for top sectors -> ETFAgent
      4. Portfolio construction -> PortfolioConstructionAgent

    Ties in the stock scores are broken by market capitalization, per the
    white paper's rule.
    """

    def __init__(
        self,
        data_source: DataSource,
        llm_client: LLMClient | None = None,
        top_n: int = TOP_N_SCORED,
        portfolio_size: int = PORTFOLIO_SIZE,
    ):
        self.data_source = data_source
        self.top_n = top_n
        self.portfolio_size = portfolio_size

        llm = llm_client or LLMClient()
        self._agents = {
            Task.MACRO_ANALYSIS: MacroAgent(llm),
            Task.STOCK_SCORING: StockScoringAgent(llm),
            Task.ETF_SELECTION: ETFAgent(llm),
            Task.PORTFOLIO_CONSTRUCTION: PortfolioConstructionAgent(llm),
        }

    def route(self, task: Task):
        """Return the sub-agent responsible for `task`."""
        return self._agents[task]

    def run_monthly_cycle(self) -> PortfolioResult:
        macro_report = self.route(Task.MACRO_ANALYSIS).run(self.data_source.get_macro_news())

        scoring_agent = self.route(Task.STOCK_SCORING)
        universe = self.data_source.get_universe()
        scored: list[ScoreResult] = [
            scoring_agent.run(company, macro_report) for company in universe
        ]
        scored.sort(key=lambda r: (r.score, r.company.market_cap), reverse=True)
        top_companies = scored[: self.top_n]

        etf_agent = self.route(Task.ETF_SELECTION)
        sectors = sorted({result.company.sector for result in top_companies})
        etf_candidates = {sector: etf_agent.run(sector) for sector in sectors}

        portfolio_text = self.route(Task.PORTFOLIO_CONSTRUCTION).run(
            macro_report, top_companies, etf_candidates
        )

        return PortfolioResult(
            macro_report=macro_report,
            scored_companies=scored,
            top_companies=top_companies,
            etf_candidates=etf_candidates,
            portfolio_text=portfolio_text,
        )
