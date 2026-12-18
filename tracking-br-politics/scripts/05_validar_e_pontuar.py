"""Passo 4 da ideia 1: validar os registros confirmados e calcular o ranking.

Rodar a partir da pasta do projeto:
    python scripts/05_validar_e_pontuar.py

Saídas:
- data/processed/casos.csv    uma linha por caso, com a fase atual e o link
- data/processed/ranking.csv  uma linha por pessoa, com pontos e contagem por fase
"""

import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from tbp.processos.score import ranking, situacao_dos_casos, validar  # noqa: E402


def main() -> None:
    registros = pd.read_csv(RAIZ / "data" / "curadoria" / "registros.csv", dtype=str)
    problemas = validar(registros)
    if not problemas.empty:
        print("Corrija estes pontos em data/curadoria/registros.csv antes de pontuar:\n")
        print(problemas.to_string(index=False))
        sys.exit(1)

    pasta = RAIZ / "data" / "processed"
    pasta.mkdir(parents=True, exist_ok=True)
    casos = situacao_dos_casos(registros)
    tabela = ranking(registros)
    casos.to_csv(pasta / "casos.csv", index=False, encoding="utf-8-sig")
    tabela.to_csv(pasta / "ranking.csv", index=False, encoding="utf-8-sig")

    print(f"{len(casos)} casos de {tabela.shape[0]} pessoas.")
    print("Lembrete: investigado ou denunciado não significa culpado.\n")
    print(tabela.head(20).to_string(index=False))


if __name__ == "__main__":
    main()
