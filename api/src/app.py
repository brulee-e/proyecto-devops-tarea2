
#API del catálogo de documentos de la unidad administrativa.

import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request

from datos import DOCUMENTOS

app = Flask(__name__)

#valores tomados desde variables de entorno (definidas en compose.yaml / .env)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "solo-para-desarrollo")
APP_ENV = os.getenv("APP_ENV", "local")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
NOMBRE_UNIDAD = os.getenv("NOMBRE_UNIDAD", "Unidad Administrativa")


@app.get("/health")
def health():
    """Usado por el healthcheck de Docker Compose y por el pipeline"""
    return jsonify(
        status="ok",
        servicio="api-catalogo",
        version=APP_VERSION,
        entorno=APP_ENV,
        timestamp=datetime.now(timezone.utc).isoformat(),
    ), 200


@app.get("/api/documentos")
def listar_documentos():
    """Lista el catalogo. Permite filtrar con ?categoria=Normativa"""
    categoria = request.args.get("categoria")
    docs = DOCUMENTOS
    if categoria:
        docs = [d for d in DOCUMENTOS if d["categoria"].lower() == categoria.lower()]

    return jsonify(
        unidad=NOMBRE_UNIDAD,
        total=len(docs),
        categorias=sorted({d["categoria"] for d in DOCUMENTOS}),
        documentos=docs,
    ), 200


@app.get("/api/documentos/<string:codigo>")
def obtener_documento(codigo):
    doc = next((d for d in DOCUMENTOS if d["codigo"].lower() == codigo.lower()), None)
    if doc is None:
        return jsonify(error=f"Documento {codigo} no existe"), 404
    return jsonify(doc), 200


if __name__ == "__main__":
    # Solo para pruebas fuera de Docker. en el contenedor se usa gunicorn
    app.run(host="0.0.0.0", port=int(os.getenv("API_PORT", "5000")))
