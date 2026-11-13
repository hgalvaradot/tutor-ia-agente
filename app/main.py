"""Microservicio del Agente de IA — iaTutorEDU.

Correr con:  uvicorn app.main:app --reload
Documentación interactiva:  http://localhost:8000/docs
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.llm import estrategia_principal
from app.rag.retriever import retriever
from app.routers import archivos, chat, generadores

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="iaTutorEDU — Agente de IA", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.FRONTEND_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(generadores.router)
app.include_router(archivos.router)


@app.get("/health", tags=["Sistema"])
async def health():
    return {
        "status": "ok",
        "modelo": estrategia_principal.nombre,
        "fragmentos_en_base": len(retriever.fragmentos),
    }
