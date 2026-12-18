"""Teste com um CSV inventado de 4 linhas, só para conferir a lógica do cálculo.

Rodar: python -m pytest tests
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tbp.siop import custo_por_entrega, ler_affo  # noqa: E402

CSV_EXEMPLO = """orgao;acao;tituloacao;descricaoproduto;unidademedida;pago;realizadoloa
26000;0001;Acao A;Aluno atendido;unidade;1.000,00;10
26000;0001;Acao A;Aluno atendido;unidade;500,00;5
26000;0002;Acao B;;;300,00;0
36000;0003;Outro ministerio;Pessoa;unidade;999,00;1
"""


def test_custo_por_entrega(tmp_path):
    arquivo = tmp_path / "affo.csv"
    arquivo.write_text(CSV_EXEMPLO, encoding="utf-8")

    tabela = custo_por_entrega(ler_affo(arquivo))

    # Só a ação A tem físico realizado; outro ministério fica de fora.
    assert list(tabela["acao"]) == ["0001"]
    linha = tabela.iloc[0]
    assert linha["pago"] == 1500.0
    assert linha["realizadoloa"] == 15
    assert linha["custo_por_unidade"] == 100.0
