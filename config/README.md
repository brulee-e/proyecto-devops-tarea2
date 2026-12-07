# config/

Configuración complementaria del entorno local.

- La configuración de Nginx vive en `frontend/nginx/default.conf.template` porque se copia dentro de la imagen.
- Las variables de entorno se definen en `.env` (a partir de `.env.example` en la raíz).
- `trivy.yaml`: parámetros del escaneo de vulnerabilidades usado en GitHub Actions.
