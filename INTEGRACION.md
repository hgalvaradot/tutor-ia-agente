# Integración con el Microservicio del Agente de IA

Guía para el equipo de **frontend (Angular)** y **administrativo (Spring Boot)**.
El agente corre en `http://localhost:8000`. Documentación interactiva: `http://localhost:8000/docs`.

---

## 1. Autenticación (el mismo token del administrativo)

El alumno inicia sesión **una sola vez** en el administrativo y el mismo token sirve para el agente.

```
1. Angular  → POST http://localhost:8080/api/v1/auth/login  { email, password }
2. Admin    → { accessToken, tokenType: "Bearer", expiresIn, user }
3. Angular  → guarda accessToken
4. Angular  → POST http://localhost:8000/api/v1/ia/chat/mensaje
              Authorization: Bearer <accessToken>
5. Agente   → valida el token con el mismo JWT_SECRET (HS256, issuer "iatutoreduadmin")
```

- El agente usa el `sub` del token (**id de usuario**) para separar conversaciones y archivos de cada alumno.
- Roles permitidos: `ESTUDIANTE` y `ADMIN`. Otro rol recibe **403**.
- Token vencido, mal firmado o de otro emisor: **401**. El frontend debe mandar al login.

### Para el administrativo
- **Mismo `JWT_SECRET`** en los dos servicios (variable de entorno, mínimo 32 caracteres).
- **CORS:** el administrativo todavía no tiene CORS, así que el login desde `http://localhost:4200` va a ser bloqueado por el navegador. El agente ya permite ese origen.

### Para pruebas sin login
Mientras no esté el login, se puede mandar `X-Estudiante-Id: <cualquier id>` en lugar del token.
Se desactiva con `PERMITIR_HEADER_DEV=false`.

---

## 2. Endpoints

Todos requieren `Authorization: Bearer <token>`. Errores: `{ "detail": "mensaje" }`.

### 2.1 Chat — RF-15
`POST /api/v1/ia/chat/mensaje`
```json
// petición (id_historial: null para conversación nueva)
{ "pregunta": "¿Qué es una derivada?", "materia": "Cálculo diferencial", "id_historial": null }

// respuesta 200
{
  "id_historial": "e841eefc",
  "respuesta": "La derivada mide la razón de cambio... (Fuente: calculo_derivadas)",
  "fuentes": [{ "titulo": "calculo_derivadas", "fragmento_id": "calculo_derivadas#0" }],
  "confianza": 1.0,
  "escalar_a_humano": false,
  "bloqueado": false
}
```
- `pregunta`: 1 a 1000 caracteres (igual que el `maxlength` del textarea).
- Guardar `id_historial` y mandarlo en los siguientes mensajes para continuar la conversación.
- `escalar_a_humano: true` → mostrar el botón **"Hablar con un tutor"** (lleva a Reservar tutoría).
- `bloqueado: true` → la moderación rechazó el mensaje; `respuesta` trae el aviso para el alumno.

### 2.2 Chat con streaming — RF-15, RNF-02
`POST /api/v1/ia/chat/stream`: mismo JSON de entrada. La respuesta llega por partes (Server-Sent Events):
```
data: {"tipo": "texto", "contenido": "La derivada "}
data: {"tipo": "texto", "contenido": "mide la razón..."}
data: {"tipo": "fin", "id_historial": "...", "fuentes": [...], "confianza": 1.0, "escalar_a_humano": false, "bloqueado": false}
```
Es opcional: si se complica, con `/mensaje` basta.

### 2.3 Historial — RF-17
| Método | Ruta | Respuesta |
|---|---|---|
| GET | `/api/v1/ia/chat/historial?buscar=texto` | `[{ id_historial, titulo, ultima_actualizacion }]`, más reciente primero |
| GET | `/api/v1/ia/chat/historial/{id}` | `{ id_historial, titulo, ultima_actualizacion, mensajes: [{ rol: "user"\|"assistant", contenido, fecha }] }` |
| DELETE | `/api/v1/ia/chat/historial/{id}` | 204 |

El historial queda guardado en el servidor por alumno, ya no depende del `localStorage` del navegador.

### 2.4 Ejercicios — RF-09
`POST /api/v1/ia/ejercicios/generar`
```json
{ "materia": "Cálculo diferencial", "tema": "Límites y continuidad", "nivel": "Intermedia", "cantidad": 5 }
```
`cantidad`: 1 a 10. `nivel` acepta `Básica`, `Intermedia` o `Avanzada`.
```json
{ "materia": "...", "tema": "...",
  "ejercicios": [{ "titulo": "...", "enunciado": "...", "pista": "...", "solucion": "..." }] }
```
Equivalencia con la interfaz `Exercise` del front: `title ← titulo`, `instruction ← enunciado`; `pista` y `solucion` son nuevos (útiles para "ver pista" y "ver solución").

### 2.5 Quiz — RF-14
`POST /api/v1/ia/evaluaciones/quiz`
```json
{ "materia": "Física", "tema": "Leyes de Newton", "preguntas": 5 }
```
```json
{ "materia": "Física",
  "preguntas": [{ "pregunta": "...", "opciones": ["A","B","C","D"], "respuesta_correcta": 1, "explicacion": "..." }] }
```
Equivalencia con la interfaz `Question` del front: `prompt ← pregunta`, `options ← opciones`, `correctOption ← respuesta_correcta`, `explanation ← explicacion`.
El resultado se puede registrar en el administrativo con `POST /api/v1/academic/evaluations/{studentId}`.

