# Servidor web liviano para la interfaz
FROM nginx:alpine

# La imagen oficial procesa /etc/nginx/templates/*.template con envsubst al arrancar
COPY nginx/default.conf.template /etc/nginx/templates/default.conf.template
COPY src/ /usr/share/nginx/html/

EXPOSE 80

HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD wget -qO- http://127.0.0.1/ >/dev/null || exit 1
