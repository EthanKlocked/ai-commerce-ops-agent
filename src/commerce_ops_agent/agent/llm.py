from __future__ import annotations

from commerce_ops_agent.agent.config import AgentRuntimeConfig


def build_chat_model(config: AgentRuntimeConfig):
    """Build the configured chat model lazily so no-key runs keep working."""

    if config.model_provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(model=config.model_name, temperature=config.temperature)
    raise ValueError(f"Unsupported model provider: {config.model_provider}")
