"""Leitura do Acompanhamento Físico-Financeiro do SIOP e cálculo de custo por entrega.

Dicionário de dados (2025):
https://orcamento.dados.gov.br/siopdoc/lib/exe/fetch.php/acesso_publico:dados_abertos:dicionario_de_dados_affo_2025_final_v22-05-2026.pdf

Colunas usadas (nomes do dicionário):
- orgao, descricaoorgao
- programa, tituloprograma
- acao, tituloacao, descricaoproduto, unidademedida
- codigo_po, titulo_po (plano orçamentário; o PO 0000 não tem produto)
- descricaounidademedida (a coluna unidademedida traz só o código)
- tipocaptacao
- dotacaoinicial, autorizado, empenhado, liquidado, pago (R$)
- qtdemetaloa, qtdemetaatual, realizadoloa (quantidade física)

Atenção: o arquivo repete o mesmo dinheiro em duas camadas. As linhas
"Captação por Localizador" trazem a ação inteira; as linhas "Captação por
Plano Orçamentário" detalham a mesma ação em pedaços. Somar as duas dobra
os valores. Aqui usamos só a camada por localizador.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ORGAO_MEC = "26000"

COLUNAS_VALOR = ["dotacaoinicial", "autorizado", "empenhado", "liquidado", "pago"]
COLUNAS_FISICO = ["qtdemetaloa", "qtdemetaatual", "realizadoloa"]


def _para_numero(serie: pd.Series) -> pd.Series:
    """Converte '1.234,56' (padrão brasileiro) ou '1234.56' em número."""
    if pd.api.types.is_numeric_dtype(serie):
        return serie
    texto = serie.astype(str).str.strip()
    tem_virgula = texto.str.contains(",", regex=False)
    texto = texto.where(~tem_virgula, texto.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(texto, errors="coerce")


def ler_affo(caminho: str | Path) -> pd.DataFrame:
    """Lê o CSV tentando os separadores e codificações mais comuns dos portais do governo."""
    ultimo_erro: Exception | None = None
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            df = pd.read_csv(caminho, sep=None, engine="python", encoding=encoding, dtype=str)
            break
        except (UnicodeDecodeError, pd.errors.ParserError) as erro:
            ultimo_erro = erro
    else:
        raise ValueError(f"Não consegui ler {caminho}: {ultimo_erro}")

    df.columns = [c.strip().lower() for c in df.columns]
    for coluna in COLUNAS_VALOR + COLUNAS_FISICO:
        if coluna in df.columns:
            df[coluna] = _para_numero(df[coluna])
    return df


def custo_por_entrega(df: pd.DataFrame, orgao: str = ORGAO_MEC) -> pd.DataFrame:
    """Soma valor pago e físico realizado por ação e calcula o custo por unidade entregue.

    Regras (as mesmas para todas as ações):
    - só o órgão pedido (MEC = 26000);
    - só a camada "Captação por Localizador", para não contar o dinheiro duas vezes;
    - agrupa por ação + produto + unidade de medida, porque o custo só faz sentido
      dentro da mesma unidade;
    - linhas sem físico realizado (> 0) não entram no custo unitário, mas o valor
      pago delas é contado à parte, para ninguém esconder dinheiro sem entrega
      (ações inteiras sem entrega continuam na tabela, com custo vazio);
    - unidade em percentual não vira custo unitário (somar percentuais não faz sentido).
    """
    obrigatorias = {"orgao", "acao", "tituloacao", "pago", "realizadoloa"}
    faltando = obrigatorias - set(df.columns)
    if faltando:
        raise KeyError(f"Colunas ausentes no arquivo: {sorted(faltando)}")

    mec = df[df["orgao"].astype(str).str.strip() == orgao].copy()
    if "tipocaptacao" in mec.columns:
        mec = mec[mec["tipocaptacao"].str.contains("Localizador", case=False, na=False)]

    unidade = "descricaounidademedida" if "descricaounidademedida" in mec.columns else "unidademedida"
    chaves = [c for c in ("exercicio", "acao", "tituloacao", "descricaoproduto", unidade) if c in mec.columns]
    for c in chaves:
        mec[c] = mec[c].fillna("(sem produto)")
    for c in ("liquidado", "qtdemetaatual"):
        if c not in mec.columns:
            mec[c] = 0.0

    tem_fisico = mec["realizadoloa"].fillna(0) > 0
    mec["pago_com_fisico"] = mec["pago"].where(tem_fisico, 0)
    mec["liquidado_com_fisico"] = mec["liquidado"].where(tem_fisico, 0)
    mec["pago_sem_fisico_registrado"] = mec["pago"].where(~tem_fisico, 0)
    mec["qtd_localizadores"] = 1

    tabela = mec.groupby(chaves, as_index=False)[
        ["pago_com_fisico", "liquidado_com_fisico", "pago_sem_fisico_registrado",
         "realizadoloa", "qtdemetaatual", "qtd_localizadores"]
    ].sum()
    tabela = tabela.rename(columns={unidade: "unidade", "pago_com_fisico": "pago"})

    percentual = tabela["unidade"].str.contains("percentual", case=False, na=False)
    tabela["custo_por_unidade"] = (tabela["pago"] / tabela["realizadoloa"]).where(~percentual & (tabela["realizadoloa"] > 0))
    tabela["pct_meta_atingida"] = (100 * tabela["realizadoloa"] / tabela["qtdemetaatual"]).where(tabela["qtdemetaatual"] > 0)
    return tabela.sort_values("pago", ascending=False).reset_index(drop=True)
