#!/usr/bin/env python3
"""Suíte ÚNICA de testes: roda contra QUALQUER implementação (Python, Node,
Go, PHP, Ruby, Java), porque todas seguem o mesmo contrato.

Uso:
  1. Suba uma implementação (ex.: node ../node/api.js)
  2. python3 test_api.py
  Outra porta/endereço:  API_URL=http://localhost:9000 python3 test_api.py
"""
import json
import os
import urllib.request
import urllib.error

BASE = os.environ.get("API_URL", "http://localhost:8000")


def req(metodo, rota, dados=None):
    r = urllib.request.Request(
        BASE + rota, method=metodo,
        data=json.dumps(dados).encode() if dados else None,
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r) as resp:
            corpo = resp.read().decode()
            return resp.status, json.loads(corpo) if corpo else None
    except urllib.error.HTTPError as e:
        corpo = e.read().decode()
        return e.code, json.loads(corpo) if corpo else None


def test_health():
    status, corpo = req("GET", "/health")
    assert status == 200 and corpo["status"] == "ok"


def test_listar_usuarios():
    status, corpo = req("GET", "/usuarios")
    assert status == 200 and isinstance(corpo, list) and len(corpo) >= 2


def test_criar_e_buscar_usuario():
    status, novo = req("POST", "/usuarios", {"nome": "Teste", "email": "teste@exemplo.com"})
    assert status == 201 and novo["nome"] == "Teste"
    status, buscado = req("GET", f"/usuarios/{novo['id']}")
    assert status == 200 and buscado["email"] == "teste@exemplo.com"


def test_criar_sem_campos_retorna_400():
    status, _ = req("POST", "/usuarios", {"nome": "Sem email"})
    assert status == 400


def test_usuario_inexistente_retorna_404():
    status, _ = req("GET", "/usuarios/9999")
    assert status == 404


def test_atualizar_e_deletar():
    _, novo = req("POST", "/usuarios", {"nome": "Temp", "email": "temp@exemplo.com"})
    status, atualizado = req("PUT", f"/usuarios/{novo['id']}", {"nome": "Temp 2"})
    assert status == 200 and atualizado["nome"] == "Temp 2"
    status, _ = req("DELETE", f"/usuarios/{novo['id']}")
    assert status == 204
    status, _ = req("GET", f"/usuarios/{novo['id']}")
    assert status == 404


if __name__ == "__main__":
    testes = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in testes:
        t()
        print(f"OK  {t.__name__}")
    print(f"\n{len(testes)} testes passaram contra {BASE}")
