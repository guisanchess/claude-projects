"""Passo 3 da ideia 1: cruzar notícias com a lista de pessoas e gerar candidatos.

Para cada notícia, procura o nome (e os apelidos) de cada pessoa no título e no
resumo. Com --texto-completo, baixa também o corpo da notícia (mais lento, mais
achados). Cada achado vira uma linha em data/curadoria/candidatos.csv com fase e
área *sugeridas* e status "pendente".

O que fazer depois: abrir cada link, conferir, e copiar só os confirmados para
data/curadoria/registros.csv, ajustando fase, data do evento e número do processo.

Rodar a partir da pasta do projeto:
    python scripts/04_gerar_candidatos.py
    python scripts/04_gerar_candidatos.py --texto-completo
"""

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from tbp.processos.coletores import baixar_texto  # noqa: E402
from tbp.processos.texto import contem_nome, sugerir_areas, sugerir_fase  # noqa: E402


def nomes_da_pessoa(linha: pd.Series) -> list[str]:
    nomes = [linha["nome"]]
    nomes += [n.strip() for n in str(linha.get("apelidos", "")).split(";") if n.strip()]
    return nomes


def gerar(pessoas: pd.DataFrame, noticias: pd.DataFrame, texto_completo: bool = False) -> pd.DataFrame:
    achados = []
    for _, noticia in noticias.iterrows():
        texto = f"{noticia['titulo']} {noticia.get('resumo', '')}"
        if texto_completo:
            try:
                texto += " " + baixar_texto(noticia["url"])
                time.sleep(1)
            except Exception as erro:
                print(f"  não baixei {noticia['url']}: {erro}")
        for _, pessoa in pessoas.iterrows():
            if any(contem_nome(texto, n) for n in nomes_da_pessoa(pessoa)):
                achados.append(
                    {
                        "pessoa_id": pessoa["pessoa_id"],
                        "pessoa_nome": pessoa["nome"],
                        "cargo": pessoa["cargo"],
                        "fase_sugerida": sugerir_fase(texto) or "a_verificar",
                        "areas_sugeridas": ";".join(sugerir_areas(texto)) or "a_verificar",
                        "orgao_fonte": noticia["orgao"],
                        "data_noticia": noticia.get("data"),
                        "titulo_fonte": noticia["titulo"],
                        "url_fonte": noticia["url"],
                        "status_revisao": "pendente",
                    }
                )
    return pd.DataFrame(achados)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--texto-completo", action="store_true")
    args = parser.parse_args()

    pessoas = pd.read_csv(RAIZ / "data" / "processed" / "pessoas.csv", dtype=str).fillna("")
    arquivos = sorted((RAIZ / "data" / "raw").glob("noticias_*.csv"))
    if not arquivos:
        sys.exit("Rode antes: python scripts/03_coletar_noticias_oficiais.py")
    noticias = pd.concat([pd.read_csv(a, dtype=str).fillna("") for a in arquivos], ignore_index=True)

    candidatos = gerar(pessoas, noticias, texto_completo=args.texto_completo)
    saida = RAIZ / "data" / "curadoria" / "candidatos.csv"
    candidatos.to_csv(saida, index=False, encoding="utf-8-sig")
    print(f"{len(noticias)} notícias lidas, {len(candidatos)} candidatos em {saida}")
    print("Lembrete: candidato não é registro. Confira cada link antes de copiar para registros.csv.")


if __name__ == "__main__":
    main()
