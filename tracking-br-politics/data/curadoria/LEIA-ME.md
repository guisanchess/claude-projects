# Curadoria: como preencher

Esta pasta vai para o Git, porque é aqui que ficam as decisões humanas do projeto.

## autoridades.csv

Ministros do STF, do STJ e de Estado. São poucos e mudam pouco, então entram à mão.
Confira cada nome no site oficial do órgão (STF, STJ ou Planalto) no dia em que preencher.

| coluna | exemplo |
|---|---|
| pessoa_id | `stf:primeiro-ultimo-nome` |
| nome | nome como aparece nas notícias oficiais |
| apelidos | outras formas do nome, separadas por `;` |
| cargo | `Ministro(a) do STF`, `Ministro(a) do STJ`, `Ministro(a) de Estado` |
| partido | vazio para ministros de tribunais |
| uf | vazio quando não se aplica |

### Última conferência (18/12/2026)

- **STF:** 10 ministros, conferidos na página "Composição atual" do portal do STF (página atualizada em 18/10/2025). A 11ª cadeira, deixada por Barroso, segue vaga: o Senado rejeitou o indicado e não houve nova posse até esta data.
- **STJ:** 31 ministros, conferidos no PDF "Composição do STJ" do site do STJ, datado de 17/12/2026. Duas cadeiras estão vagas. Marco Buzzi aparece no documento como "em disponibilidade" e foi mantido na lista.
- **Ministros de Estado:** ainda fora. A página oficial do Planalto bloqueou o acesso automático nesta data. Como o novo mandato começa em 1º/01/2027 e a equipe muda, o melhor é preencher pela lista oficial depois da posse, com o partido de cada um.

## candidatos.csv (gerado pelo script 04)

Sugestões automáticas. **Não é registro.** Abra cada link e decida.

## registros.csv

Só o que você conferiu na fonte. Regras:

1. **Uma linha por evento**: abertura de inquérito, denúncia, recebimento, condenação, arquivamento. Quando um caso avança, adicione uma linha nova; não apague a antiga. Assim o histórico fica visível.
2. **data_evento** é a data do ato (ex.: dia em que o STF recebeu a denúncia), não a data da notícia, quando a fonte informar.
3. **numero_processo** liga os eventos do mesmo caso (ex.: `AP 1234`, `INQ 4567` ou o número CNJ de 20 dígitos). Use sempre o mesmo formato para o mesmo caso.
4. **url_fonte** precisa ser de domínio oficial (`gov.br`, `mpf.mp.br`, `jus.br`, `leg.br`). Notícia de jornal serve para achar o caso, mas o registro aponta para a fonte oficial.
5. **valor_citado_reais**: só se a fonte oficial citar um valor (por exemplo, "desvio de R$ 2 milhões" na denúncia). Senão, deixe vazio.
6. **status_revisao**: `confirmado`, `descartado` (homônimo, fora do escopo) ou `pendente`.

Fases aceitas: `investigacao`, `denuncia`, `reu`, `condenacao`, `condenacao_definitiva`, `arquivamento`, `absolvicao`.
Áreas aceitas: `corrupcao`, `peculato`, `lavagem`, `desvio`, `fraude_licitacao`, `improbidade`, `organizacao_criminosa`.
