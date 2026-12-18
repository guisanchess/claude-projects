# tracking-br-politics

Projeto de aprendizado com dados públicos brasileiros, em duas frentes:

1. **Ranking de agentes públicos**: deputados federais, senadores, ministros do STF, do STJ e de Estado, a partir de dados oficiais sobre situação processual, patrimônio declarado e uso de recursos do mandato.
2. **Custo e retorno dos programas do MEC**: custo por unidade entregue de cada ação orçamentária, ao lado de indicadores educacionais do INEP.

O plano completo, com fontes, metodologia e limitações, está em [docs/PLANO.md](docs/PLANO.md).

> Aviso: estar investigado ou denunciado não significa ser culpado. Este projeto mostra a fase de cada processo com link para a fonte oficial e aplica a mesma regra a todas as pessoas, de qualquer partido.

## Como rodar

Requer Python 3.10 ou mais novo.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
```

### Script 01: lista de deputados (ideia 1)

```bash
python scripts/01_listar_deputados.py
```

Baixa da API de Dados Abertos da Câmara a lista de deputados em exercício e salva em `data/processed/deputados.csv`.

### Script 02: custo por unidade entregue no MEC (ideia 2)

1. Baixe o CSV do Acompanhamento Físico-Financeiro do ano que quiser nos dados abertos do SIOP (orcamento.dados.gov.br) e salve em `data/raw/`.
2. Rode:

```bash
python scripts/02_custo_por_entrega_mec.py data/raw/NOME_DO_ARQUIVO.csv
```

Sai `data/processed/mec_custo_por_entrega.csv`, com o custo por unidade de cada ação do MEC (órgão 26000) que tem meta física.

## Estrutura

```
docs/        plano e metodologia
scripts/     scripts numerados, um passo por arquivo
src/tbp/     funções reaproveitáveis (baixar, limpar, calcular)
data/raw/    arquivos baixados das fontes (não vão para o Git)
data/processed/  tabelas geradas pelos scripts (não vão para o Git)
tests/       testes pequenos com dados de exemplo
```
