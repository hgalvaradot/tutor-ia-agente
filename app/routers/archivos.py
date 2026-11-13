"""RF-18: el alumno sube un archivo y se indexa SOLO para él.

Acepta los mismos formatos que el frontend permite adjuntar:
.pdf, .txt, .md, .docx, .png, .jpg, .jpeg
(.doc antiguo no se puede leer: se pide guardarlo como .docx o PDF).
"""
import io

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pypdf import PdfReader

from app import config
from app.deps import estudiante_actual
from app.llm import estrategia_principal
from app.rag.retriever import retriever
from app.schemas import ArchivoResponse

router = APIRouter(prefix="/api/v1/ia/archivos", tags=["Archivos"])

IMAGENES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
PERMITIDOS = {".pdf", ".txt", ".md", ".docx", *IMAGENES}


async def extraer_texto(nombre: str, ext: str, contenido: bytes) -> str:
    if ext == ".pdf":
        lector = PdfReader(io.BytesIO(contenido))
        return "\n".join(p.extract_text() or "" for p in lector.pages)
    if ext == ".docx":
        from docx import Document
        doc = Document(io.BytesIO(contenido))
        partes = [p.text for p in doc.paragraphs]
        for tabla in doc.tables:
            for fila in tabla.rows:
                partes.append(" | ".join(c.text for c in fila.cells))
        return "\n".join(partes)
    if ext in IMAGENES:
        try:
            return await estrategia_principal.transcribir_imagen(contenido, IMAGENES[ext])
        except Exception as e:
            raise HTTPException(502, f"No se pudo leer la imagen: {e}")
    return contenido.decode("utf-8", errors="ignore")


@router.post("/analizar", response_model=ArchivoResponse, status_code=202)
async def analizar_archivo(file: UploadFile = File(...), id_est: str = Depends(estudiante_actual)):
    nombre = file.filename or "archivo"
    ext = "." + nombre.rsplit(".", 1)[-1].lower() if "." in nombre else ""
    if ext == ".doc":
        raise HTTPException(415, "El formato .doc antiguo no se puede leer. Guárdalo como .docx o PDF.")
    if ext not in PERMITIDOS:
        raise HTTPException(415, f"Formato no soportado. Permitidos: {', '.join(sorted(PERMITIDOS))}")

    contenido = await file.read()
    if len(contenido) > config.MAX_TAMANO_ARCHIVO_MB * 1024 * 1024:
        raise HTTPException(413, f"Máximo {config.MAX_TAMANO_ARCHIVO_MB} MB")

    try:
        texto = await extraer_texto(nombre, ext, contenido)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, "El archivo está dañado o no se pudo leer")

    if not texto.strip():
        raise HTTPException(422, "No se pudo extraer texto del archivo")

    n = retriever.agregar(titulo=nombre, materia="Archivo del alumno", texto=texto, dueno=id_est)
    return ArchivoResponse(nombre=nombre, caracteres_extraidos=len(texto), fragmentos_indexados=n,
                           mensaje="Archivo indexado. Ya puedes preguntar sobre su contenido.")
