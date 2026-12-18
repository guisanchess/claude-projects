# Plano do tracking-br-politics

Versão 1, 18/12/2026. Escrito para ser lido com calma: cada passo diz **o que** fazer e **por que**.

O projeto tem duas ideias que andam em paralelo:

1. **Ranking de agentes públicos** (deputados federais, senadores, ministros do STF e do STJ, ministros de Estado) a partir de dados públicos sobre processos e patrimônio.
2. **Custo e retorno dos programas do MEC**, a partir do orçamento federal e dos indicadores educacionais.

---

## 0. Princípios que valem para as duas ideias

- **Só fonte oficial e verificável.** Cada número do projeto aponta para o arquivo ou a página de onde veio. Se alguém duvidar, consegue conferir.
- **O mesmo critério para todo mundo.** O código não sabe partido nem nome: ele aplica a mesma regra a cada linha. Partido entra só como coluna de leitura, nunca como peso.
- **Separar fato de interpretação.** O dado bruto (o que a fonte diz) fica numa pasta; o score (a nossa interpretação) fica em outra, com a fórmula escrita.
- **Reprodutível.** Qualquer pessoa roda `python scripts/...` e chega no mesmo resultado. Por isso guardamos a data em que cada arquivo foi baixado.

---

## 1. Ideia 1: ranking de agentes públicos

### 1.1 O problema central, dito de forma honesta

A ideia original fala em "número de denúncias de corrupção" e "valor sob suspeita (enriquecimento)". Ao pesquisar as fontes, encontrei três limites que mudam o desenho:

1. **Não existe uma base oficial e estruturada de "denúncias de corrupção por político".** Processos contra autoridades com foro (deputados, senadores, ministros de Estado) correm no STF; os de outras autoridades, no STJ. A consulta processual desses tribunais é feita processo a processo, pela página, e não há um arquivo para baixar com "parte X, crime Y, fase Z".
2. **A API pública do CNJ (DataJud) não traz o nome das partes** e não cobre o STF. Ela serve para acompanhar um processo cujo número você já sabe, não para descobrir os processos de uma pessoa.
3. **"Valor sob suspeita" não existe como dado estruturado.** Esse valor aparece em denúncias do Ministério Público, decisões e notícias, em texto livre, e muda ao longo do processo.

Por isso, **contar denúncias de forma automática não é viável com qualidade**. O que dá para fazer é uma base **curada à mão, com regras fixas**, mais indicadores automáticos onde os dados existem.

### 1.2 O que cada fonte oferece de fato

| Fonte | O que oferece | Para quem serve | Limitação |
|---|---|---|---|
| Dados Abertos da Câmara (API e arquivos) | Lista de deputados, cota parlamentar (despesas), votações, presença | Deputados federais | Não traz processos judiciais |
| Dados Abertos do Senado | Senadores em exercício, autoria de matérias, despesas da cota (CEAPS) no portal de transparência | Senadores | Idem |
| TSE, dados abertos "Bens de candidatos" | Bens declarados a cada eleição, por candidato, em CSV (zip) | Quem se candidatou: deputados, senadores e ministros que já disputaram eleição | Não cobre ministros do STF e do STJ. O nível de detalhe já mudou por causa da LGPD (em 2022 o TSE restringiu e depois voltou atrás) |
| Portal da Transparência (CGU) | Sanções (CEIS, CNEP, CEAF), servidores, pessoas expostas politicamente, execução da despesa | Cruzamentos (empresas sancionadas, servidores expulsos) | CEIS e CNEP são de empresas; CEAF é de servidores. Não são listas de políticos condenados |
| STF, consulta processual e Corte Aberta | Andamento de cada processo; painéis e bases estatísticas | Inquéritos (INQ) e ações penais (AP) contra autoridades com foro | Sem base com partes para download; segredo de justiça esconde parte dos casos |
| STJ, Portal de Dados Abertos | Espelhos de acórdãos (jurisprudência) | Pesquisa de decisões | Não é uma lista de processos por parte |
| CNJ DataJud (API pública) | Capa e movimentações de processos, com cadastro | Acompanhar um processo já identificado | Sem nome das partes; sem STF |

