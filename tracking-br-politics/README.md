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

### Ideia 1: processos e denúncias

```bash
python scripts/01_listar_pessoas.py              # deputados, senadores e autoridades
python scripts/03_coletar_noticias_oficiais.py   # notícias da PGR/MPF e da PF
python scripts/04_gerar_candidatos.py            # cruza nomes e sugere fase
# confira os candidatos e preencha data/curadoria/registros.csv (veja data/curadoria/LEIA-ME.md)
python scripts/05_validar_e_pontuar.py           # valida e gera o ranking
python scripts/06_atualizar_fases_datajud.py --tribunal stj   # opcional, precisa de credencial do DataJud
```

### Ideia 2: custo por unidade entregue no MEC

1. Baixe o CSV do Acompanhamento Físico-Financeiro do ano que quiser nos dados abertos do SIOP (orcamento.dados.gov.br) e salve em `data/raw/`.
2. Rode:

```bash
python scripts/02_custo_por_entrega_mec.py data/raw/ARQUIVO_2024.csv data/raw/ARQUIVO_2025.csv
```

Use o arquivo `..._FisicoFinanceiro.csv` de dentro do zip. Pode passar um ou mais anos.

Sai `data/processed/mec_custo_por_entrega.csv`, com uma linha por ação do MEC (órgão 26000) e ano. Ações sem entrega registrada ficam com custo vazio.

### Testes

```bash
python -m pytest tests
```

## Estrutura

```
docs/        plano e metodologia
scripts/     scripts numerados, um passo por arquivo
src/tbp/     funções reaproveitáveis (baixar, limpar, calcular)
data/raw/    arquivos baixados das fontes (não vão para o Git)
data/processed/  tabelas geradas pelos scripts (não vão para o Git)
data/curadoria/  decisões humanas: autoridades e registros conferidos (vão para o Git)
tests/       testes pequenos com dados de exemplo
```
