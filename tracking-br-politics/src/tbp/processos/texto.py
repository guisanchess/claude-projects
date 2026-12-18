"""Ferramentas de texto: normalizar, achar nomes e sugerir fase e área.

Por que regras simples (e não um modelo de IA): regras escritas são transparentes.
Qualquer pessoa lê a lista abaixo e entende por que uma notícia foi marcada como
"denuncia". E, como o resultado é só uma sugestão, a regra não precisa ser perfeita:
ela precisa ser previsível e igual para todos.
"""

from __future__ import annotations

import re
import unicodedata


def normalizar(texto: str) -> str:
    """Minúsculas, sem acento, espaços simples. 'Denúncia  RECEBIDA' -> 'denuncia recebida'."""
    sem_acento = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", sem_acento.lower()).strip()


def contem_nome(texto: str, nome: str) -> bool:
    """Procura o nome inteiro como palavras completas.

    Exige ao menos duas palavras no nome, para "Silva" sozinho não casar com tudo.
    Homônimos continuam possíveis: por isso todo resultado passa por revisão humana.
    """
    nome_n = normalizar(nome)
    if len(nome_n.split()) < 2:
        return False
    padrao = r"\b" + re.escape(nome_n) + r"\b"
    return re.search(padrao, normalizar(texto)) is not None


# Regras de fase, testadas em ordem: a primeira que casar vence.
# As mais específicas vêm antes ("pede recebimento da denuncia" antes de "recebimento da denuncia").
REGRAS_FASE: list[tuple[str, str]] = [
    (r"transit\w* em julgado", "condenacao_definitiva"),
    (r"\babsolv\w*", "absolvicao"),
    (r"\barquiv\w*", "arquivamento"),
    (r"pede (a )?condenacao|pedido de condenacao|alegacoes finais", "reu"),
    (r"pede (o )?recebimento da denuncia", "denuncia"),
    (r"\bcondena\w*", "condenacao"),
    (r"torna\w* reu|recebe\w* (a )?denuncia|aceita\w* (a )?denuncia|recebimento da denuncia|acao penal", "reu"),
    (r"\bdenunci\w*|acao (civil )?de improbidade", "denuncia"),
    (r"\boperacao\b|\binquerito\b|investiga\w*|busca e apreensao|mandados?", "investigacao"),
]

REGRAS_AREA: list[tuple[str, str]] = [
    (r"\bcorrup\w*|propina", "corrupcao"),
    (r"\bpeculato\b", "peculato"),
    (r"lavagem", "lavagem"),
    (r"\bdesvi\w*", "desvio"),
    (r"fraude\w* (em |a |na |nas )?licitac\w*|licitac\w* fraudad\w*", "fraude_licitacao"),
    (r"improbidade", "improbidade"),
    (r"organizacao criminosa", "organizacao_criminosa"),
]


def sugerir_fase(texto: str) -> str | None:
    t = normalizar(texto)
    for padrao, fase in REGRAS_FASE:
        if re.search(padrao, t):
            return fase
    return None


def sugerir_areas(texto: str) -> list[str]:
    t = normalizar(texto)
    return [area for padrao, area in REGRAS_AREA if re.search(padrao, t)]
