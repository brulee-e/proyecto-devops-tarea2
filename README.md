# Catálogo de documentos — Proyecto DevOps Tarea 2

Solución web local para que una unidad administrativa consulte **una sola versión vigente** de sus documentos (en vez de carpetas compartidas y adjuntos por correo), vea su categoría y verifique que el servicio está funcionando.

```
Navegador ──> frontend (Nginx :8080) ──> api (Flask :5000, solo red interna)
```

| Servicio | Imagen base | Puerto | Responsabilidad |
|---|---|---|---|
| `frontend` | nginx:alpine | 8080 → 80 | Interfaz del catálogo; hace proxy de `/api/*` y `/health` hacia `api:5000` |
| `api` | python:3.12-slim (Flask + gunicorn) | 5000 (interno, no publicado) | `/health`, `/api/documentos`, `/api/documentos?categoria=X`, `/api/documentos/<codigo>` |

## Requisitos

- Docker Desktop con Docker Compose v2.24 o superior (`docker compose version`)
- Git
- (Opcional) Python 3.12 para correr las pruebas sin Docker

## Estructura

```
proyecto-devops-tarea2/
├── frontend/ # Dockerfile, nginx/default.conf.template, src/ (HTML, JS, CSS)
├── api/ # Dockerfile, requirements.txt, src/ (Flask), tests/ (pytest)
├── config/ # configuración complementaria (trivy.yaml)
├── .github/workflows/ci-pipeline.yml
├── compose.yaml
├── .env.example
├── .gitignore
├── evidencias/ # capturas del funcionamiento local
└── README.md
```

## Instalación y configuración

```bash
git clone https://github.com/<usuario>/proyecto-devops-tarea2.git
cd proyecto-devops-tarea2

# Crear el .env local a partir del ejemplo (y cambiar SECRET_KEY)
cp .env.example .env # PowerShell: Copy-Item .env.example .env
```

Variables disponibles (`.env`):

| Variable | Uso |
|---|---|
| `APP_ENV` | Nombre del entorno mostrado en `/health` |
| `APP_VERSION` | Versión mostrada en la interfaz |
| `NOMBRE_UNIDAD` | Nombre de la unidad que aparece en el catálogo |
| `SECRET_KEY` | Clave de Flask. **Valor real solo en `.env`**, nunca en el repo |

## Ejecución

```bash
docker compose config # validar la configuración
docker compose up -d --build # construir y levantar
docker compose ps # ambos servicios deben quedar "healthy"
```

Abrir **http://localhost:8080**.

## Pruebas y verificación

```bash
# Endpoints a través del frontend (Nginx -> api)
curl http://localhost:8080/health
curl http://localhost:8080/api/documentos
curl "http://localhost:8080/api/documentos?categoria=Normativa"

# La API no debe responder directo desde el host (no está publicada)
curl http://localhost:5000/health     # debe fallar

# Comprobar que el frontend llega a la API por nombre de servicio
docker compose exec frontend wget -qO- http://api:5000/health

# Estado de los healthchecks
docker inspect --format "{{.State.Health.Status}}" catalogo-api catalogo-frontend

# Pruebas unitarias dentro del contenedor
docker compose exec api python -m pytest tests -v
```

Logs y detención:

```bash
docker compose logs api
docker compose logs frontend
docker compose down # detiene y elimina contenedores y red
docker compose down -v # además elimina el volumen de logs
```

## Pipeline CI (GitHub Actions)

`.github/workflows/ci-pipeline.yml` se ejecuta en `push` y `pull_request` hacia `main`:

1. **validar-config**: `docker compose config` y chequeo de que la API no expone puertos.
2. **test-unitario**: `pytest` sobre la API.
3. **build-test**: build de imágenes, `docker compose up --wait`, pruebas de `/health` y `/api/documentos` a través de Nginx, logs, escaneo Trivy (informativo) y `down`.
4. **deploy-simulado**: solo en push a `main`; imprime el procedimiento de despliegue y rollback, sin publicar en servidores externos.

## Seguridad (manejo de credenciales)

- `.env` está en `.gitignore`; en el repositorio solo existe `.env.example` con valores ficticios.
- La API no publica puertos al host; solo es accesible desde la red `red_catalogo`.
- El contenedor de la API corre con un usuario sin privilegios (`appuser`).
- En el pipeline, el `.env` se genera desde `.env.example`, por lo que no se usan secretos reales.
- Escaneo de vulnerabilidades de ambas imágenes con Trivy (severidad HIGH/CRITICAL, modo informativo).

Verificar que el `.env` no se versiona:

```bash
git check-ignore -v .env # debe indicar la regla de .gitignore
git ls-files | grep .env # solo debe aparecer .env.example
```

## Problemas comunes

| Síntoma | Causa / solución |
|---|---|
| `port is already allocated` en 8080 | Otro proceso usa el puerto. Cerrarlo o cambiar a `"8081:80"` en `compose.yaml`. |
| Frontend muestra "API no disponible" | Revisar `docker compose logs api` y que `API_UPSTREAM` sea `api:5000` (no `localhost`). |
| `env_file: path` no reconocido | Actualizar Docker Desktop (Compose < 2.24). |
