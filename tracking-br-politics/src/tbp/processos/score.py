"""Validação dos registros confirmados e cálculo do indicador A por pessoa.

Regras (as mesmas para todas as pessoas):
1. Só entram registros com status_revisao == "confirmado".
2. Cada registro precisa de link num domínio oficial, fase e área válidas e data.
3. Um caso = mesmo número de processo da mesma pessoa. Sem número, cada registro
   é um caso separado.
4. A situação atual do caso é o evento mais recente. Se for arquivamento ou
   absolvição, o caso vale zero (mas continua listado).
5. Pontos da pessoa = soma dos pesos da situação atual de cada caso.
"""

from __future__ import annotations

from urllib.parse import urlparse

import pandas as pd

from .esquema import AREAS, COLUNAS_REGISTRO, DOMINIOS_OFICIAIS, FASES, ORGAOS, PESOS


def _dominio_oficial(url: str) -> bool:
    host = (urlparse(str(url)).hostname or "").lower()
    return urlparse(str(url)).scheme == "https" and any(
        host == d or host.endswith("." + d) for d in DOMINIOS_OFICIAIS
    )


def validar(registros: pd.DataFrame) -> pd.DataFrame:
    """Devolve uma tabela de problemas (linha, coluna, motivo). Vazia = tudo certo."""
    problemas = []
    faltando = [c for c in COLUNAS_REGISTRO if c not in registros.columns]
    for c in faltando:
        problemas.append({"linha": None, "coluna": c, "motivo": "coluna ausente"})
    if faltando:
        return pd.DataFrame(problemas)

    ids_vistos = set()
    for i, r in registros.iterrows():
        linha = i + 2  # +2: cabeçalho e contagem a partir de 1, como no Excel
        if r["id_registro"] in ids_vistos:
            problemas.append({"linha": linha, "coluna": "id_registro", "motivo": "repetido"})
        ids_vistos.add(r["id_registro"])
        if r["status_revisao"] not in {"confirmado", "descartado", "pendente"}:
            problemas.append({"linha": linha, "coluna": "status_revisao", "motivo": "valor inválido"})
        if r["status_revisao"] != "confirmado":
            continue
        if r["fase"] not in FASES:
            problemas.append({"linha": linha, "coluna": "fase", "motivo": f"use uma de {FASES}"})
        if r["orgao_fonte"] not in ORGAOS:
            problemas.append({"linha": linha, "coluna": "orgao_fonte", "motivo": "órgão desconhecido"})
        if r["area"] not in AREAS:
            problemas.append({"linha": linha, "coluna": "area", "motivo": "fora das áreas do indicador"})
        if not _dominio_oficial(r["url_fonte"]):
            problemas.append({"linha": linha, "coluna": "url_fonte", "motivo": "link não é de domínio oficial"})
        if pd.isna(pd.to_datetime(r["data_evento"], errors="coerce")):
            problemas.append({"linha": linha, "coluna": "data_evento", "motivo": "data inválida (use AAAA-MM-DD)"})
        if not str(r["pessoa_id"]).strip() or str(r["pessoa_id"]) == "nan":
            problemas.append({"linha": linha, "coluna": "pessoa_id", "motivo": "vazio"})
    return pd.DataFrame(problemas, columns=["linha", "coluna", "motivo"])


def situacao_dos_casos(registros: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por caso, com a fase atual e os pontos."""
    ok = registros[registros["status_revisao"] == "confirmado"].copy()
    ok["data_evento"] = pd.to_datetime(ok["data_evento"])
    ok["numero_processo"] = ok["numero_processo"].fillna("").astype(str).str.strip()
    ok["caso"] = ok["numero_processo"].where(ok["numero_processo"] != "", "sem-numero:" + ok["id_registro"].astype(str))
    ok["ordem_fase"] = ok["fase"].map({f: i for i, f in enumerate(FASES)})

    # Mais recente primeiro; empate de data -> fase mais avançada primeiro.
    ok = ok.sort_values(["data_evento", "ordem_fase"], ascending=[False, False])
    atual = ok.groupby(["pessoa_id", "caso"], as_index=False).first()
    atual["pontos"] = atual["fase"].map(PESOS)
    colunas = ["pessoa_id", "pessoa_nome", "cargo", "caso", "fase", "area", "orgao_fonte", "data_evento", "url_fonte", "pontos"]
    return atual[colunas].sort_values(["pessoa_id", "data_evento"])


def ranking(registros: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por pessoa: pontos, número de casos e contagem por fase atual."""
    casos = situacao_dos_casos(registros)
    if casos.empty:
        return pd.DataFrame(columns=["pessoa_id", "pessoa_nome", "cargo", "pontos", "casos"] + FASES)
    contagem = pd.crosstab(casos["pessoa_id"], casos["fase"]).reindex(columns=FASES, fill_value=0)
    base = casos.groupby("pessoa_id").agg(
        pessoa_nome=("pessoa_nome", "first"),
        cargo=("cargo", "first"),
        pontos=("pontos", "sum"),
        casos=("caso", "nunique"),
    )
    return base.join(contagem).reset_index().sort_values(["pontos", "casos"], ascending=False)
