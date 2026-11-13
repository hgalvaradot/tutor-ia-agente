"""Estrategia falsa: responde sin llamar a ninguna API.

Sirve para probar endpoints en Insomnia sin gastar créditos y como
respaldo (fallback, RNF-10) si Claude no responde.
"""
import json

from app.llm.base import IAgentModelStrategy


class MockStrategy(IAgentModelStrategy):
    nombre = "mock"

    async def generar(self, system: str, mensajes: list[dict]) -> str:
        ultima = mensajes[-1]["content"]
        if "FORMATO_JSON_EJERCICIOS" in system:
            return json.dumps({"ejercicios": [
                {"titulo": "Ejercicio 1 (mock)", "enunciado": "Ejercicio de prueba (mock)", "pista": "Pista de prueba",
                 "solucion": "Solución de prueba"}
            ]})
        if "FORMATO_JSON_QUIZ" in system:
            return json.dumps({"preguntas": [
                {"pregunta": "¿Cuánto es 2 + 2? (mock)", "opciones": ["3", "4", "5", "22"],
                 "respuesta_correcta": 1, "explicacion": "2 + 2 = 4"}
            ]})
        return f"[MOCK] Recibí tu pregunta: «{ultima[:200]}». Configura ANTHROPIC_API_KEY para respuestas reales."

    async def transcribir_imagen(self, datos: bytes, media_type: str) -> str:
        return f"[MOCK] Transcripción simulada de una imagen ({media_type}, {len(datos)} bytes)."

    async def generar_stream(self, system: str, mensajes: list[dict]):
        import asyncio
        texto = await self.generar(system, mensajes)
        for palabra in texto.split(" "):
            await asyncio.sleep(0.03)
            yield palabra + " "
