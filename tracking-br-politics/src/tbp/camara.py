"""Acesso à API de Dados Abertos da Câmara dos Deputados.

Documentação: https://dadosabertos.camara.leg.br/swagger/api.html

Por que uma função de paginação: a API devolve no máximo 100 itens por página
e indica a próxima página no campo "links" (rel="next"). Em vez de adivinhar
quantas páginas existem, seguimos esse link até ele acabar.
"""

from __future__ import annotations

import time

import requests

BASE_URL = "https://dadosabertos.camara.leg.br/api/v2"
HEADERS = {"Accept": "application/json", "User-Agent": "tracking-br-politics (estudo)"}


def _get_paginado(url: str, params: dict | None = None, pausa: float = 0.3) -> list[dict]:
    """Segue os links de próxima página e junta todos os itens de "dados"."""
    itens: list[dict] = []
    while url:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        corpo = resp.json()
        itens.extend(corpo.get("dados", []))
        proximo = [l["href"] for l in corpo.get("links", []) if l.get("rel") == "next"]
        url = proximo[0] if proximo else None
        params = None  # o link "next" já traz os parâmetros
        time.sleep(pausa)  # educação com o servidor público
    return itens


def listar_deputados_em_exercicio() -> list[dict]:
    """Deputados em exercício hoje: id, nome, partido, UF, legislatura, foto, e-mail do gabinete."""
    return _get_paginado(
        f"{BASE_URL}/deputados",
        params={"ordem": "ASC", "ordenarPor": "nome", "itens": 100},
    )


def despesas_do_deputado(id_deputado: int, ano: int) -> list[dict]:
    """Despesas da cota parlamentar (CEAP) de um deputado em um ano."""
    return _get_paginado(
        f"{BASE_URL}/deputados/{id_deputado}/despesas",
        params={"ano": ano, "itens": 100, "ordem": "ASC", "ordenarPor": "mes"},
    )
