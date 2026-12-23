"""Coleta de listas de notícias oficiais (PGR/MPF e Polícia Federal).

Por que notícias: nem o MPF nem a PF publicam uma base de dados de denúncias e
operações. O que existe, e é oficial, são as salas de imprensa. Cada notícia tem
título, data e link permanente, o que basta para gerar *candidatos* a registro.

Como funciona: as duas páginas usam o mesmo sistema (Plone), que pagina com o
parâmetro "b_start:int".
- PF: o coletor lê o HTML página por página e guarda cada link de notícia que
  casa com o padrão de endereço da fonte.
- PGR/MPF: desde 2026 o site monta a lista com JavaScript, e o HTML vem sem as
  notícias. Por isso o coletor usa a API JSON do próprio Plone (endereço com
  "++api++" e o serviço "@search").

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
    usa_api: bool = False  # True: lê a API JSON do Plone em vez do HTML


FONTES = {
    "pgr": Fonte(
        nome="pgr",
        orgao="PGR",
        url_lista="https://www.mpf.mp.br/o-mpf/unidades/procuradoria-geral-da-republica-pgr/noticias",
        padrao_link=r"/procuradoria-geral-da-republica-pgr/noticias/[a-z0-9-]+/?$",
        passo=25,
        usa_api=True,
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


def _url_api(url: str) -> str:
    """https://site/caminho -> https://site/++api++/caminho"""
    esquema, resto = url.split("://", 1)
    dominio, caminho = resto.split("/", 1)
    return f"{esquema}://{dominio}/++api++/{caminho}"


def _coletar_api(fonte: Fonte, max_paginas: int, pausa: float) -> list[dict]:
    """Lista notícias pela API JSON do Plone, da mais nova para a mais antiga."""
    url = _url_api(fonte.url_lista) + "/@search"
    todos: list[dict] = []
    for pagina in range(max_paginas):
        params = {
            "portal_type": "News",
            "sort_on": "effective",
            "sort_order": "descending",
            "b_size": fonte.passo,
            "b_start": pagina * fonte.passo,
            "metadata_fields": ["effective", "description"],
        }
        resp = requests.get(url, params=params, headers={**HEADERS, "Accept": "application/json"}, timeout=30)
        resp.raise_for_status()
        itens = resp.json().get("items", [])
        if not itens:
            break
        for item in itens:
            todos.append(
                {
                    "orgao": fonte.orgao,
                    "titulo": item.get("title", ""),
                    "url": item["@id"],
                    "data": (item.get("effective") or "")[:10] or None,
                    "resumo": (item.get("description") or "")[:400],
                }
            )
        time.sleep(pausa)
    return todos


def coletar(fonte: Fonte, max_paginas: int = 5, pausa: float = 1.0) -> list[dict]:
    """Percorre as primeiras páginas da lista. Comece com poucas páginas."""
    if fonte.usa_api:
        unicos = {item["url"]: item for item in _coletar_api(fonte, max_paginas, pausa)}
        return list(unicos.values())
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
