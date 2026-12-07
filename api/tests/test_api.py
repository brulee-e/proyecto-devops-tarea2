#Pruebas basicas de la API (se ejecutan con pytest en el pipeline)
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from app import app  #noqa: E402

client = app.test_client()


def test_health_responde_ok():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_documentos_devuelve_catalogo():
    r = client.get("/api/documentos")
    body = r.get_json()
    assert r.status_code == 200
    assert body["total"] == len(body["documentos"]) > 0
    # Cada documento debe traer su categoria y una version vigente
    for doc in body["documentos"]:
        assert {"codigo", "titulo", "categoria", "version"} <= doc.keys()


def test_filtro_por_categoria():
    r = client.get("/api/documentos?categoria=normativa")
    docs = r.get_json()["documentos"]
    assert docs and all(d["categoria"] == "Normativa" for d in docs)


def test_documento_inexistente_404():
    assert client.get("/api/documentos/XXX-999").status_code == 404
