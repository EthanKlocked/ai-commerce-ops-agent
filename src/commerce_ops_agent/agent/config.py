from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AgentRuntimeConfig:
    """Runtime switches for building the commerce ops agent graph.

    The graph topology is code-defined for debuggability. Environment/config only
    selects replaceable runtime dependencies such as model provider and backend.
    """

    model_provider: str = "gemini"
    model_name: str = "gemini-1.5-flash"
    temperature: float = 0.0
    graph_backend: str = "memory"
    enable_llm_recommendation: bool = False

    @classmethod
    def from_env(cls) -> "AgentRuntimeConfig":
        try:
            from dotenv import load_dotenv

            load_dotenv()
        except ImportError:  # pragma: no cover - dependency should be installed in normal app runs
            pass

        return cls(
            model_provider=os.getenv("MODEL_PROVIDER", "gemini"),
            model_name=os.getenv("MODEL_NAME", "gemini-1.5-flash"),
            temperature=float(os.getenv("MODEL_TEMPERATURE", "0")),
            graph_backend=os.getenv("GRAPH_BACKEND", "memory"),
            enable_llm_recommendation=os.getenv("ENABLE_LLM_RECOMMENDATION", "false").lower()
            in {"1", "true", "yes", "on"},
        )
