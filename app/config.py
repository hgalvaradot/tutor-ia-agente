"""Configuración leída del archivo .env"""
import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1024"))

# "claude" usa la API real; "mock" responde sin gastar créditos (útil para probar en Insomnia)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "mock" if not ANTHROPIC_API_KEY else "claude")

# Límites definidos en el Entregable 3 (Diseño de E/S)
MAX_CARACTERES_PREGUNTA = 1000
MAX_TAMANO_ARCHIVO_MB = 10
TOP_K_FRAGMENTOS = 3
# Archivos del alumno hasta este tamaño se mandan completos a Claude (~3-4 páginas)
MAX_CARACTERES_ARCHIVO_COMPLETO = 12000

# Origen del frontend en Angular (para CORS)
FRONTEND_ORIGINS = os.getenv("FRONTEND_ORIGINS", "http://localhost:4200").split(",")

# JWT del Microservicio Administrativo (mismo valor que su JWT_SECRET)
JWT_SECRET = os.getenv("JWT_SECRET", "")
JWT_ISSUER = os.getenv("JWT_ISSUER", "iatutoreduadmin")
# Permite X-Estudiante-Id para pruebas en Insomnia (poner false en producción)
PERMITIR_HEADER_DEV = os.getenv("PERMITIR_HEADER_DEV", "true").lower() == "true"

# Ruta del archivo SQLite del historial (vacío = data/historial.db)
HISTORIAL_DB = os.getenv("HISTORIAL_DB", "")
