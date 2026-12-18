"""Passo 1 da ideia 1: montar a tabela de pessoas acompanhadas.

Baixa deputados (Câmara) e senadores (Senado) em exercício e junta com
data/curadoria/autoridades.csv (ministros do STF, do STJ e de Estado, preenchido
à mão porque são poucos e não há API única para eles).

Saída: data/processed/pessoas.csv, com uma coluna pessoa_id que liga tudo depois.

Rodar a partir da pasta do projeto:
    python scripts/01_listar_pessoas.py
"""

import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from tbp.camara import listar_deputados_em_exercicio  # noqa: E402
from tbp.senado import listar_senadores_em_exercicio  # noqa: E402


def main() -> None:
    partes = []

    try:
        dep = pd.DataFrame(listar_deputados_em_exercicio())
        partes.append(
            pd.DataFrame(
                {
                    "pessoa_id": "camara:" + dep["id"].astype(str),
                    "nome": dep["nome"],
                    "apelidos": "",
                    "cargo": "Deputado(a) federal",
                    "partido": dep["siglaPartido"],
                    "uf": dep["siglaUf"],
                }
            )
        )
        print(f"Câmara: {len(dep)} deputados")
    except Exception as erro:  # uma fonte fora do ar não impede as outras
        print(f"Câmara falhou: {erro}")

    try:
        sen = pd.DataFrame(listar_senadores_em_exercicio())
        partes.append(
            pd.DataFrame(
                {
                    "pessoa_id": "senado:" + sen["id"].astype(str),
                    "nome": sen["nome"],
                    "apelidos": sen["nome_completo"].fillna(""),
                    "cargo": "Senador(a)",
                    "partido": sen["siglaPartido"],
                    "uf": sen["siglaUf"],
                }
            )
        )
        print(f"Senado: {len(sen)} senadores")
    except Exception as erro:
        print(f"Senado falhou: {erro}")

    arquivo_aut = RAIZ / "data" / "curadoria" / "autoridades.csv"
    if arquivo_aut.exists():
        aut = pd.read_csv(arquivo_aut, dtype=str).fillna("")
        if not aut.empty:
            partes.append(aut)
        print(f"Autoridades (manual): {len(aut)}")

    if not partes:
        sys.exit("Nenhuma fonte respondeu.")
    pessoas = pd.concat(partes, ignore_index=True)
    saida = RAIZ / "data" / "processed" / "pessoas.csv"
    saida.parent.mkdir(parents=True, exist_ok=True)
    pessoas.to_csv(saida, index=False, encoding="utf-8-sig")
    print(f"\n{len(pessoas)} pessoas salvas em {saida}")


if __name__ == "__main__":
    main()
