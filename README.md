# iaTutorEDU — Microservicio del Agente de IA (FastAPI + Claude)

Implementa lo diseñado en el Entregable 3: canalización **Pipes & Filters** (5 filtros), patrón **Strategy** para el modelo y los endpoints de la sección 8.2.

## 1. Instalar (una sola vez)

```bash
cd tutor-ia-agente
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copia `.env.example` como `.env` y pon tu API key de https://console.anthropic.com
(si no pones key, arranca en modo **mock**: responde texto falso pero todo lo demás funciona).

## 2. Correr

```bash
uvicorn app.main:app --reload
```

- API: http://localhost:8000
- Documentación automática (puedes probar desde ahí también): http://localhost:8000/docs

## 3. Probar en Insomnia

1. Insomnia → **Import** → selecciona `insomnia_tutor_ia.json`.
2. Ya trae el entorno (`base_url`, `estudiante_id`) y 15 peticiones listas (00 = login en el admin, 13 = streaming, 14 = chat con token).
3. Corre la **02**, copia el `id_historial` de la respuesta y pégalo en la 03, 08 y 09.

**Autenticación:** el agente valida el JWT que entrega el Microservicio Administrativo
(`POST :8080/api/v1/auth/login`) usando el mismo `JWT_SECRET`. Se manda como `Authorization: Bearer <token>`.
Para probar sin login, las peticiones traen `X-Estudiante-Id` (se desactiva con `PERMITIR_HEADER_DEV=false`).
Con login: corre la **00**, copia el `accessToken` en la variable `token` del entorno y usa la **14**.

La guía para el equipo de frontend y administrativo está en **`INTEGRACION.md`**.

## 4. Estructura

```
app/
├── main.py              # arranca FastAPI, CORS para el Angular
├── config.py            # lee el .env
├── schemas.py           # JSON de entrada/salida (contrato con el frontend)
├── deps.py              # valida el JWT del Microservicio Administrativo
├── llm/                 # PATRÓN STRATEGY
│   ├── base.py          #   IAgentModelStrategy (interfaz)
│   ├── claude.py        #   ClaudeStrategy
│   └── mock.py          #   MockStrategy (pruebas + fallback RNF-10)
├── pipeline/filtros.py  # PIPES & FILTERS: Moderación → RAG → Personalización → Inferencia → Post-proceso
├── rag/retriever.py     # búsqueda en data/conocimiento (luego: ChromaDB)
├── storage/historial.py # historial en SQLite, data/historial.db (luego: MongoDB)
└── routers/             # endpoints
data/conocimiento/       # material académico (.md, primera línea "materia: X")
```

## 5. Endpoints

| Método | Ruta | RF |
|---|---|---|
| POST | `/api/v1/ia/chat/mensaje` | RF-15 |
| POST | `/api/v1/ia/chat/stream` (respuesta en tiempo real) | RF-15, RNF-02 |
| GET | `/api/v1/ia/chat/historial?buscar=` | RF-17 |
| GET | `/api/v1/ia/chat/historial/{id}` | RF-17 |
| DELETE | `/api/v1/ia/chat/historial/{id}` | RF-17 |
| POST | `/api/v1/ia/ejercicios/generar` | RF-09 |
| POST | `/api/v1/ia/evaluaciones/quiz` | RF-14 |
| POST | `/api/v1/ia/archivos/analizar` (multipart, campo `file`: pdf, txt, md, docx, png, jpg) | RF-18 |

Respuesta del chat:
```json
{
  "id_historial": "e841eefc",
  "respuesta": "La derivada mide...",
  "fuentes": [{"titulo": "calculo_derivadas", "fragmento_id": "calculo_derivadas#0"}],
  "confianza": 1.0,
  "escalar_a_humano": false,
  "bloqueado": false
}
```
Si `escalar_a_humano` es `true`, el frontend debe mostrar el botón "Hablar con un tutor humano".

### Streaming (para que el texto vaya apareciendo como en ChatGPT)

`POST /api/v1/ia/chat/stream` recibe el mismo JSON que `/mensaje` y responde con eventos:
```
data: {"tipo": "texto", "contenido": "La derivada "}
data: {"tipo": "texto", "contenido": "mide la razón..."}
data: {"tipo": "fin", "id_historial": "...", "fuentes": [...], "confianza": 1.0, "escalar_a_humano": false, "bloqueado": false}
```
En Angular (EventSource no soporta POST, por eso se usa fetch):
```ts
async enviarStream(pregunta: string, idHistorial: string | null, onTexto: (t: string) => void) {
  const resp = await fetch('http://localhost:8000/api/v1/ia/chat/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Estudiante-Id': 'alumno-1' },
    body: JSON.stringify({ pregunta, id_historial: idHistorial }),
  });
  const reader = resp.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = '', fin: any = null;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const partes = buffer.split('\n\n');
    buffer = partes.pop()!;
    for (const p of partes) {
      if (!p.startsWith('data: ')) continue;
      const ev = JSON.parse(p.slice(6));
      if (ev.tipo === 'texto') onTexto(ev.contenido);
      else fin = ev;   // id_historial, fuentes, escalar_a_humano...
    }
  }
  return fin;
}
```
Si se complica, el frontend puede usar `/mensaje` normal y no pasa nada.

## 6. Pruebas automáticas

```bash
pytest -v
```
23 pruebas en modo mock (no gastan créditos): moderación, RAG, historial, permisos entre alumnos, streaming, JWT del admin (válido, vencido, mal firmado, rol incorrecto), archivos (PDF, TXT, DOCX, imagen), ejercicios y quiz.

## 7. Siguientes fases

1. **Hecho**: canalización, endpoints, historial persistente, streaming, JWT del admin, pruebas.
2. Cambiar `retriever.py` por ChromaDB con embeddings.
3. Cambiar `historial.py` por MongoDB.
4. Perfil real del estudiante desde el administrativo (endpoints `/internal/*` de su Fase 6).
5. Publicar eventos en RabbitMQ (`TutorHumanoSolicitado`, `PreguntaRespondida`).
