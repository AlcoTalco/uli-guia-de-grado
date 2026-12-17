import logging
import os
import sys
from pathlib import Path

try:
    from flask import Flask, jsonify, render_template, request
except ModuleNotFoundError as error:
    if error.name != "flask":
        raise
    # Reuse the existing Anaconda Flask on this PC when the lab environment lacks it.
    base = Path(os.environ.get("ANACONDA_ROOT", r"C:\ProgramData\anaconda3"))
    existing = base / "Lib" / "site-packages"
    if not (existing / "flask" / "__init__.py").is_file():
        raise
    sys.path.append(str(existing))
    try:
        from flask import Flask, jsonify, render_template, request
    finally:
        sys.path.remove(str(existing))

from consultas import FAQ, MENU, OPTIONS, SOURCES, answer
from tinyllama import choose

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096
logger = logging.getLogger(__name__)


@app.get("/")
def index():
    return render_template("index.html", faq=FAQ, menu=MENU, sources=SOURCES)


@app.get("/api/estado")
def status():
    return jsonify(service="uli", model="TinyLlama 1.1B", scope="Ingeniería de Sistemas · Cali")


@app.post("/api/chat")
def chat():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Envía una pregunta en texto."), 400
    question = payload.get("message")
    if not isinstance(question, str) or not question.strip() or len(question) > 350:
        return jsonify(error="Escribe una pregunta de entre 1 y 350 caracteres."), 400
    context = payload.get("context")
    if not isinstance(context, str) or context not in OPTIONS:
        context = None
    try:
        return jsonify(answer(question.strip(), context, model=choose))
    except (OSError, RuntimeError, ImportError, ValueError):
        logger.exception("TinyLlama no pudo completar la inferencia.")
        return jsonify(error="TinyLlama está temporalmente indisponible. Revisa que el modelo esté en la caché del entorno y vuelve a intentarlo."), 503


@app.errorhandler(413)
def too_large(_error):
    return jsonify(error="El mensaje supera el tamaño permitido."), 413


if __name__ == "__main__":
    from socketserver import ThreadingMixIn
    from wsgiref.simple_server import WSGIServer, make_server

    class LocalServer(ThreadingMixIn, WSGIServer):
        daemon_threads = True

    port = int(os.environ.get("ULI_PORT", "5077"))
    with make_server("127.0.0.1", port, app, server_class=LocalServer) as server:
        print(f"Uli está listo en http://127.0.0.1:{port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

