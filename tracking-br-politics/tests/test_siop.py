"""Teste com um CSV inventado de 5 linhas, só para conferir a lógica do cálculo.

Rodar: python -m pytest tests
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tbp.siop import custo_por_entrega, ler_affo  # noqa: E402

CSV_EXEMPLO = """orgao;tipocaptacao;acao;tituloacao;descricaoproduto;descricaounidademedida;pago;realizadoloa
26000;Captação por Localizador;0001;Acao A;Aluno atendido;unidade;1.000,00;10
26000;Captação por Localizador;0001;Acao A;Aluno atendido;unidade;500,00;5
26000;Captação por Plano Orçamentário;0001;Acao A;Aluno atendido;unidade;1.500,00;15
26000;Captação por Localizador;0002;Acao B;;;300,00;0
36000;Captação por Localizador;0003;Outro ministerio;Pessoa;unidade;999,00;1
"""


def test_custo_por_entrega(tmp_path):
    arquivo = tmp_path / "affo.csv"
    arquivo.write_text(CSV_EXEMPLO, encoding="utf-8")

    tabela = custo_por_entrega(ler_affo(arquivo))

    # Só a ação A tem físico realizado; a B fica com custo vazio; outro ministério fica de fora.
    # A linha por plano orçamentário repete o dinheiro e não pode ser somada.
    assert list(tabela["acao"]) == ["0001", "0002"]
    linha = tabela.iloc[0]
    assert linha["pago"] == 1500.0
    assert linha["realizadoloa"] == 15
    assert linha["custo_por_unidade"] == 100.0

    sem_entrega = tabela.iloc[1]
    assert sem_entrega["pago_sem_fisico_registrado"] == 300.0
    assert sem_entrega["custo_por_unidade"] != sem_entrega["custo_por_unidade"]  # NaN
