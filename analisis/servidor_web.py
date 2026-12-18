"""
SERVIDOR PUENTE PARA LA INTERFAZ WEB.

Sirve los archivos estaticos de web/ y expone un API pequeno para que el chat del
navegador use el MISMO LLM que el asistente de Python (Claude via Anthropic, o
OpenAI, u Ollama local), SIN exponer la clave de API en el navegador.

Por que un puente:
  El navegador no puede llamar a la API de Anthropic/OpenAI de forma segura: se
  filtraria la clave y, ademas, esos servicios bloquean las llamadas directas desde
  el navegador (CORS). Este servidor recibe la pregunta, llama al LLM desde Python
  (donde la clave vive en el entorno) y devuelve solo los parametros extraidos.

Uso:
    cd analisis
    python servidor_web.py           # http://localhost:8000
    python servidor_web.py 8080      # otro puerto

La clave se lee del entorno, igual que neuro_simbolico.py:
    ANTHROPIC_API_KEY  (Claude)  u  OPENAI_API_KEY  u  OLLAMA_MODEL (Ollama local).
Si no hay ninguna, el chat del navegador cae solo a su analizador local (regex),
sin romperse.

Endpoints:
    GET  /api/estado      -> {"disponible": bool, "fuente": str|null}
    POST /api/interpretar -> body {"texto": "..."} ; responde el JSON de parametros
                             (intencion, viento, temp, altura, lugar, _fuente).
                             503 si no hay LLM o la llamada falla (el navegador
                             entonces usa su analizador local).
Todo lo demas se sirve como archivo estatico desde web/.

Proteccion del API (cada llamada al LLM cuesta dinero con la clave del usuario):
  - Host debe ser localhost/127.0.0.1 (evita DNS rebinding)          -> 403
  - Origin, si viene, debe ser este mismo servidor (evita CSRF)        -> 403
  - POST exige Content-Type: application/json (fuerza preflight CORS) -> 415
  - Cuerpo limitado a MAX_CUERPO bytes                                -> 413
"""
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(BASE, "web")
sys.path.insert(0, BASE)
import llm_interprete  # noqa: E402  (se importa tras ajustar sys.path)

MAX_CUERPO = 8 * 1024  # bytes; una pregunta en lenguaje natural cabe de sobra
HOSTS_LOCALES = ("localhost", "127.0.0.1")


def origenes_permitidos(puerto: int) -> set[str]:
    """Origins of pages served by this server. Browsers omit the default port (80)."""
    sufijo = "" if puerto == 80 else f":{puerto}"
    return {f"http://{h}{sufijo}" for h in HOSTS_LOCALES}


def _fuente_configurada():
    """Describe que LLM usaria el servidor, en el mismo orden de prioridad que
    llm_interprete.interpretar_con_llm; None si no hay ninguno configurado."""
    if os.environ.get("OLLAMA_MODEL"):
        return "Ollama local (" + os.environ["OLLAMA_MODEL"] + ")"
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "Claude (Anthropic)"
    if os.environ.get("OPENAI_API_KEY"):
        return "OpenAI"
    return None


class Handler(SimpleHTTPRequestHandler):
    timeout = 15  # seconds per socket read: a client that stalls cannot hold a thread forever

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB, **kwargs)

    def _json(self, code, obj):
        cuerpo = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _origen_permitido(self) -> bool:
        """True only for requests addressed to this local server by a local page."""
        host = (self.headers.get("host") or "").rsplit(":", 1)[0].strip("[]").lower()
        if host not in HOSTS_LOCALES:
            return False
        origen = self.headers.get("origin")
        if origen is None:
            return True  # same-origin GET, curl, tests
        return origen.lower() in origenes_permitidos(self.server.server_address[1])

    def do_GET(self):
        if self.path.split("?")[0] == "/api/estado":
            if not self._origen_permitido():
                return self._json(403, {"error": "origen no permitido"})
            fuente = _fuente_configurada()
            return self._json(200, {"disponible": bool(fuente), "fuente": fuente})
        return super().do_GET()

    def do_POST(self):
        if self.path.split("?")[0] != "/api/interpretar":
            return self._json(404, {"error": "ruta no encontrada"})
        if not self._origen_permitido():
            return self._json(403, {"error": "origen no permitido"})
        tipo = (self.headers.get("content-type") or "").split(";")[0].strip().lower()
        if tipo != "application/json":
            return self._json(415, {"error": "se requiere Content-Type: application/json"})
        try:
            n = int(self.headers.get("content-length", 0) or 0)
        except ValueError:
            return self._json(400, {"error": "content-length invalido"})
        if n > MAX_CUERPO:
            return self._json(413, {"error": f"cuerpo mayor a {MAX_CUERPO} bytes"})
        try:
            datos = json.loads(self.rfile.read(n).decode("utf-8")) if n > 0 else {}
        except (ValueError, UnicodeDecodeError, RecursionError):
            return self._json(400, {"error": "cuerpo JSON invalido"})
        texto = datos.get("texto") if isinstance(datos, dict) else None
        if not isinstance(texto, str) or not texto.strip():
            return self._json(400, {"error": "falta 'texto'"})
        texto = texto.strip()
        d = llm_interprete.interpretar_con_llm(texto)
        if d is None:
            return self._json(503, {"error": "sin LLM configurado o fallo la llamada"})
        return self._json(200, d)

    def log_message(self, *args):
        pass  # servidor silencioso


def main():
    puerto = 8000
    if len(sys.argv) > 1:
        try:
            puerto = int(sys.argv[1])
        except ValueError:
            print(f"Puerto invalido: {sys.argv[1]!r}; se usa 8000.")
    fuente = _fuente_configurada()
    print("=" * 64)
    print(f"  Web servida en  http://localhost:{puerto}")
    print(f"  Asistente IA :  {fuente or 'sin LLM (el chat usara su analizador local)'}")
    print("  Ctrl+C para detener.")
    print("=" * 64)
    try:
        # Solo localhost: el puente al LLM no queda expuesto a la red local.
        ThreadingHTTPServer(("127.0.0.1", puerto), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")


if __name__ == "__main__":
    main()
