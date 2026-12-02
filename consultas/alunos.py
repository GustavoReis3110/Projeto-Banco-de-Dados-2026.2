"""Comandos SQL da tabela ALUNO."""

from db import consultar, transacao


def listar_alunos():
    """Devolve os alunos; cada um com sua lista de projetos e se é bolsista."""
    alunos = consultar("SELECT rga, nome, sexo, cpf FROM ALUNO ORDER BY nome")
    participacoes = consultar(
        """
        SELECT ap.ALUNO_rga, ap.bolsa, p.numero_processo, p.titulo
        FROM ALUNO_has_PROJETO ap
        JOIN PROJETO p ON p.numero_processo = ap.PROJETO_numero_processo
        ORDER BY p.titulo
        """
    )
    for aluno in alunos:
        aluno["projetos"] = [p for p in participacoes if p["ALUNO_rga"] == aluno["rga"]]
        aluno["bolsista"] = any(p["bolsa"] for p in aluno["projetos"])
    return alunos


def inserir_aluno(aluno):
    with transacao() as cursor:
        cursor.execute(
            """
            INSERT INTO ALUNO (rga, nome, sexo, cpf)
            VALUES (%(rga)s, %(nome)s, %(sexo)s, %(cpf)s)
            """,
            aluno,
        )
