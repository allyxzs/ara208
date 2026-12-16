"""Servidor local (127.0.0.1:2080) — só biblioteca padrão."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import DATA_REFERENCIA, analisar, apresentacao_demo
from .web import pagina_html


class Manipulador(BaseHTTPRequestHandler):
    def _json(self, status, corpo):
        dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        if self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara208", "porta": 2080})
        elif self.path == "/api/demo":
            apresentacao = apresentacao_demo()
            self._json(200, {"apresentacao": apresentacao,
                             "analise": analisar(apresentacao),
                             "referencia": DATA_REFERENCIA})
        elif self.path == "/":
            dados = pagina_html().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)
        else:
            self._json(404, {"erro": "não encontrado"})

    def do_POST(self):
        if self.path != "/api/analisar":
            self._json(404, {"erro": "não encontrado"})
            return
        try:
            tamanho = min(int(self.headers.get("Content-Length") or 0), 1_000_000)
            apresentacao = json.loads(self.rfile.read(tamanho).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self._json(400, {"erro": "JSON inválido"})
            return
        self._json(200, {"analise": analisar(apresentacao)})

    def log_message(self, *args):  # silêncio no terminal
        pass


def criar_servidor(endereco=("127.0.0.1", 2080)):
    return ThreadingHTTPServer(endereco, Manipulador)


def servir():
    print("ARA 208 · Apresentações que Conectam em http://127.0.0.1:2080 (Ctrl+C para parar)")
    criar_servidor().serve_forever()
