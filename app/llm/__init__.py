import logging

from app import config
from app.llm.base import IAgentModelStrategy
from app.llm.mock import MockStrategy

log = logging.getLogger("llm")


def obtener_estrategia() -> IAgentModelStrategy:
    """Elige el modelo según LLM_PROVIDER en el .env.

    Con "claude" intenta usar el SDK oficial; si Windows bloquea alguna de sus
    librerías (o no está instalado), usa la versión HTTP directa, que hace lo mismo.
    """
    if config.LLM_PROVIDER == "claude":
        try:
            from app.llm.claude import ClaudeStrategy
            return ClaudeStrategy()
        except Exception as e:  # ImportError, DLL bloqueada, etc.
            log.warning("SDK de Anthropic no disponible (%s). Usando API HTTP directa.", e)
            from app.llm.claude_http import ClaudeHTTPStrategy
            return ClaudeHTTPStrategy()
    return MockStrategy()


estrategia_principal = obtener_estrategia()
estrategia_respaldo = MockStrategy()  # fallback (RNF-10)
