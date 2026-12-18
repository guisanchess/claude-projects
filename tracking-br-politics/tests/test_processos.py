"""Testes da ideia 1 com pessoas e notícias inventadas.

Rodar: python -m pytest tests
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from tbp.processos.coletores import FONTES, extrair_itens  # noqa: E402
from tbp.processos.esquema import COLUNAS_REGISTRO  # noqa: E402
from tbp.processos.score import ranking, situacao_dos_casos, validar  # noqa: E402
from tbp.processos.texto import contem_nome, sugerir_areas, sugerir_fase  # noqa: E402


# ---------- texto ----------

def test_contem_nome_ignora_acento_e_exige_palavra_inteira():
    assert contem_nome("PGR denuncia deputado Joao da Silveira por peculato", "João da Silveira")
    assert not contem_nome("Joao da Silveirinha", "João da Silveira")
    assert not contem_nome("Silva foi citado", "Silva")  # uma palavra só não vale


def test_sugerir_fase_respeita_ordem_das_regras():
    assert sugerir_fase("MPF pede recebimento da denúncia contra prefeito") == "denuncia"
    assert sugerir_fase("Supremo aceita denúncia e torna réu deputado") == "reu"
    assert sugerir_fase("MPF pede condenação de ex-senador") == "reu"
    assert sugerir_fase("Tribunal condena ex-ministro por corrupção") == "condenacao"
    assert sugerir_fase("Condenação transitou em julgado") == "condenacao_definitiva"
    assert sugerir_fase("STF arquiva inquérito") == "arquivamento"
    assert sugerir_fase("PF deflagra operação contra desvio de emendas") == "investigacao"
    assert sugerir_fase("Evento sobre transparência") is None


def test_sugerir_areas():
    assert sugerir_areas("propina e lavagem de dinheiro") == ["corrupcao", "lavagem"]
    assert sugerir_areas("fraude em licitação e desvio") == ["desvio", "fraude_licitacao"]


# ---------- coletor ----------

HTML_PF = """
<html><body>
<div class="item"><span>Operação PF</span>
  <a href="/pf/pt-br/assuntos/noticias/2026/12/pf-deflagra-operacao-exemplo-contra-desvio">PF deflagra Operação Exemplo contra desvio de verbas</a>
  <p>Resumo da operação.</p><span>publicado 17/12/2026 08h30 Notícia</span></div>
<div class="item">
  <a href="/pf/pt-br/assuntos/noticias/ultimas-noticias?b_start:int=60">Próximo »</a></div>
<a href="/pf/pt-br/assuntos/noticias/2026/12/pf-deflagra-operacao-exemplo-contra-desvio">PF deflagra Operação Exemplo contra desvio de verbas</a>
</body></html>
"""


def test_extrair_itens_pf():
    itens = extrair_itens(HTML_PF, FONTES["pf"], "https://www.gov.br/pf/pt-br/assuntos/noticias/ultimas-noticias")
    assert len(itens) == 1  # paginação ignorada, repetido ignorado
    item = itens[0]
    assert item["url"].startswith("https://www.gov.br/pf/pt-br/assuntos/noticias/2026/12/")
    assert item["data"] == "2026-12-17"
    assert item["orgao"] == "PF"


# ---------- score ----------

def _registro(**campos):
    base = {c: "" for c in COLUNAS_REGISTRO}
    base.update(
        {
            "pessoa_nome": "Pessoa Ficticia",
            "cargo": "Deputado(a) federal",
            "orgao_fonte": "STF",
            "area": "corrupcao",
            "url_fonte": "https://portal.stf.jus.br/exemplo",
            "status_revisao": "confirmado",
        }
    )
    base.update(campos)
    return base


def test_score_usa_situacao_atual_de_cada_caso():
    registros = pd.DataFrame(
        [
            # Caso 1 da pessoa A: investigação -> denúncia -> réu (vale 4)
            _registro(id_registro="1", pessoa_id="a", numero_processo="INQ 1", fase="investigacao", data_evento="2024-01-10"),
            _registro(id_registro="2", pessoa_id="a", numero_processo="INQ 1", fase="denuncia", data_evento="2024-06-01"),
            _registro(id_registro="3", pessoa_id="a", numero_processo="INQ 1", fase="reu", data_evento="2025-02-01"),
            # Caso 2 da pessoa A: investigação arquivada (vale 0)
            _registro(id_registro="4", pessoa_id="a", numero_processo="INQ 2", fase="investigacao", data_evento="2023-01-01"),
            _registro(id_registro="5", pessoa_id="a", numero_processo="INQ 2", fase="arquivamento", data_evento="2023-09-01"),
            # Pessoa B: uma investigação (vale 1) e um registro pendente (não conta)
            _registro(id_registro="6", pessoa_id="b", numero_processo="", fase="investigacao", data_evento="2025-05-05"),
            _registro(id_registro="7", pessoa_id="b", numero_processo="", fase="condenacao", data_evento="2025-06-06", status_revisao="pendente"),
        ]
    )
    assert validar(registros).empty

    casos = situacao_dos_casos(registros)
    assert len(casos) == 3

    tabela = ranking(registros).set_index("pessoa_id")
    assert tabela.loc["a", "pontos"] == 4
    assert tabela.loc["a", "casos"] == 2
    assert tabela.loc["a", "arquivamento"] == 1
    assert tabela.loc["b", "pontos"] == 1


def test_validar_recusa_link_nao_oficial_e_fase_invalida():
    registros = pd.DataFrame(
        [
            _registro(id_registro="1", pessoa_id="a", fase="suspeito", data_evento="2025-01-01"),
            _registro(id_registro="2", pessoa_id="a", fase="denuncia", data_evento="2025-01-01", url_fonte="https://jornal.com/x"),
            _registro(id_registro="3", pessoa_id="a", fase="denuncia", data_evento="2025-01-01", url_fonte="https://gov.br.falso.com/x"),
        ]
    )
    motivos = set(validar(registros)["coluna"])
    assert motivos == {"fase", "url_fonte"}
    assert (validar(registros)["coluna"] == "url_fonte").sum() == 2


def test_gerar_candidatos():
    import importlib

    modulo = importlib.import_module("04_gerar_candidatos")
    pessoas = pd.DataFrame(
        [{"pessoa_id": "camara:1", "nome": "Fulano de Tal", "apelidos": "Fulano Tal", "cargo": "Deputado(a) federal"}]
    )
    noticias = pd.DataFrame(
        [
            {"orgao": "PGR", "titulo": "PGR denuncia deputado Fulano de Tal por peculato", "resumo": "", "url": "https://www.mpf.mp.br/x", "data": "2026-12-01"},
            {"orgao": "PF", "titulo": "PF faz operação no Acre", "resumo": "", "url": "https://www.gov.br/pf/y", "data": "2026-12-02"},
        ]
    )
    candidatos = modulo.gerar(pessoas, noticias)
    assert len(candidatos) == 1
    assert candidatos.iloc[0]["fase_sugerida"] == "denuncia"
    assert candidatos.iloc[0]["areas_sugeridas"] == "peculato"
    assert candidatos.iloc[0]["status_revisao"] == "pendente"
