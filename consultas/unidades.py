"""Comandos SQL da tabela UNIDADE_ACADEMICA."""

from db import consultar, consultar_um, transacao
from erros import RegraVioladaError, contagem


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


def buscar_unidade(sigla):
    return consultar_um(
        "SELECT sigla, nome FROM UNIDADE_ACADEMICA WHERE sigla = %s", (sigla,)
    )


def atualizar_unidade(sigla, nome):
    with transacao() as cursor:
        cursor.execute(
            "UPDATE UNIDADE_ACADEMICA SET nome = %s WHERE sigla = %s", (nome, sigla)
        )


def excluir_unidade(sigla):
    """Exclui a unidade, se não tiver servidores nem projetos."""
    with transacao() as cursor:
        cursor.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM SERVIDOR WHERE UNIDADE_ACADEMICA_sigla = %s),
                (SELECT COUNT(*) FROM PROJETO  WHERE UNIDADE_ACADEMICA_sigla = %s)
            """,
            (sigla, sigla),
        )
        servidores, projetos = cursor.fetchone()
        motivos = []
        if servidores:
            motivos.append(contagem(servidores, "servidor lotado", "servidores lotados"))
        if projetos:
            motivos.append(contagem(projetos, "projeto vinculado", "projetos vinculados"))
        if motivos:
            raise RegraVioladaError(
                f"Não é possível excluir: esta unidade tem {' e '.join(motivos)}."
            )
        cursor.execute("DELETE FROM UNIDADE_ACADEMICA WHERE sigla = %s", (sigla,))
