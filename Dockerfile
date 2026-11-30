FROM python:3.12-slim

WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY data/conocimiento ./data/conocimiento
RUN useradd --system agente && chown -R agente /srv/data
USER agente

ENV PORT=8000 PERMITIR_HEADER_DEV=false
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
