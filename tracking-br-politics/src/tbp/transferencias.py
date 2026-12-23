"""Transferências da União a estados e municípios (Portal da Transparência, CGU).

Download mensal: https://portaldatransparencia.gov.br/download-de-dados/transferencias
Cada arquivo é um zip com um CSV (separador ';', codificação latin-1, decimal com vírgula).

Uma linha = um repasse de um mês para um favorecido (estado, município ou
órgão deles), com o código da ação orçamentária. É o mesmo código do SIOP,
então dá para juntar as duas fontes pela ação.

Regras de filtro (iguais para todas as ações):
- entra quem foi pago por um órgão do MEC (código SIAFI começa com 26)
  ou é uma ação do Fundeb (00SB, complementação da União; 0C33, repasse
  dos impostos de estados e municípios), que vêm sem órgão;
- a coluna no_orcamento_mec diz se a ação está no orçamento do MEC no SIOP.
  Ações fora dele (0C33, 0369 salário-educação) são repasses de receita:
  passam pela União mas não são gasto do MEC.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ACOES_FUNDEB = {"00SB", "0C33"}

COLUNAS = {
    "ANO / MÊS": "ano_mes",
    "TIPO FAVORECIDO": "tipo_favorecido",
    "UF": "uf",
    "CÓDIGO MUNICÍPIO SIAFI": "codigo_municipio_siafi",
    "NOME MUNICÍPIO": "nome_municipio",
    "CÓDIGO ÓRGÃO SIAFI": "codigo_orgao_siafi",
    "AÇÃO": "acao",
    "NOME AÇÃO": "nome_acao",
    "VALOR TRANSFERIDO": "valor",
}


def ler_transferencias(caminho: str | Path) -> pd.DataFrame:
    """Lê um mês (zip ou csv) e devolve só as linhas do MEC e do Fundeb."""
    df = pd.read_csv(caminho, sep=";", encoding="latin-1", dtype=str, usecols=list(COLUNAS))
    df = df.rename(columns=COLUNAS)
    df["valor"] = pd.to_numeric(df["valor"].str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")
    do_mec = df["codigo_orgao_siafi"].str.startswith("26", na=False) | df["acao"].isin(ACOES_FUNDEB)
    return df[do_mec].copy()


def somar_por_favorecido(df: pd.DataFrame, acoes_mec: set[str]) -> pd.DataFrame:
    """Soma o ano por ação e por estado/município e marca o que é orçamento do MEC."""
    df = df.copy()
    df["ano"] = df["ano_mes"].str[:4]
    for c in ("codigo_municipio_siafi", "nome_municipio"):
        df[c] = df[c].fillna("")
    chaves = ["ano", "acao", "nome_acao", "uf", "tipo_favorecido", "codigo_municipio_siafi", "nome_municipio"]
    tabela = df.groupby(chaves, as_index=False)["valor"].sum()
    tabela["no_orcamento_mec"] = tabela["acao"].isin(acoes_mec).map({True: "sim", False: "não"})
    return tabela.sort_values("valor", ascending=False).reset_index(drop=True)
