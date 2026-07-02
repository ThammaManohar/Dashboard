import os

# Core investment rules from the white paper.
PORTFOLIO_SIZE = 15
TOP_N_SCORED = 10
HOLDING_PERIOD_MONTHS = 1

# LLM backend. Defaults to the current Claude model; override via env var to
# point at DeepSeek, GPT, or any other chat-completions-compatible model.
DEFAULT_MODEL = os.environ.get("PORTFOLIO_LLM_MODEL", "claude-sonnet-5")

UNIVERSE_CSV = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "nifty500_sample.csv",
)