Fontes de patrimônio de ministros do STF, do STJ e de ministros de Estado: **não encontrei base pública estruturada**. Fica como lacuna declarada.

### 1.3 Metodologia proposta (versão 1)

A ideia é trocar "um score único" por **três indicadores separados**, cada um com a sua fonte. Um score único esconde de onde vem o número; três indicadores lado a lado são mais honestos e mais fáceis de explicar.

**Indicador A: situação processual (curado à mão).**
Cada caso entra numa planilha com o link oficial do processo e **uma única fase**, a mais avançada confirmada na fonte:

| Fase | Significado | Peso sugerido |
|---|---|---|
| 0 | Arquivado ou absolvido | 0 (fica registrado, não pontua) |
| 1 | Investigação aberta (inquérito) | 1 |
| 2 | Denúncia oferecida pelo Ministério Público | 2 |
| 3 | Denúncia recebida (virou réu, ação penal) | 4 |
| 4 | Condenação em primeira decisão | 8 |
| 5 | Condenação definitiva (trânsito em julgado) | 16 |

Por que pesos que dobram: cada fase exige mais prova que a anterior, e uma condenação definitiva não pode valer o mesmo que um inquérito. Os pesos são uma escolha nossa e ficam escritos; dá para testar outros e mostrar que o ranking muda (análise de sensibilidade).

Regras fixas: só crimes contra a administração pública (corrupção, peculato, lavagem ligada a esses casos); um processo conta uma vez; arquivado ou absolvido zera aquele caso; data da última conferência em cada linha.

**Indicador B: variação do patrimônio declarado (automático, TSE).**
Para quem disputou eleição: patrimônio declarado na eleição mais recente menos o da anterior, corrigido pela inflação. Isso **não mede enriquecimento ilícito**: herança, venda de imóvel ou erro de declaração mudam o número. Entra como contexto, nunca como acusação.

**Indicador C: uso de recursos do mandato (automático, Câmara e Senado).**
Gasto da cota parlamentar por mês de mandato, comparado à mediana. Mede uso de dinheiro público, não irregularidade.

### 1.4 Cuidados que ficam escritos no próprio site

- "Investigado" e "denunciado" **não significam culpado**. A página do ranking diz isso no topo.
- Mostramos a fase, não adjetivos. Nada de "corrupto": a linha diz "réu na AP nº X no STF desde [data]", com o link.
- Só dados sobre a função pública. Nada de família, endereço ou vida privada.
- Quem estiver no ranking pode apontar erro; a correção fica registrada no histórico do repositório.

### 1.5 O que dá para automatizar e o que não dá

| Tarefa | Automatizável? |
|---|---|
| Lista de deputados e senadores, partido, estado | Sim (APIs) |
| Despesas da cota parlamentar | Sim (APIs e arquivos) |
| Bens declarados ao TSE | Sim (CSV) |
| Lista de ministros do STF, STJ e de Estado | Quase: são poucos, uma tabela à mão resolve |
| Achar os processos de cada pessoa | Semi: o código cruza notícias oficiais da PGR/MPF e da PF com a lista de pessoas e gera candidatos; você confirma |
| Fase de cada processo | Semi: sugestão automática pelo texto e pelo DataJud; conferência manual na consulta processual |
| "Valor sob suspeita" | Não. Fica fora da versão 1 |


### 1.6 Coleta de processos e denúncias (MPF, PF e Justiça)

Pedido de 18/12/2026: o projeto precisa reunir, de forma que dê para compilar, os dados de processos e denúncias vindos do MPF, da Justiça e da PF. Não existe uma base pronta com isso, então o código monta a base em quatro etapas.

