"""Passo opcional da ideia 1: conferir no DataJud se algum caso mudou de fase.

Para cada caso confirmado com número CNJ (20 dígitos) e tribunal coberto pelo
DataJud (STJ, TRFs, TJs...), consulta as movimentações e mostra quando a fase
sugerida pelo DataJud é diferente da registrada. Não altera nada sozinho: você
confere e, se for o caso, adiciona um novo registro com a nova fase.

Antes de rodar, defina a credencial (veja src/tbp/processos/datajud.py).

    python scripts/06_atualizar_fases_datajud.py --tribunal stj
"""

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from tbp.processos.datajud import buscar_processo, fase_pelos_movimentos  # noqa: E402
from tbp.processos.score import situacao_dos_casos  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tribunal", required=True, help="ex.: stj, trf1")
    args = parser.parse_args()

    registros = pd.read_csv(RAIZ / "data" / "curadoria" / "registros.csv", dtype=str)
    casos = situacao_dos_casos(registros)
    casos = casos[casos["caso"].str.replace(r"\D", "", regex=True).str.len() == 20]
    if casos.empty:
        print("Nenhum caso com número CNJ de 20 dígitos.")
        return

    for _, caso in casos.iterrows():
        numero = re.sub(r"\D", "", caso["caso"])
        try:
            achados = buscar_processo(args.tribunal, numero)
        except Exception as erro:
            print(f"{caso['caso']}: erro ({erro})")
            continue
        if not achados:
            print(f"{caso['caso']}: não encontrado no índice {args.tribunal}")
            continue
        fase, data = fase_pelos_movimentos(achados[0])
        if fase and fase != caso["fase"]:
            print(f"{caso['pessoa_nome']} | {caso['caso']}: registrado '{caso['fase']}', DataJud sugere '{fase}' em {data}")
        else:
            print(f"{caso['caso']}: sem mudança")


if __name__ == "__main__":
    main()
