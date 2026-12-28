# ---- Stadio 1: dipendenze, progetto e modello di embedding ----
FROM python:3.12-slim-bookworm AS costruzione
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never FASTEMBED_CACHE_PATH=/modelli
WORKDIR /app

# Prima solo le dipendenze: questo strato resta in cache finché non cambiano
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY README.md ./
COPY src ./src
RUN uv sync --locked --no-dev --no-editable

# Il modello entra nell'immagine (circa 500 MB): l'avvio non dipende da internet
RUN .venv/bin/python -c "from ccnl_assistant.embeddings import EmbedderE5; EmbedderE5()"

# ---- Stadio 2: immagine finale, senza uv e senza sorgenti ----
FROM python:3.12-slim-bookworm
WORKDIR /app
RUN useradd --create-home app
COPY --from=costruzione /app/.venv ./.venv
COPY --from=costruzione --chown=app /modelli /modelli
COPY data ./data
ENV PATH="/app/.venv/bin:$PATH" FASTEMBED_CACHE_PATH=/modelli HF_HUB_OFFLINE=1
USER app

EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=60s \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/salute')"]
# exec: uvicorn riceve direttamente il segnale di stop di Docker
CMD ["sh", "-c", "python -m ccnl_assistant.load && exec uvicorn ccnl_assistant.api:app --host 0.0.0.0 --port 8000"]
