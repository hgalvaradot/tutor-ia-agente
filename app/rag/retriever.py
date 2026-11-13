"""Recuperador de contexto (RAG) — versión simple para arrancar.

Fase 1 (esta): búsqueda por coincidencia de palabras sobre los .md de
data/conocimiento. No requiere instalar nada extra.
Fase 2: reemplazar por ChromaDB (embeddings) manteniendo la misma
interfaz `buscar()`, así la canalización no cambia.
"""
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

CARPETA = Path(__file__).resolve().parents[2] / "data" / "conocimiento"
STOPWORDS = {"que", "es", "el", "la", "los", "las", "de", "del", "un", "una", "y", "en",
             "como", "por", "para", "con", "se", "a", "al", "lo", "me", "mi", "cual", "son",
             "donde", "ejemplo", "das", "dame", "explica", "puedes", "quien", "fue", "esta",
             "este", "sobre", "hay", "tiene", "ocurre", "hace", "porque", "cuando"}


@dataclass
class Fragmento:
    id: str
    titulo: str      # fuente
    materia: str
    texto: str
    dueno: str | None = None  # None = material oficial; id_estudiante = archivo del alumno


def _normalizar(t: str) -> set[str]:
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return {w for w in re.findall(r"[a-z0-9]+", t) if w not in STOPWORDS and len(w) > 2}


def _sin_acentos(t: str) -> str:
    t = unicodedata.normalize("NFD", t.strip().lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def _trocear(texto: str, tam: int = 800, traslape: int = 150) -> list[str]:
    """Fragmentación con traslape (Entregable 3, 3.4.2 Ingesta)."""
    partes, i = [], 0
    while i < len(texto):
        partes.append(texto[i:i + tam])
        i += tam - traslape
    return partes


class Retriever:
    def __init__(self):
        self.fragmentos: list[Fragmento] = []
        # Texto completo de los archivos de cada alumno: {id_estudiante: {titulo: texto}}
        self.archivos_alumno: dict[str, dict[str, str]] = {}
        self._cargar_material_oficial()

    def _cargar_material_oficial(self):
        for archivo in sorted(CARPETA.glob("*.md")):
            texto = archivo.read_text(encoding="utf-8")
            # Primera línea: "materia: X"
            materia = "General"
            if texto.startswith("materia:"):
                linea, texto = texto.split("\n", 1)
                materia = linea.split(":", 1)[1].strip()
            self.agregar(archivo.stem, materia, texto)

    def agregar(self, titulo: str, materia: str, texto: str, dueno: str | None = None) -> int:
        if dueno is not None:
            # Si el alumno vuelve a subir el mismo archivo, se reemplaza (sin duplicados)
            self.fragmentos = [f for f in self.fragmentos
                               if not (f.dueno == dueno and f.titulo == titulo)]
            archivos = self.archivos_alumno.setdefault(dueno, {})
            archivos.pop(titulo, None)
            archivos[titulo] = texto  # el último subido queda al final
        trozos = _trocear(texto)
        for n, t in enumerate(trozos):
            self.fragmentos.append(Fragmento(f"{titulo}#{n}", titulo, materia, t, dueno))
        return len(trozos)

    def buscar(self, pregunta: str, id_estudiante: str, materia: str | None = None,
               k: int = 3, umbral: float = 0.15, solo_alumno: bool = False) -> list[Fragmento]:
        q = _normalizar(pregunta)
        if not q:
            return []
        puntuados = []
        for f in self.fragmentos:
            # Filtro por metadatos: material oficial + archivos propios del alumno
            if f.dueno not in (None, id_estudiante):
                continue
            if solo_alumno and f.dueno != id_estudiante:
                continue
            if materia and f.dueno is None and _sin_acentos(f.materia) != _sin_acentos(materia):
                continue
            score = len(q & _normalizar(f.texto + " " + f.titulo)) / len(q)
            if score >= umbral:  # umbral mínimo de similitud
                puntuados.append((score, f))
        puntuados.sort(key=lambda x: x[0], reverse=True)
        return [f for _, f in puntuados[:k]]

    def expandir_archivos_alumno(self, fragmentos: list[Fragmento], id_estudiante: str,
                                 max_caracteres: int) -> list[Fragmento]:
        """Si entre los resultados hay pedazos de un archivo del alumno y el archivo es
        chico, se reemplazan por el archivo completo para que el tutor lo vea entero."""
        resultado, vistos = [], set()
        for f in fragmentos:
            if f.dueno == id_estudiante:
                texto = self.archivos_alumno.get(id_estudiante, {}).get(f.titulo)
                if texto and len(texto) <= max_caracteres:
                    if f.titulo not in vistos:
                        vistos.add(f.titulo)
                        resultado.append(Fragmento(f"{f.titulo}#completo", f.titulo,
                                                   f.materia, texto, f.dueno))
                    continue
            resultado.append(f)
        return resultado

    def ultimo_archivo_alumno(self, id_estudiante: str) -> Fragmento | None:
        """El archivo más reciente del alumno (para '¿qué dice el PDF que subí?')."""
        archivos = self.archivos_alumno.get(id_estudiante)
        if not archivos:
            return None
        titulo = list(archivos)[-1]
        for f in self.fragmentos:
            if f.dueno == id_estudiante and f.titulo == titulo:
                return f
        return None


retriever = Retriever()
