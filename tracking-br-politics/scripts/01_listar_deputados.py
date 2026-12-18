"""Passo 1 da ideia 1: baixar a lista de deputados em exercício.

Por que começar aqui: é a "tabela mestre" da ideia 1. Todo indicador depois
(despesas, bens no TSE, processos) vai ser ligado a esta lista pelo id da Câmara.

Rodar a partir da pasta do projeto:
    python scripts/01_listar_deputados.py
"""

import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from tbp.camara import listar_deputados_em_exercicio  # noqa: E402


def main() -> None:
    deputados = listar_deputados_em_exercicio()
    df = pd.DataFrame(deputados)

    colunas = ["id", "nome", "siglaPartido", "siglaUf", "idLegislatura", "uri"]
    df = df[[c for c in colunas if c in df.columns]]

    saida = RAIZ / "data" / "processed" / "deputados.csv"
    saida.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(saida, index=False, encoding="utf-8-sig")

    print(f"{len(df)} deputados salvos em {saida}")
    print("\nDeputados por partido (só para conferir que os dados chegaram):")
    print(df["siglaPartido"].value_counts().to_string())


if __name__ == "__main__":
    main()
