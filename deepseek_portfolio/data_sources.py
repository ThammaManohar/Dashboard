import csv
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from . import config

# Representative subset of the Exhibit 2B financial fields.
FINANCIAL_FIELDS = [
    "previous_close",
    "day_low",
    "day_high",
    "pe_ratio_ttm",
    "pe_ratio_forward",
    "market_cap",
    "week_52_low",
    "week_52_high",
    "day_50_moving_avg",
    "day_200_moving_avg",
    "dividend_yield",
    "roe",
    "roa",
    "debt_to_equity",
    "promoter_holding_pct",
    "fii_dii_holding_pct",
]


@dataclass
class CompanyFinancials:
    ticker: str
    company_name: str
    sector: str
    market_cap: float
    financials: dict = field(default_factory=dict)
    recent_news: list = field(default_factory=list)


class DataSource(ABC):
    """Interface for the data feeds described in Exhibit 2A/2B/2C.

    Implement this against real providers (NSE/BSE, Moneycontrol,
    Screener.in, a news API, ...) to replace MockDataSource in production;
    no agent code needs to change.
    """

    @abstractmethod
    def get_macro_news(self) -> str:
        """Past week's macro/market news plus current-events context (Exhibit 2C)."""

    @abstractmethod
    def get_universe(self) -> list[CompanyFinancials]:
        """The stock universe to score (Exhibit 2: Nifty 500 constituents)."""


class MockDataSource(DataSource):
    """Synthetic placeholder feed for local runs/demos without market-data
    or news-API credentials. Reads the sample universe from
    data/nifty500_sample.csv and fabricates plausible-but-fake financials
    and headlines so the pipeline is runnable end to end.
    """

    def __init__(self, universe_csv: str = config.UNIVERSE_CSV, seed: int = 42):
        self._universe_csv = universe_csv
        self._rng = random.Random(seed)

    def get_macro_news(self) -> str:
        return (
            "Synthetic macro digest (replace with real Exhibit 2A/2C feeds): "
            "RBI holds repo rate steady amid moderating CPI inflation; GST "
            "collections trend above year-ago levels; rupee trades in a "
            "narrow range against the dollar; global crude prices ease; "
            "FII flows into Indian equities turn mildly positive for the month."
        )

    def get_universe(self) -> list[CompanyFinancials]:
        companies = []
        with open(self._universe_csv, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                market_cap = float(row["market_cap_cr"])
                companies.append(
                    CompanyFinancials(
                        ticker=row["ticker"],
                        company_name=row["company_name"],
                        sector=row["sector"],
                        market_cap=market_cap,
                        financials=self._fake_financials(market_cap),
                        recent_news=self._fake_news(row["company_name"]),
                    )
                )
        return companies

    def _fake_financials(self, market_cap: float) -> dict:
        r = self._rng
        return {
            "previous_close": round(r.uniform(100, 4000), 2),
            "day_low": round(r.uniform(90, 3900), 2),
            "day_high": round(r.uniform(100, 4100), 2),
            "pe_ratio_ttm": round(r.uniform(8, 60), 1),
            "pe_ratio_forward": round(r.uniform(8, 55), 1),
            "market_cap": market_cap,
            "week_52_low": round(r.uniform(80, 3000), 2),
            "week_52_high": round(r.uniform(150, 4500), 2),
            "day_50_moving_avg": round(r.uniform(100, 4000), 2),
            "day_200_moving_avg": round(r.uniform(100, 4000), 2),
            "dividend_yield": round(r.uniform(0, 3.5), 2),
            "roe": round(r.uniform(5, 35), 1),
            "roa": round(r.uniform(2, 20), 1),
            "debt_to_equity": round(r.uniform(0, 1.8), 2),
            "promoter_holding_pct": round(r.uniform(30, 75), 1),
            "fii_dii_holding_pct": round(r.uniform(10, 45), 1),
        }

    def _fake_news(self, company_name: str) -> list:
        return [
            f"{company_name} reports quarterly results in line with street estimates.",
            f"Analysts maintain coverage on {company_name} citing sector demand trends.",
        ]
