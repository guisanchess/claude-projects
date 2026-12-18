"""Passo 2 da ideia 1: baixar listas de notícias oficiais da PGR/MPF e da PF.

Rodar a partir da pasta do projeto:
    python scripts/03_coletar_noticias_oficiais.py            # 5 páginas de cada
    python scripts/03_coletar_noticias_oficiais.py --paginas 20

Saída: data/raw/noticias_pgr.csv e data/raw/noticias_pf.csv (com a data da coleta).
"""

import argparse
import sys
from datetime import date
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from tbp.processos.coletores import FONTES, coletar  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--paginas", type=int, default=5)
    args = parser.parse_args()

    pasta = RAIZ / "data" / "raw"
    pasta.mkdir(parents=True, exist_ok=True)
    for fonte in FONTES.values():
        try:
            itens = coletar(fonte, max_paginas=args.paginas)
        except Exception as erro:
            print(f"{fonte.nome}: falhou ({erro})")
            continue
        df = pd.DataFrame(itens)
        df["coletado_em"] = date.today().isoformat()
        arquivo = pasta / f"noticias_{fonte.nome}.csv"
        df.to_csv(arquivo, index=False, encoding="utf-8-sig")
        print(f"{fonte.nome}: {len(df)} notícias em {arquivo}")
        if df.empty:
            print("  Vazio: o HTML pode ter mudado. Veja PADRAO_LINK em src/tbp/processos/coletores.py.")


if __name__ == "__main__":
    main()
