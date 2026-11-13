from app import config
from app.llm.base import IAgentModelStrategy
from app.llm.mock import MockStrategy


def obtener_estrategia() -> IAgentModelStrategy:
    """Elige el modelo según LLM_PROVIDER en el .env"""
    if config.LLM_PROVIDER == "claude":
        from app.llm.claude import ClaudeStrategy
        return ClaudeStrategy()
    return MockStrategy()


estrategia_principal = obtener_estrategia()
estrategia_respaldo = MockStrategy()  # fallback (RNF-10)
