"""Coleta de listas de notícias oficiais (PGR/MPF e Polícia Federal).

Por que notícias: nem o MPF nem a PF publicam uma base de dados de denúncias e
operações. O que existe, e é oficial, são as salas de imprensa. Cada notícia tem
título, data e link permanente, o que basta para gerar *candidatos* a registro.

Como funciona: as duas páginas usam o mesmo sistema (Plone), que pagina com o
parâmetro "b_start:int". O coletor visita página por página e guarda cada link
de notícia que casa com o padrão de endereço daquela fonte.

Limites conhecidos:
- A PF quase nunca cita nomes de investigados; serve mais para registrar operações.
- O HTML pode mudar. Se o coletor voltar vazio, abra a página no navegador e
  ajuste PADRAO_LINK abaixo.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "tracking-br-politics (estudo; coleta educada, 1 req/s)"}
DATA_RE = re.compile(r"(\d{2})/(\d{2})/(\d{4})")


@dataclass(frozen=True)
class Fonte:
    nome: str          # rótulo curto usado nos arquivos
    orgao: str         # um dos ORGAOS de esquema.py
    url_lista: str     # primeira página da lista de notícias
    padrao_link: str   # regex do caminho de uma notícia individual
    passo: int         # quantos itens por página (b_start anda de quanto em quanto)


FONTES = {
    "pgr": Fonte(
        nome="pgr",
        orgao="PGR",
        url_lista="https://www.mpf.mp.br/o-mpf/unidades/procuradoria-geral-da-republica-pgr/noticias",
        padrao_link=r"/procuradoria-geral-da-republica-pgr/noticias/[a-z0-9-]+/?$",
        passo=10,
    ),
    "pf": Fonte(
        nome="pf",
        orgao="PF",
        url_lista="https://www.gov.br/pf/pt-br/assuntos/noticias/ultimas-noticias",
        padrao_link=r"/pf/pt-br/assuntos/noticias/\d{4}/\d{2}/[a-z0-9-]+/?$",
        passo=60,
    ),
}


def _data_iso(texto: str) -> str | None:
    achado = DATA_RE.search(texto or "")
    if not achado:
        return None
    dia, mes, ano = achado.groups()
    return f"{ano}-{mes}-{dia}"


def extrair_itens(html: str, fonte: Fonte, base_url: str) -> list[dict]:
    """Lê uma página de lista e devolve [{titulo, url, data, resumo}].

    Estratégia robusta: em vez de depender de classes CSS (que mudam), pegamos todo
    <a> cujo endereço parece uma notícia e olhamos o bloco ao redor para achar a
    data (dd/mm/aaaa) e um resumo.
    """
    sopa = BeautifulSoup(html, "html.parser")
    padrao = re.compile(fonte.padrao_link)
    vistos: set[str] = set()
    itens: list[dict] = []

    for a in sopa.find_all("a", href=True):
        url = urljoin(base_url, a["href"].split("?")[0])
        titulo = a.get_text(" ", strip=True)
        if not padrao.search(url) or url in vistos or len(titulo) < 15:
            continue
        vistos.add(url)

        # Sobe até um bloco que contenha uma data, sem passar de 4 níveis.
        bloco = a
        data = None
        for _ in range(4):
            bloco = bloco.parent
            if bloco is None:
                break
            data = _data_iso(bloco.get_text(" ", strip=True))
            if data:
                break
        resumo = ""
        if bloco is not None:
            resumo = bloco.get_text(" ", strip=True).replace(titulo, "", 1).strip()[:400]

        itens.append({"orgao": fonte.orgao, "titulo": titulo, "url": url, "data": data, "resumo": resumo})
    return itens


def coletar(fonte: Fonte, max_paginas: int = 5, pausa: float = 1.0) -> list[dict]:
    """Percorre as primeiras páginas da lista. Comece com poucas páginas."""
    todos: list[dict] = []
    for pagina in range(max_paginas):
        params = {"b_start:int": pagina * fonte.passo} if pagina else None
        resp = requests.get(fonte.url_lista, params=params, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        itens = extrair_itens(resp.text, fonte, resp.url)
        if not itens:
            break
        todos.extend(itens)
        time.sleep(pausa)
    # Remove repetidos mantendo a ordem.
    unicos = {item["url"]: item for item in todos}
    return list(unicos.values())


def baixar_texto(url: str) -> str:
    """Texto completo de uma notícia, para procurar nomes além do título."""
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    sopa = BeautifulSoup(resp.text, "html.parser")
    corpo = sopa.find("article") or sopa.find(id="content") or sopa.body
    return corpo.get_text(" ", strip=True) if corpo else ""
