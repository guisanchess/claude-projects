"""Passo 2 da ideia 2: para onde vão o Fundeb e os repasses do MEC.

Entrada:
- os zips mensais de Transferências do Portal da Transparência, em data/raw/transferencias/;
- a tabela do script 02 (data/processed/mec_custo_por_entrega.csv), que diz
  quais ações estão no orçamento do MEC.

Rodar a partir da pasta do projeto:
    python scripts/07_transferencias_mec.py data/raw/transferencias/2025*_Transferencias.zip
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

import pandas as pd  # noqa: E402

from tbp.transferencias import ler_transferencias, somar_por_favorecido  # noqa: E402


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    custos = pd.read_csv(RAIZ / "data" / "processed" / "mec_custo_por_entrega.csv", dtype=str)
    acoes_mec = set(custos["acao"])

    meses = pd.concat([ler_transferencias(arq) for arq in sys.argv[1:]], ignore_index=True)
    tabela = somar_por_favorecido(meses, acoes_mec)

    pasta = RAIZ / "data" / "processed"
    saida = pasta / "mec_transferencias.csv"
    tabela.to_csv(saida, index=False, encoding="utf-8-sig")

    # Duas tabelas pequenas, para o painel: por estado e por mês.
    chaves = ["acao", "nome_acao", "no_orcamento_mec"]
    tabela.groupby(["ano", "uf"] + chaves, as_index=False)["valor"].sum().to_csv(
        pasta / "mec_transferencias_por_uf.csv", index=False, encoding="utf-8")
    meses.groupby(["ano_mes", "acao", "nome_acao"], as_index=False)["valor"].sum().assign(
        no_orcamento_mec=lambda t: t["acao"].isin(acoes_mec).map({True: "sim", False: "não"})
    ).to_csv(pasta / "mec_transferencias_por_mes.csv", index=False, encoding="utf-8")

    resumo = tabela.groupby(["ano", "no_orcamento_mec", "acao", "nome_acao"], as_index=False)["valor"].sum()
    print(f"{len(sys.argv) - 1} meses lidos. {len(tabela)} linhas. Tabela em {saida}\n")
    print(resumo.sort_values("valor", ascending=False).head(15).to_string(index=False))


if __name__ == "__main__":
    main()
