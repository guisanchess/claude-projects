"""Coleta, registro e pontuação de processos e denúncias (ideia 1).

Fluxo, em quatro etapas:

1. coletores.py  baixa listas de notícias oficiais (PGR/MPF e PF).
2. texto.py      procura nomes de agentes públicos nessas notícias e sugere uma fase.
3. (você)        confere cada candidato na fonte e copia para data/curadoria/registros.csv.
4. score.py      valida os registros confirmados e calcula o indicador por pessoa.

O passo 3 é humano de propósito: o código só sugere, nunca acusa ninguém sozinho.
"""
