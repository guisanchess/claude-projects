"""Passo 1 da ideia 2: custo por unidade entregue de cada ação do MEC.

Entrada: o CSV do Acompanhamento Físico-Financeiro do SIOP (dados abertos
em orcamento.dados.gov.br), salvo em data/raw/.

Rodar a partir da pasta do projeto:
    python scripts/02_custo_por_entrega_mec.py data/raw/NOME_DO_ARQUIVO.csv
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from tbp.siop import custo_por_entrega, ler_affo  # noqa: E402


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)

    df = ler_affo(sys.argv[1])
    tabela = custo_por_entrega(df)

    saida = RAIZ / "data" / "processed" / "mec_custo_por_entrega.csv"
    saida.parent.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(saida, index=False, encoding="utf-8-sig")

    print(f"{len(tabela)} ações do MEC com meta física realizada. Tabela em {saida}\n")
    print(tabela.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
