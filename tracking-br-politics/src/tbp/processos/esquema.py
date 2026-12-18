"""Regras fixas da ideia 1: fases, pesos, colunas e domínios aceitos.

Tudo que define o critério está neste arquivo. Mudar um peso aqui muda o ranking
de todo mundo do mesmo jeito, e o histórico do Git mostra quem mudou e quando.
"""

from __future__ import annotations

# Fases, da menos para a mais avançada. "arquivamento" e "absolvicao" encerram o caso
# sem pontuar. A ordem importa: ela decide qual fase "vence" quando há empate de data.
FASES = [
    "arquivamento",          # inquérito ou ação arquivados
    "absolvicao",            # absolvido
    "investigacao",          # inquérito, operação policial, busca e apreensão
    "denuncia",              # Ministério Público ofereceu denúncia (ou ação de improbidade)
    "reu",                   # denúncia recebida: virou réu numa ação penal
    "condenacao",            # condenado, ainda cabe recurso
    "condenacao_definitiva", # trânsito em julgado
]

# Pesos que dobram a cada fase: cada fase exige mais prova que a anterior.
PESOS = {
    "arquivamento": 0,
    "absolvicao": 0,
    "investigacao": 1,
    "denuncia": 2,
    "reu": 4,
    "condenacao": 8,
    "condenacao_definitiva": 16,
}

FASES_QUE_ENCERRAM = {"arquivamento", "absolvicao"}

# Órgãos de onde um registro pode vir.
ORGAOS = {"PF", "MPF", "PGR", "STF", "STJ", "TRF", "TSE", "CNJ", "TCU", "CGU", "OUTRO_TRIBUNAL"}

# Áreas que entram no indicador (crimes e ilícitos contra a administração pública).
AREAS = {"corrupcao", "peculato", "lavagem", "desvio", "fraude_licitacao", "improbidade", "organizacao_criminosa"}

# Um registro só é aceito se o link apontar para um destes domínios oficiais.
DOMINIOS_OFICIAIS = (
    "gov.br",
    "mpf.mp.br",
    "mp.br",
    "jus.br",
    "leg.br",
)

COLUNAS_REGISTRO = [
    "id_registro",       # texto único, ex.: 2026-0001
    "pessoa_id",         # id da tabela de pessoas (ex.: camara:204554, senado:5012, stf:nome-sobrenome)
    "pessoa_nome",
    "cargo",
    "fase",              # uma das FASES
    "orgao_fonte",       # um dos ORGAOS
    "area",              # uma das AREAS
    "numero_processo",   # quando houver (ex.: AP 1234, INQ 4567, número CNJ)
    "data_evento",       # AAAA-MM-DD: data do fato processual, não da notícia
    "url_fonte",         # link oficial que comprova o registro
    "titulo_fonte",
    "valor_citado_reais",# só se a fonte oficial citar um valor; senão vazio
    "status_revisao",    # confirmado | descartado | pendente
    "revisado_em",       # AAAA-MM-DD
    "observacao",
]
