"""Senadores em exercício pela API de Dados Abertos do Senado.

Sobre os dados abertos do Senado: https://www12.senado.leg.br/dados-abertos/sobre
"""

from __future__ import annotations

import requests

URL_ATUAIS = "https://legis.senado.leg.br/dadosabertos/senador/lista/atual.json"


def listar_senadores_em_exercicio() -> list[dict]:
    resp = requests.get(URL_ATUAIS, headers={"Accept": "application/json"}, timeout=30)
    resp.raise_for_status()
    parlamentares = resp.json()["ListaParlamentarEmExercicio"]["Parlamentares"]["Parlamentar"]
    saida = []
    for p in parlamentares:
        ident = p.get("IdentificacaoParlamentar", {})
        saida.append(
            {
                "id": ident.get("CodigoParlamentar"),
                "nome": ident.get("NomeParlamentar"),
                "nome_completo": ident.get("NomeCompletoParlamentar"),
                "siglaPartido": ident.get("SiglaPartidoParlamentar"),
                "siglaUf": ident.get("UfParlamentar"),
            }
        )
    return saida
