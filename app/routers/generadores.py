"""RF-09 (ejercicios) y RF-14 (quiz).

Se usa salida estructurada (tool use de Claude con un JSON Schema): la API
garantiza el formato, así el JSON no se rompe por comillas o comas.
"""
import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import ValidationError

from app.deps import estudiante_actual
from app.llm import estrategia_principal
from app.schemas import (EjerciciosRequest, EjerciciosResponse, QuizRequest,
                         QuizResponse)

router = APIRouter(prefix="/api/v1/ia", tags=["Ejercicios y Quiz"])
log = logging.getLogger("generadores")

ESQUEMA_EJERCICIOS = {
    "type": "object",
    "properties": {
        "ejercicios": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "titulo": {"type": "string", "description": "Título corto"},
                    "enunciado": {"type": "string"},
                    "pista": {"type": "string"},
                    "solucion": {"type": "string", "description": "Solución explicada paso a paso"},
                },
                "required": ["titulo", "enunciado", "pista", "solucion"],
            },
        }
    },
    "required": ["ejercicios"],
}

ESQUEMA_QUIZ = {
    "type": "object",
    "properties": {
        "preguntas": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "pregunta": {"type": "string"},
                    "opciones": {"type": "array", "items": {"type": "string"},
                                 "minItems": 4, "maxItems": 4},
                    "respuesta_correcta": {"type": "integer", "minimum": 0, "maximum": 3,
                                           "description": "Índice (0-3) de la opción correcta"},
                    "explicacion": {"type": "string"},
                },
                "required": ["pregunta", "opciones", "respuesta_correcta", "explicacion"],
            },
        }
    },
    "required": ["preguntas"],
}

REGLA_FORMULAS = "Escribe las fórmulas en texto plano (ej. f'(x) = 3x², lim (x→2)), sin LaTeX."


async def _generar_con_reintento(system: str, prompt: str, nombre: str, esquema: dict) -> dict:
    """Un reintento si la primera respuesta no sirve."""
    ultimo_error = None
    for intento in range(2):
        try:
            return await estrategia_principal.generar_json(
                system, [{"role": "user", "content": prompt}], nombre, esquema)
        except Exception as e:
            ultimo_error = e
            log.warning("Intento %d de %s falló: %s", intento + 1, nombre, e)
    raise HTTPException(502, f"El modelo no devolvió un resultado válido: {ultimo_error}")


@router.post("/ejercicios/generar", response_model=EjerciciosResponse)
async def generar_ejercicios(body: EjerciciosRequest, _: str = Depends(estudiante_actual)):
    system = ("Eres un generador de ejercicios para bachillerato en México. FORMATO_JSON_EJERCICIOS. "
              + REGLA_FORMULAS)
    prompt = (f"Genera exactamente {body.cantidad} ejercicios de {body.materia}, tema: {body.tema}, "
              f"nivel {body.nivel}. Variados y con dificultad progresiva.")
    datos = await _generar_con_reintento(system, prompt, "entregar_ejercicios", ESQUEMA_EJERCICIOS)
    try:
        return EjerciciosResponse(materia=body.materia, tema=body.tema, ejercicios=datos["ejercicios"])
    except (KeyError, ValidationError) as e:
        raise HTTPException(502, f"Ejercicios con formato inválido: {e}")


@router.post("/evaluaciones/quiz", response_model=QuizResponse)
async def generar_quiz(body: QuizRequest, _: str = Depends(estudiante_actual)):
    system = ("Eres un generador de quizzes de opción múltiple para bachillerato en México. "
              "FORMATO_JSON_QUIZ. Cada pregunta tiene exactamente 4 opciones y una sola correcta. "
              "Varía la posición de la respuesta correcta. " + REGLA_FORMULAS)
    tema = f", tema: {body.tema}" if body.tema else ""
    prompt = f"Crea un quiz de exactamente {body.preguntas} preguntas de {body.materia}{tema}."
    datos = await _generar_con_reintento(system, prompt, "entregar_quiz", ESQUEMA_QUIZ)
    try:
        return QuizResponse(materia=body.materia, preguntas=datos["preguntas"])
    except (KeyError, ValidationError) as e:
        raise HTTPException(502, f"Quiz con formato inválido: {e}")