| Etapa | O que faz | Automático? | Script |
|---|---|---|---|
| 1. Pessoas | Deputados e senadores pelas APIs; ministros do STF, do STJ e de Estado à mão em `data/curadoria/autoridades.csv` | Quase todo | `01_listar_pessoas.py` |
| 2. Notícias oficiais | Baixa as listas da sala de imprensa da PGR/MPF e das notícias da PF (título, data, link) | Sim | `03_coletar_noticias_oficiais.py` |
| 3. Candidatos | Procura o nome de cada pessoa nas notícias e sugere fase e área por regras escritas | Sim, mas só sugere | `04_gerar_candidatos.py` |
| 4. Registros | Você abre o link, confere e copia para `data/curadoria/registros.csv`, com a fase, a data do ato e o número do processo | Manual, de propósito | — |
| 5. Ranking | Valida os registros (link oficial, fase e área válidas) e calcula a situação atual de cada caso | Sim | `05_validar_e_pontuar.py` |
| 6. Atualização | Para casos com número CNJ, consulta o DataJud e avisa se apareceu um movimento de outra fase | Sim, mas só avisa | `06_atualizar_fases_datajud.py` |

**Fontes dessa parte e o que cada uma permite:**

| Fonte | O que dá para coletar | O que exige curadoria |
|---|---|---|
| Sala de imprensa da PGR/MPF | Denúncias oferecidas, pedidos de recebimento, ações de improbidade, pedidos de condenação, com título, data e link | Confirmar a pessoa (homônimos), a fase exata e o número do processo |
| Notícias da Polícia Federal | Operações deflagradas, com nome da operação, data e link | A PF quase nunca cita nomes; ligar a operação a uma pessoa depende de outra fonte oficial |
| STF e STJ, consulta processual | Andamento oficial de inquéritos e ações penais | Consulta processo a processo, à mão; não há arquivo com partes para baixar |
| CNJ, DataJud | Movimentações de processos do STJ, TRFs e TJs, com número conhecido | Não traz nome das partes nem cobre o STF; serve só para atualizar casos já registrados. Exige credencial |
| CNJ, Cadastro Nacional de Condenações por Improbidade e Inelegibilidade | Condenações por improbidade registradas pelos tribunais | Consulta pela página; o registro aponta para o processo |

**Por que a etapa 4 é humana:** uma notícia que cita um nome pode falar de um homônimo, de uma testemunha ou de alguém que foi inocentado. O código nunca transforma uma notícia em acusação sozinho. As sugestões ficam em `candidatos.csv`, que o `.gitignore` impede de ir para o GitHub; só os registros conferidos são publicados.

**Valor citado:** a coluna `valor_citado_reais` existe, mas só é preenchida quando a fonte oficial cita um valor (por exemplo, o montante desviado segundo a denúncia). Ele aparece como "valor citado pela fonte", nunca somado como "valor roubado".

---

## 2. Ideia 2: custo e retorno dos programas do MEC

### 2.1 A hipótese simplificada

> Para cada ação orçamentária do MEC, **custo por unidade entregue** = valor pago ÷ quantidade física realizada. O **retorno** é aproximado pela variação de um indicador educacional ligado ao objetivo da ação, no público atendido.

Por que essa hipótese: o orçamento federal já registra, para cada ação, quanto foi pago **e** quanto foi entregue (a meta física). Isso dá um custo unitário com dado oficial, sem inventar nada. O "retorno" é a parte frágil, e o plano trata isso de frente.

### 2.2 Fontes

| Fonte | O que oferece | Uso aqui |
|---|---|---|
| SIOP, dados abertos do Acompanhamento Físico-Financeiro | Por órgão, programa, ação e plano orçamentário: dotação inicial, autorizado, empenhado, liquidado, pago, **meta física na LOA, meta atualizada e físico realizado** | Custo por unidade entregue. O MEC é o órgão 26000 |
| Portal da Transparência (CGU) | Execução da despesa diária, orçamento da despesa, transferências | Conferir os valores e ver para onde o dinheiro foi (estados, municípios, universidades) |
| INEP, dados abertos | Microdados do Censo Escolar, Saeb, Enem, Censo da Educação Superior; resultados do IDEB de 2005 a 2025; indicadores educacionais; painéis do Inep Data | Indicadores de resultado (matrícula, abandono, aprendizado, conclusão) |

### 2.3 Exemplo de como ficaria uma linha

| Ação (exemplo) | Produto | Pago | Realizado | Custo unitário | Indicador de resultado |
|---|---|---|---|---|---|
| Alimentação escolar | aluno atendido | R$ ... | ... alunos | R$/aluno | frequência ou abandono escolar (Censo Escolar) |
| Funcionamento de universidades federais | aluno matriculado | R$ ... | ... alunos | R$/aluno | concluintes (Censo da Educação Superior) |