### 2.6 Archivos — RF-18
`POST /api/v1/ia/archivos/analizar` (multipart/form-data, campo **`file`**)

Formatos: `.pdf .txt .md .docx .png .jpg .jpeg` (máximo 10 MB). El `.doc` antiguo responde 415 con la indicación de guardarlo como .docx o PDF.
```json
// 202
{ "nombre": "apuntes.pdf", "caracteres_extraidos": 5230, "fragmentos_indexados": 8,
  "mensaje": "Archivo indexado. Ya puedes preguntar sobre su contenido." }
```
Después, las preguntas del chat ya usan ese archivo como fuente. Solo lo ve el alumno que lo subió.
Archivos de hasta ~12,000 caracteres (3-4 páginas) se le pasan completos al tutor; los más grandes, por fragmentos. Si el alumno pregunta por "el PDF / el archivo que subí", se usa su archivo más reciente. Subir el mismo archivo otra vez lo reemplaza.

### 2.7 Formato de las respuestas del chat (Markdown + fórmulas)

`respuesta` (y el texto del streaming) viene en **Markdown** con fórmulas en **LaTeX**:
- Negritas `**texto**`, títulos `## Título`, listas `- punto`, saltos `\n`.
- Fórmulas en línea entre `$...$` → `$f'(x) = 3x^2$`
- Fórmulas en bloque entre `$$...$$` → `$$\lim_{h \to 0} \frac{f(x+h) - f(x)}{h}$$`

Si se muestra como texto plano se ven los `**`, `$` y `\frac`. Para mostrarlo bien con **ngx-markdown + KaTeX**:

```bash
npm install ngx-markdown marked katex
```
(si npm marca conflicto de versiones con Angular 22, instalar la versión de `ngx-markdown` que corresponda a esa versión de Angular)

`angular.json` → en `build.options`:
```json
"styles": ["src/styles.css", "node_modules/katex/dist/katex.min.css"],
"scripts": ["node_modules/katex/dist/katex.min.js",
            "node_modules/katex/dist/contrib/auto-render.min.js"]
```

`app.config.ts`:
```ts
import { provideMarkdown } from 'ngx-markdown';
providers: [provideRouter(routes), provideHttpClient(), provideMarkdown()]
```

En el componente del chat:
```ts
import { MarkdownComponent } from 'ngx-markdown';
// imports: [..., MarkdownComponent]

// KaTeX por defecto NO reconoce $...$ de una sola línea; hay que indicarlo:
protected readonly katexOpciones = {
  delimiters: [
    { left: '$$', right: '$$', display: true },
    { left: '$', right: '$', display: false },
  ],
};
```
```html
<!-- en lugar de {{ mensaje.contenido }} -->
<markdown katex [katexOptions]="katexOpciones" [data]="mensaje.contenido"></markdown>
```
Con el streaming funciona igual: se va actualizando `mensaje.contenido` conforme llegan los pedazos.

Los **ejercicios** y el **quiz** vienen en texto plano (sin LaTeX), se pueden mostrar directo.

---

## 3. Ejemplo de servicio en Angular (referencia)

```ts
import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';

const IA = 'http://localhost:8000/api/v1/ia';

export interface RespuestaTutor {
  id_historial: string;
  respuesta: string;
  fuentes: { titulo: string; fragmento_id: string }[];
  confianza: number;
  escalar_a_humano: boolean;
  bloqueado: boolean;
}

@Injectable({ providedIn: 'root' })
export class TutorIaService {
  private http = inject(HttpClient);

  private headers() {
    return new HttpHeaders({ Authorization: `Bearer ${localStorage.getItem('accessToken') ?? ''}` });
  }

  enviar(pregunta: string, idHistorial: string | null, materia?: string) {
    return this.http.post<RespuestaTutor>(`${IA}/chat/mensaje`,
      { pregunta, id_historial: idHistorial, materia }, { headers: this.headers() });
  }

  historial(buscar?: string) {
    return this.http.get<any[]>(`${IA}/chat/historial`,
      { headers: this.headers(), params: buscar ? { buscar } : {} });
  }

  conversacion(id: string) {
    return this.http.get<any>(`${IA}/chat/historial/${id}`, { headers: this.headers() });
  }

  eliminar(id: string) {
    return this.http.delete(`${IA}/chat/historial/${id}`, { headers: this.headers() });
  }

  ejercicios(materia: string, tema: string, nivel: string, cantidad: number) {
    return this.http.post<any>(`${IA}/ejercicios/generar`,
      { materia, tema, nivel, cantidad }, { headers: this.headers() });
  }

  quiz(materia: string, tema: string, preguntas: number) {
    return this.http.post<any>(`${IA}/evaluaciones/quiz`,
      { materia, tema, preguntas }, { headers: this.headers() });
  }

  subirArchivo(archivo: File) {
    const form = new FormData();
    form.append('file', archivo);
    return this.http.post<any>(`${IA}/archivos/analizar`, form, { headers: this.headers() });
  }
}
```
Requiere `provideHttpClient()` en `app.config.ts`.
Para el streaming, ver la función con `fetch` en el README del agente.

---

## 4. Cómo levantar todo en local

| Servicio | Puerto | Comando |
|---|---|---|
| Frontend | 4200 | `ng serve` |
| Administrativo | 8080 | `./mvnw spring-boot:run` (con `JWT_SECRET`, `DB_USERNAME`, `DB_PASSWORD`) |
| Agente IA | 8000 | `uvicorn app.main:app --reload` (con `.env`: `ANTHROPIC_API_KEY`, `JWT_SECRET`) |
