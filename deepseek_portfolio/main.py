import argparse
import datetime
import os
import sys

from .data_sources import MockDataSource
from .manager_agent import ManagerAgent


def _write_trades_file(result, output_dir: str) -> str:
    os.makedirs(output_dir, exist_ok=True)
    date_str = datetime.date.today().isoformat()
    path = os.path.join(output_dir, f"trades_{date_str}.md")

    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# DeepSeek Portfolio - Trades ({date_str})\n\n")
        f.write("## Macro Report\n\n")
        f.write(result.macro_report + "\n\n")
        f.write("## Top Scored Companies\n\n")
        for r in result.top_companies:
            f.write(f"- {r.company.company_name} ({r.company.ticker}): {r.score}\n")
        f.write("\n## Final Portfolio Allocation\n\n")
        f.write(result.portfolio_text + "\n")

    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run the DeepSeek Portfolio monthly cycle.")
    parser.add_argument(
        "--output-dir", default="output", help="Directory to write the trades file to."
    )
    args = parser.parse_args(argv)

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print(
            "ANTHROPIC_API_KEY is not set. Set it to run the LLM-backed agents.",
            file=sys.stderr,
        )
        return 1

    manager = ManagerAgent(data_source=MockDataSource())
    result = manager.run_monthly_cycle()
    path = _write_trades_file(result, args.output_dir)
    print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
