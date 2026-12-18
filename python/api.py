#!/usr/bin/env python3
"""API de teste simples, sem dependências (só biblioteca padrão do Python).

Endpoints:
  GET    /health          -> status da API
  GET    /usuarios        -> lista todos
  GET    /usuarios/{id}   -> busca um (404 se não existir)
  POST   /usuarios        -> cria {"nome": "...", "email": "..."} (201)
  PUT    /usuarios/{id}   -> atualiza
  DELETE /usuarios/{id}   -> remove (204)

Rodar:  python3 api.py        (porta 8000)
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

usuarios = [
    {"id": 1, "nome": "Adálisson", "email": "adalisson@exemplo.com"},
    {"id": 2, "nome": "Maria", "email": "maria@exemplo.com"},
]
proximo_id = 3


class Handler(BaseHTTPRequestHandler):
    def _json(self, status, obj=None):
        body = json.dumps(obj, ensure_ascii=False).encode() if obj is not None else b""
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length))
        except json.JSONDecodeError:
            return None

    def _id_da_rota(self):
        partes = self.path.strip("/").split("/")
        if len(partes) == 2 and partes[0] == "usuarios" and partes[1].isdigit():
            return int(partes[1])
        return None

    def do_GET(self):
        if self.path == "/health":
            return self._json(200, {"status": "ok"})
        if self.path == "/usuarios":
            return self._json(200, usuarios)
        uid = self._id_da_rota()
        if uid is not None:
            for u in usuarios:
                if u["id"] == uid:
                    return self._json(200, u)
            return self._json(404, {"erro": "usuário não encontrado"})
        return self._json(404, {"erro": "rota não encontrada"})

    def do_POST(self):
        global proximo_id
        if self.path != "/usuarios":
            return self._json(404, {"erro": "rota não encontrada"})
        dados = self._body()
        if dados is None or not dados.get("nome") or not dados.get("email"):
            return self._json(400, {"erro": "nome e email são obrigatórios"})
        novo = {"id": proximo_id, "nome": dados["nome"], "email": dados["email"]}
        proximo_id += 1
        usuarios.append(novo)
        return self._json(201, novo)

    def do_PUT(self):
        uid = self._id_da_rota()
        if uid is None:
            return self._json(404, {"erro": "rota não encontrada"})
        dados = self._body() or {}
        for u in usuarios:
            if u["id"] == uid:
                u.update({k: dados[k] for k in ("nome", "email") if k in dados})
                return self._json(200, u)
        return self._json(404, {"erro": "usuário não encontrado"})

    def do_DELETE(self):
        uid = self._id_da_rota()
        if uid is None:
            return self._json(404, {"erro": "rota não encontrada"})
        for i, u in enumerate(usuarios):
            if u["id"] == uid:
                usuarios.pop(i)
                return self._json(204)
        return self._json(404, {"erro": "usuário não encontrado"})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("API de teste em http://localhost:8000  (Ctrl+C para parar)")
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
