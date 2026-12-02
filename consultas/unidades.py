"""Comandos SQL da tabela UNIDADE_ACADEMICA."""

from db import consultar, transacao


def listar_unidades():
    # LEFT JOIN: mantém na lista as unidades que não têm projeto (contagem 0).
    return consultar(
        """
        SELECT u.sigla, u.nome, COUNT(p.numero_processo) AS quantidade_projetos
        FROM UNIDADE_ACADEMICA u
        LEFT JOIN PROJETO p ON p.UNIDADE_ACADEMICA_sigla = u.sigla
        GROUP BY u.sigla, u.nome
        ORDER BY u.nome
        """
    )


def opcoes_unidades():
    """Pares (sigla, texto) para as listas de seleção."""
    linhas = consultar("SELECT sigla, nome FROM UNIDADE_ACADEMICA ORDER BY sigla")
    return [(u["sigla"], f"{u['sigla']} - {u['nome']}") for u in linhas]


def inserir_unidade(sigla, nome):
    with transacao() as cursor:
        cursor.execute(
            "INSERT INTO UNIDADE_ACADEMICA (sigla, nome) VALUES (%s, %s)",
            (sigla, nome),
        )
