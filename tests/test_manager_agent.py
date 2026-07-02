import itertools

from deepseek_portfolio.agents import ETFAgent, MacroAgent, PortfolioConstructionAgent, StockScoringAgent
from deepseek_portfolio.agents.stock_scoring_agent import _parse_score
from deepseek_portfolio.data_sources import MockDataSource
from deepseek_portfolio.manager_agent import ManagerAgent, Task


class FakeLLMClient:
    """Deterministic stand-in for LLMClient so tests never hit the network."""

    def __init__(self):
        self._score_cycle = itertools.cycle(range(90, 40, -5))

    def complete(self, system: str, user: str, max_tokens: int = 1024) -> str:
        if "assign a score" in user:
            return f"Investment Report: placeholder.\nScore: {next(self._score_cycle)}"
        if "15-asset portfolio" in user:
            return "| Weight | Instrument | Thesis | Edge | Risk |\n|---|---|---|---|---|"
        if "ETF" in user:
            return "Sample Sector ETF"
        return "Macro outlook: placeholder."


def _make_manager(top_n=3):
    return ManagerAgent(
        data_source=MockDataSource(),
        llm_client=FakeLLMClient(),
        top_n=top_n,
    )


def test_parse_score_extracts_bounded_integer():
    assert _parse_score("Investment Report: ...\nScore: 87") == 87
    assert _parse_score("Score: 150") == 100
    assert _parse_score("no score here") == 0


def test_route_returns_matching_agent_type():
    manager = _make_manager()
    assert isinstance(manager.route(Task.MACRO_ANALYSIS), MacroAgent)
    assert isinstance(manager.route(Task.STOCK_SCORING), StockScoringAgent)
    assert isinstance(manager.route(Task.ETF_SELECTION), ETFAgent)
    assert isinstance(manager.route(Task.PORTFOLIO_CONSTRUCTION), PortfolioConstructionAgent)


def test_run_monthly_cycle_selects_top_n_and_builds_portfolio():
    manager = _make_manager(top_n=3)
    result = manager.run_monthly_cycle()

    assert len(result.top_companies) == 3
    assert result.scored_companies[0].score >= result.scored_companies[-1].score
    assert set(result.etf_candidates) == {c.company.sector for c in result.top_companies}
    assert "Weight" in result.portfolio_text


def test_score_ties_broken_by_market_cap():
    manager = _make_manager(top_n=len(MockDataSource().get_universe()))
    result = manager.run_monthly_cycle()

    for a, b in zip(result.scored_companies, result.scored_companies[1:]):
        assert (a.score, a.company.market_cap) >= (b.score, b.company.market_cap)
