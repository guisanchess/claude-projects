"""Passo 1 da ideia 2: custo por unidade entregue de cada ação do MEC.

Entrada: o CSV do Acompanhamento Físico-Financeiro do SIOP (dados abertos
em orcamento.dados.gov.br), salvo em data/raw/.

Rodar a partir da pasta do projeto (um ou mais anos):
    python scripts/02_custo_por_entrega_mec.py data/raw/ARQUIVO_2024.csv data/raw/ARQUIVO_2025.csv
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

import pandas as pd  # noqa: E402

from tbp.siop import custo_por_entrega, ler_affo  # noqa: E402


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    tabela = pd.concat([custo_por_entrega(ler_affo(arq)) for arq in sys.argv[1:]], ignore_index=True)

    saida = RAIZ / "data" / "processed" / "mec_custo_por_entrega.csv"
    saida.parent.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(saida, index=False, encoding="utf-8-sig")

    print(f"{len(tabela)} linhas (ação x ano) do MEC. Tabela em {saida}\n")
    print(tabela.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
