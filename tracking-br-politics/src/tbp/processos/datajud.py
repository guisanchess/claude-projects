"""Cliente mínimo da API pública do DataJud (CNJ).

Para que serve aqui: depois que você confirma um processo e anota o número dele
(padrão CNJ, 20 dígitos), o DataJud mostra as movimentações. Isso ajuda a manter a
fase atualizada (por exemplo, quando aparece "Recebida a denúncia" ou "Trânsito
em julgado").

Limites (tutorial oficial do CNJ):
- não traz o nome das partes, então não serve para *descobrir* processos de alguém;
- não cobre o STF; cobre STJ, TRFs, TJs e outros;
- exige uma chave. O CNJ publica uma chave pública, que vale para todos, na
  página WIKI_ACESSO abaixo. O código lê essa chave sozinho. Se quiser fixar
  outra, use a variável de ambiente DATAJUD_APIKEY.

Tutorial: https://www.cnj.jus.br/wp-content/uploads/2023/05/tutorial-api-publica-datajud-beta.pdf
"""

from __future__ import annotations

import os
import re

import requests

BASE = "https://api-publica.datajud.cnj.jus.br"
WIKI_ACESSO = "https://datajud-wiki.cnj.jus.br/api-publica/acesso/"

# Movimentos que indicam mudança de fase. Comparação feita em texto normalizado.
MOVIMENTO_PARA_FASE = [
    ("transito em julgado", "condenacao_definitiva"),
    ("absolvi", "absolvicao"),
    ("arquivamento", "arquivamento"),
    ("condenacao", "condenacao"),
    ("procedencia", "condenacao"),
    ("recebida a denuncia", "reu"),
    ("recebimento da denuncia", "reu"),
]


def chave_publica() -> str:
    """Lê a chave pública vigente na wiki do DataJud (o CNJ pode trocá-la)."""
    from bs4 import BeautifulSoup

    resp = requests.get(WIKI_ACESSO, timeout=30)
    resp.raise_for_status()
    texto = BeautifulSoup(resp.content, "html.parser").get_text(" ", strip=True)
    achado = re.search(r"APIKey\s+([A-Za-z0-9+/=]{30,})", texto)
    if not achado:
        raise RuntimeError(f"Chave não encontrada em {WIKI_ACESSO}. Defina DATAJUD_APIKEY.")
    return achado.group(1)


def _autenticacao() -> dict:
    chave = os.getenv("DATAJUD_APIKEY") or chave_publica()
    return {"headers": {"Authorization": f"APIKey {chave}"}}


def buscar_processo(tribunal: str, numero: str) -> list[dict]:
    """tribunal: sigla minúscula do índice, ex. 'stj', 'trf1'. numero: só dígitos."""
    numero = re.sub(r"\D", "", numero)
    url = f"{BASE}/api_publica_{tribunal.lower()}/_search"
    corpo = {"query": {"match": {"numeroProcesso": numero}}}
    auth = _autenticacao()
    headers = {"Content-Type": "application/json", **auth.get("headers", {})}
    resp = requests.post(url, json=corpo, headers=headers, auth=auth.get("auth"), timeout=120)  # o DataJud costuma demorar
    resp.raise_for_status()
    return [hit["_source"] for hit in resp.json().get("hits", {}).get("hits", [])]


def fase_pelos_movimentos(processo: dict) -> tuple[str | None, str | None]:
    """Olha os movimentos do mais recente para o mais antigo e devolve (fase, data)."""
    from .texto import normalizar

    movimentos = sorted(processo.get("movimentos", []), key=lambda m: m.get("dataHora", ""), reverse=True)
    for mov in movimentos:
        nome = normalizar(mov.get("nome", ""))
        for trecho, fase in MOVIMENTO_PARA_FASE:
            if trecho in nome:
                return fase, (mov.get("dataHora") or "")[:10]
    return None, None
