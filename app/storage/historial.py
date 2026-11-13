"""Historial de chat (RF-17) guardado en SQLite (data/historial.db).

No se borra al reiniciar el servidor. SQLite viene incluido en Python,
no hay que instalar nada. Fase 2: cambiar por MongoDB conservando los
mismos métodos.
"""
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

from app import config
from app.schemas import Conversacion, Mensaje

DB_PATH = Path(config.HISTORIAL_DB) if config.HISTORIAL_DB else \
    Path(__file__).resolve().parents[2] / "data" / "historial.db"


class HistorialStore:
    def __init__(self, db_path: Path | str = DB_PATH):
        self.con = sqlite3.connect(str(db_path), check_same_thread=False)
        self.con.execute("PRAGMA foreign_keys = ON")
        self.con.executescript("""
            CREATE TABLE IF NOT EXISTS conversacion (
                id_historial TEXT PRIMARY KEY,
                id_estudiante TEXT NOT NULL,
                titulo TEXT NOT NULL,
                ultima_actualizacion TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS mensaje (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_historial TEXT NOT NULL REFERENCES conversacion(id_historial) ON DELETE CASCADE,
                rol TEXT NOT NULL,
                contenido TEXT NOT NULL,
                fecha TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_conv_est ON conversacion(id_estudiante);
        """)
        self.con.commit()

    # ---------------------------------------------------------------
    def crear(self, id_estudiante: str, primera_pregunta: str) -> Conversacion:
        conv = Conversacion(id_historial=uuid.uuid4().hex[:8], id_estudiante=id_estudiante,
                            titulo=primera_pregunta[:50], ultima_actualizacion=datetime.now())
        self.con.execute("INSERT INTO conversacion VALUES (?,?,?,?)",
                         (conv.id_historial, id_estudiante, conv.titulo,
                          conv.ultima_actualizacion.isoformat()))
        self.con.commit()
        return conv

    def obtener(self, id_historial: str, id_estudiante: str) -> Conversacion | None:
        fila = self.con.execute(
            "SELECT id_historial, id_estudiante, titulo, ultima_actualizacion FROM conversacion "
            "WHERE id_historial=? AND id_estudiante=?", (id_historial, id_estudiante)).fetchone()
        if not fila:
            return None
        msgs = self.con.execute(
            "SELECT rol, contenido, fecha FROM mensaje WHERE id_historial=? ORDER BY id",
            (id_historial,)).fetchall()
        return Conversacion(
            id_historial=fila[0], id_estudiante=fila[1], titulo=fila[2],
            ultima_actualizacion=datetime.fromisoformat(fila[3]),
            mensajes=[Mensaje(rol=r, contenido=c, fecha=datetime.fromisoformat(f)) for r, c, f in msgs],
        )

    def agregar_mensaje(self, conv: Conversacion, rol: str, contenido: str):
        ahora = datetime.now()
        self.con.execute("INSERT INTO mensaje (id_historial, rol, contenido, fecha) VALUES (?,?,?,?)",
                         (conv.id_historial, rol, contenido, ahora.isoformat()))
        self.con.execute("UPDATE conversacion SET ultima_actualizacion=? WHERE id_historial=?",
                         (ahora.isoformat(), conv.id_historial))
        self.con.commit()
        conv.mensajes.append(Mensaje(rol=rol, contenido=contenido, fecha=ahora))
        conv.ultima_actualizacion = ahora

    def listar(self, id_estudiante: str, buscar: str | None = None) -> list[Conversacion]:
        sql = ("SELECT DISTINCT c.id_historial, c.id_estudiante, c.titulo, c.ultima_actualizacion "
               "FROM conversacion c LEFT JOIN mensaje m ON m.id_historial = c.id_historial "
               "WHERE c.id_estudiante=?")
        params: list = [id_estudiante]
        if buscar:
            sql += " AND (c.titulo LIKE ? OR m.contenido LIKE ?)"
            params += [f"%{buscar}%", f"%{buscar}%"]
        sql += " ORDER BY c.ultima_actualizacion DESC"
        return [Conversacion(id_historial=a, id_estudiante=b, titulo=c,
                             ultima_actualizacion=datetime.fromisoformat(d))
                for a, b, c, d in self.con.execute(sql, params).fetchall()]

    def eliminar(self, id_historial: str, id_estudiante: str) -> bool:
        cur = self.con.execute("DELETE FROM conversacion WHERE id_historial=? AND id_estudiante=?",
                               (id_historial, id_estudiante))
        self.con.commit()
        return cur.rowcount > 0


historial_store = HistorialStore()
