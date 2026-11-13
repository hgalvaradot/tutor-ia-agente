"""Patrón Strategy (Entregable 3, sección 3.2).

La canalización solo conoce esta interfaz. Para cambiar de Claude a otro
proveedor basta con crear otra clase que herede de IAgentModelStrategy.
"""
from abc import ABC, abstractmethod
from typing import AsyncIterator


class IAgentModelStrategy(ABC):
    nombre: str = "base"

    @abstractmethod
    async def generar(self, system: str, mensajes: list[dict]) -> str:
        """Recibe el prompt de sistema y la lista de mensajes
        [{"role": "user"|"assistant", "content": "..."}] y regresa el texto."""
        ...

    async def generar_json(self, system: str, mensajes: list[dict], nombre: str,
                           esquema: dict) -> dict:
        """Regresa un dict que cumple `esquema` (JSON Schema).
        Implementación por defecto: pide texto y lo convierte a JSON."""
        import json
        import re
        texto = await self.generar(system, mensajes)
        m = re.search(r"\{.*\}", texto, re.DOTALL)
        if not m:
            raise ValueError("El modelo no devolvió JSON")
        return json.loads(m.group(0))

    async def transcribir_imagen(self, datos: bytes, media_type: str) -> str:
        """Extrae el texto/contenido académico de una imagen (RF-18)."""
        raise NotImplementedError("Este modelo no soporta imágenes")

    @abstractmethod
    def generar_stream(self, system: str, mensajes: list[dict]) -> AsyncIterator[str]:
        """Igual que generar(), pero regresa el texto en pedazos conforme se genera."""
        ...
