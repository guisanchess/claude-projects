"""Teste com um CSV inventado, só para conferir o filtro e a soma."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tbp.transferencias import ler_transferencias, somar_por_favorecido  # noqa: E402

CAB = '"ANO / MÊS";"TIPO FAVORECIDO";"UF";"CÓDIGO MUNICÍPIO SIAFI";"NOME MUNICÍPIO";"CÓDIGO ÓRGÃO SIAFI";"AÇÃO";"NOME AÇÃO";"VALOR TRANSFERIDO"\n'
LINHAS = [
    '"202501";"Municipal";"SP";"7107";"SAO PAULO";"26298";"00PI";"PNAE";"1.000,50"\n',
    '"202502";"Municipal";"SP";"7107";"SAO PAULO";"26298";"00PI";"PNAE";"999,50"\n',
    '"202501";"Municipal";"SP";"7107";"SAO PAULO";"-1";"00SB";"FUNDEB UNIAO";"10,00"\n',
    '"202501";"Municipal";"SP";"7107";"SAO PAULO";"-1";"0C33";"FUNDEB";"20,00"\n',
    '"202501";"Municipal";"SP";"7107";"SAO PAULO";"36000";"8585";"SAUDE";"99,00"\n',
]


def test_filtro_e_soma(tmp_path):
    arquivo = tmp_path / "t.csv"
    arquivo.write_text(CAB + "".join(LINHAS), encoding="latin-1")

    tabela = somar_por_favorecido(ler_transferencias(arquivo), acoes_mec={"00PI", "00SB"})

    # Saúde fica de fora; PNAE soma os dois meses; 0C33 entra marcada como fora do MEC.
    por_acao = dict(zip(tabela["acao"], tabela["valor"]))
    assert por_acao == {"00PI": 2000.0, "0C33": 20.0, "00SB": 10.0}
    assert dict(zip(tabela["acao"], tabela["no_orcamento_mec"]))["0C33"] == "não"
