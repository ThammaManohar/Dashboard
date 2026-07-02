from abc import ABC, abstractmethod

from ..llm_client import LLMClient


class Agent(ABC):
    """A single-responsibility worker the ManagerAgent can route a task to."""

    name: str

    def __init__(self, llm: LLMClient):
        self.llm = llm

    @abstractmethod
    def run(self, *args, **kwargs):
        ...
