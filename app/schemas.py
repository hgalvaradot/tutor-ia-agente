"""Modelos de entrada/salida (lo que el frontend manda y recibe en JSON)."""
from datetime import datetime
from pydantic import BaseModel, Field


# ---------- Chat (RF-15, RF-17) ----------
class MensajeRequest(BaseModel):
    id_historial: str | None = Field(None, description="Si es None se crea una conversación nueva")
    pregunta: str = Field(..., min_length=1, max_length=1000)
    materia: str | None = Field(None, examples=["Matemáticas"])


class Fuente(BaseModel):
    titulo: str
    fragmento_id: str


class MensajeResponse(BaseModel):
    id_historial: str
    respuesta: str
    fuentes: list[Fuente] = []
    confianza: float
    escalar_a_humano: bool
    bloqueado: bool = False


class Mensaje(BaseModel):
    rol: str  # "user" | "assistant"
    contenido: str
    fecha: datetime


class Conversacion(BaseModel):
    id_historial: str
    id_estudiante: str
    titulo: str
    ultima_actualizacion: datetime
    mensajes: list[Mensaje] = []


class ConversacionResumen(BaseModel):
    id_historial: str
    titulo: str
    ultima_actualizacion: datetime


# ---------- Ejercicios (RF-09) ----------
class EjerciciosRequest(BaseModel):
    materia: str
    tema: str
    nivel: str = "básico"
    cantidad: int = Field(5, ge=1, le=10)


class Ejercicio(BaseModel):
    titulo: str = ""
    enunciado: str
    pista: str
    solucion: str


class EjerciciosResponse(BaseModel):
    materia: str
    tema: str
    ejercicios: list[Ejercicio]


# ---------- Quiz (RF-14) ----------
class QuizRequest(BaseModel):
    materia: str
    tema: str | None = None
    preguntas: int = Field(5, ge=1, le=15)


class PreguntaQuiz(BaseModel):
    pregunta: str
    opciones: list[str]
    respuesta_correcta: int  # índice dentro de opciones
    explicacion: str


class QuizResponse(BaseModel):
    materia: str
    preguntas: list[PreguntaQuiz]


# ---------- Archivos (RF-18) ----------
class ArchivoResponse(BaseModel):
    nombre: str
    caracteres_extraidos: int
    fragmentos_indexados: int
    mensaje: str
