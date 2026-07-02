"""DeepSeek Portfolio: an LLM-driven monthly Indian-equity portfolio pipeline.

A ManagerAgent routes each stage of the workflow (macro analysis, stock
scoring, ETF selection, portfolio construction) to the sub-agent responsible
for it, per the process described in the DeepSeek Portfolio White Paper
(Indian Market Edition).
"""

from .manager_agent import ManagerAgent, Task

__all__ = ["ManagerAgent", "Task"]
