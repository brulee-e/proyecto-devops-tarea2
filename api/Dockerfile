# Imagen liviana de Python para la API Flask
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primero dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY tests/ ./tests/

# No correr como root dentro del contenedor
RUN useradd --create-home appuser && mkdir -p /app/logs && chown -R appuser /app
USER appuser

# Puerto interno: NO se publica al host
EXPOSE 5000

# slim no trae curl, asi que el healthcheck usa python
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

CMD ["gunicorn", "--chdir", "src", "--bind", "0.0.0.0:5000", "--workers", "2", \
     "--access-logfile", "-", "app:app"]