Os nomes, códigos e valores reais saem do arquivo do SIOP no primeiro script; a tabela acima é só o formato.

### 2.4 Limitações, ditas claramente

- **Correlação não é causa.** Se o abandono caiu no ano em que um programa cresceu, muita coisa mudou junto. A versão 1 mostra as duas séries lado a lado e **não** afirma que uma causou a outra.
- **Unidades diferentes não se comparam.** R$ por aluno atendido e R$ por escola reformada não entram no mesmo ranking. Comparamos ações com o mesmo tipo de produto, ou a mesma ação ao longo dos anos.
- **Meta física às vezes não é preenchida** (o plano orçamentário "0000" não tem produto). Essas linhas ficam de fora do custo unitário e são contadas à parte.
- **Defasagem.** Educação tem efeito lento; o indicador de um ano pode refletir gasto de anos anteriores.
- **Dinheiro transferido** a estados e municípios sai do MEC, mas a entrega acontece lá. O físico registrado pode não capturar tudo.

Um passo seguinte, mais rigoroso (versão 2), seria usar a variação entre municípios que receberam o programa em momentos diferentes. Fica para depois que a versão 1 estiver de pé.

---

## 3. Roteiro em etapas

| Etapa | Ideia 1 | Ideia 2 |
|---|---|---|
| 1 | Baixar lista de deputados da legislatura atual (script 01) | Ler o CSV do SIOP e calcular custo por unidade do MEC (script 02) |
| 2 | Baixar despesas da cota de cada deputado (indicador C) | Escolher 3 ações com produto claro e montar a série de 5 anos |
| 3 | Baixar bens do TSE 2018, 2022 e cruzar pelo nome e UF (indicador B) | Trazer um indicador do INEP para cada uma das 3 ações |
| 4 | Montar a planilha de curadoria processual com 5 casos de teste (indicador A) | Gráfico custo unitário × indicador, com as ressalvas na legenda |
| 5 | Página simples com os três indicadores e as ressalvas | Página simples com as ações e as ressalvas |

---

## Fontes consultadas

- Câmara: https://dadosabertos.camara.leg.br/swagger/api.html
- Câmara, webservices: https://www2.camara.leg.br/transparencia/dados-abertos/dados-abertos-legislativo/webservices
- Senado, sobre dados abertos: https://www12.senado.leg.br/dados-abertos/sobre
- TSE, Bens de candidatos 2022: https://dadosabertos.tse.jus.br/dataset/candidatos-2022
- Portal da Transparência, download de dados: https://portaldatransparencia.gov.br/download-de-dados/
- CNJ, tutorial da API pública do DataJud: https://www.cnj.jus.br/wp-content/uploads/2023/05/tutorial-api-publica-datajud-beta.pdf
- STJ, Portal de Dados Abertos: https://www.stj.jus.br/sites/portalp/Paginas/Comunicacao/Noticias/20052022-Novo-Portal-de-Dados-Abertos-amplia-transparencia-de-acoes-realizadas-no-STJ.aspx
- STF, Corte Aberta: https://portal.stf.jus.br/hotsites/corteaberta/
- SIOP, dicionário de dados do Acompanhamento Físico-Financeiro 2025: https://orcamento.dados.gov.br/siopdoc/lib/exe/fetch.php/acesso_publico:dados_abertos:dicionario_de_dados_affo_2025_final_v22-05-2026.pdf
- INEP, dados abertos: https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos
- INEP, resultados do IDEB: https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados/2005-2025
- MPF, sala de imprensa da PGR: https://www.mpf.mp.br/o-mpf/unidades/procuradoria-geral-da-republica-pgr/noticias
- Polícia Federal, últimas notícias: https://www.gov.br/pf/pt-br/assuntos/noticias/ultimas-noticias
- CNJ, Cadastro Nacional de Condenações por Improbidade: https://www.cnj.jus.br/cnj-facilita-acesso-ao-cadastro-de-condenados-por-improbidade-administrativa/
