"""Endpoints del chat: RF-15 (responder) y RF-17 (historial)."""
import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.deps import estudiante_actual, perfil_estudiante
from app.llm import estrategia_principal, estrategia_respaldo
from app.pipeline.filtros import Contexto, filtro_post, pipeline_chat, pipeline_previo
from app.schemas import (Conversacion, ConversacionResumen, Fuente, MensajeRequest,
                         MensajeResponse)
from app.storage.historial import historial_store

router = APIRouter(prefix="/api/v1/ia/chat", tags=["Chat"])
log = logging.getLogger("chat")
ETIQUETA = "[ESCALAR]"


@router.post("/mensaje", response_model=MensajeResponse)
async def enviar_mensaje(body: MensajeRequest, id_est: str = Depends(estudiante_actual)):
    # 1. Obtener o crear la conversación
    if body.id_historial:
        conv = historial_store.obtener(body.id_historial, id_est)
        if not conv:
            raise HTTPException(404, "Conversación no encontrada")
    else:
        conv = historial_store.crear(id_est, body.pregunta)

    # 2. Pasar por la canalización
    ctx = Contexto(
        id_estudiante=id_est,
        pregunta=body.pregunta,
        materia=body.materia,
        historial=[{"role": m.rol, "content": m.contenido} for m in conv.mensajes],
        perfil=perfil_estudiante(id_est),
    )
    ctx = await pipeline_chat.ejecutar(ctx)

    # 3. Guardar en historial
    historial_store.agregar_mensaje(conv, "user", body.pregunta)
    historial_store.agregar_mensaje(conv, "assistant", ctx.respuesta)

    return MensajeResponse(
        id_historial=conv.id_historial,
        respuesta=ctx.respuesta,
        fuentes=[Fuente(titulo=f.titulo, fragmento_id=f.id) for f in ctx.fragmentos],
        confianza=ctx.confianza,
        escalar_a_humano=ctx.escalar_a_humano,
        bloqueado=ctx.bloqueado,
    )


@router.post("/stream")
async def enviar_mensaje_stream(body: MensajeRequest, id_est: str = Depends(estudiante_actual)):
    """Igual que /mensaje pero la respuesta llega en pedazos (Server-Sent Events).

    Cumple RNF-02: la primera palabra aparece en cuanto Claude la genera.
    Eventos:
      data: {"tipo": "texto", "contenido": "..."}       (muchos)
      data: {"tipo": "fin", "id_historial": ..., "fuentes": [...], ...}  (uno al final)
    """
    if body.id_historial:
        conv = historial_store.obtener(body.id_historial, id_est)
        if not conv:
            raise HTTPException(404, "Conversación no encontrada")
    else:
        conv = historial_store.crear(id_est, body.pregunta)

    ctx = Contexto(
        id_estudiante=id_est, pregunta=body.pregunta, materia=body.materia,
        historial=[{"role": m.rol, "content": m.contenido} for m in conv.mensajes],
        perfil=perfil_estudiante(id_est),
    )
    ctx = await pipeline_previo.ejecutar(ctx)

    def sse(datos: dict) -> str:
        return f"data: {json.dumps(datos, ensure_ascii=False)}\n\n"

    async def eventos():
        completo = ""
        if ctx.detener:  # bloqueado por moderación
            yield sse({"tipo": "texto", "contenido": ctx.respuesta})
        else:
            mensajes = ctx.historial[-10:] + [{"role": "user", "content": ctx.pregunta}]
            pendiente = ""
            try:
                async for pedazo in estrategia_principal.generar_stream(ctx.system_prompt, mensajes):
                    completo += pedazo
                    pendiente = (pendiente + pedazo).replace(ETIQUETA, "")
                    # no mandar al cliente un pedazo de "[ESCALAR]" a medias
                    corte = pendiente.rfind("[")
                    if corte != -1 and ETIQUETA.startswith(pendiente[corte:]):
                        listo, pendiente = pendiente[:corte], pendiente[corte:]
                    else:
                        listo, pendiente = pendiente, ""
                    if listo:
                        yield sse({"tipo": "texto", "contenido": listo})
            except Exception as e:  # RNF-10
                log.error("Fallo el streaming: %s", e)
                if not completo:
                    completo = await estrategia_respaldo.generar(ctx.system_prompt, mensajes)
                    pendiente = completo.replace(ETIQUETA, "")
                ctx.confianza = 0.3
            if pendiente.replace(ETIQUETA, ""):
                yield sse({"tipo": "texto", "contenido": pendiente.replace(ETIQUETA, "")})
            ctx.respuesta = completo
            await filtro_post.procesar(ctx)

        historial_store.agregar_mensaje(conv, "user", body.pregunta)
        historial_store.agregar_mensaje(conv, "assistant", ctx.respuesta)
        yield sse({
            "tipo": "fin",
            "id_historial": conv.id_historial,
            "fuentes": [{"titulo": f.titulo, "fragmento_id": f.id} for f in ctx.fragmentos],
            "confianza": ctx.confianza,
            "escalar_a_humano": ctx.escalar_a_humano,
            "bloqueado": ctx.bloqueado,
        })

    return StreamingResponse(eventos(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@router.get("/historial", response_model=list[ConversacionResumen])
async def listar_historial(buscar: str | None = None, id_est: str = Depends(estudiante_actual)):
    return historial_store.listar(id_est, buscar)


@router.get("/historial/{id_historial}", response_model=Conversacion)
async def ver_conversacion(id_historial: str, id_est: str = Depends(estudiante_actual)):
    conv = historial_store.obtener(id_historial, id_est)
    if not conv:
        raise HTTPException(404, "Conversación no encontrada")
    return conv


@router.delete("/historial/{id_historial}", status_code=204)
async def eliminar_conversacion(id_historial: str, id_est: str = Depends(estudiante_actual)):
    if not historial_store.eliminar(id_historial, id_est):
        raise HTTPException(404, "Conversación no encontrada")
