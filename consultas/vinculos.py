"""Comandos SQL dos vínculos: ALUNO_has_PROJETO e SERVIDOR_has_PROJETO.

Estas consultas trazem RGA e SIAPE, por isso só são usadas na área restrita.
"""

from db import consultar, transacao
from erros import RegraVioladaError

SEM_VINCULO = "Esta pessoa não está mais vinculada ao projeto."


# ---------- Alunos do projeto ----------

def listar_alunos_vinculados(numero):
    return consultar(
        """
        SELECT a.rga, a.nome, ap.bolsa
        FROM ALUNO_has_PROJETO ap
        JOIN ALUNO a ON a.rga = ap.ALUNO_rga
        WHERE ap.PROJETO_numero_processo = %s
        ORDER BY a.nome
        """,
        (numero,),
    )


def vincular_aluno(numero, rga, bolsa):
    # A chave primária (aluno + projeto) impede vincular duas vezes.
    with transacao() as cursor:
        cursor.execute(
            """
            INSERT INTO ALUNO_has_PROJETO (ALUNO_rga, PROJETO_numero_processo, bolsa)
            VALUES (%s, %s, %s)
            """,
            (rga, numero, bolsa),
        )


def alterar_bolsa_aluno(numero, rga, bolsa):
    with transacao() as cursor:
        cursor.execute(
            "SELECT 1 FROM ALUNO_has_PROJETO WHERE ALUNO_rga = %s AND PROJETO_numero_processo = %s",
            (rga, numero),
        )
        if cursor.fetchone() is None:
            raise RegraVioladaError(SEM_VINCULO)
        cursor.execute(
            """
            UPDATE ALUNO_has_PROJETO SET bolsa = %s
            WHERE ALUNO_rga = %s AND PROJETO_numero_processo = %s
            """,
            (bolsa, rga, numero),
        )


def desvincular_aluno(numero, rga):
    with transacao() as cursor:
        cursor.execute(
            "DELETE FROM ALUNO_has_PROJETO WHERE ALUNO_rga = %s AND PROJETO_numero_processo = %s",
            (rga, numero),
        )
        if cursor.rowcount == 0:
            raise RegraVioladaError(SEM_VINCULO)


# ---------- Colaboradores do projeto ----------

def listar_colaboradores_vinculados(numero):
    return consultar(
        """
        SELECT s.siape, s.nome, s.categoria, sp.bolsa
        FROM SERVIDOR_has_PROJETO sp
        JOIN SERVIDOR s ON s.siape = sp.SERVIDOR_siape
        WHERE sp.PROJETO_numero_processo = %s
        ORDER BY s.nome
        """,
        (numero,),
    )


def vincular_colaborador(numero, siape, bolsa):
    with transacao() as cursor:
        # FOR UPDATE "segura" o projeto até o commit: ninguém troca o
        # coordenador entre esta conferência e o INSERT.
        cursor.execute(
            "SELECT SERVIDOR_siape FROM PROJETO WHERE numero_processo = %s FOR UPDATE",
            (numero,),
        )
        projeto = cursor.fetchone()
        if projeto is not None and projeto[0] == siape:
            raise RegraVioladaError(
                "Este servidor é o coordenador do projeto e não pode ser colaborador."
            )
        cursor.execute(
            """
            INSERT INTO SERVIDOR_has_PROJETO (SERVIDOR_siape, PROJETO_numero_processo, bolsa)
            VALUES (%s, %s, %s)
            """,
            (siape, numero, bolsa),
        )


def alterar_bolsa_colaborador(numero, siape, bolsa):
    with transacao() as cursor:
        cursor.execute(
            "SELECT 1 FROM SERVIDOR_has_PROJETO WHERE SERVIDOR_siape = %s AND PROJETO_numero_processo = %s",
            (siape, numero),
        )
        if cursor.fetchone() is None:
            raise RegraVioladaError(SEM_VINCULO)
        cursor.execute(
            """
            UPDATE SERVIDOR_has_PROJETO SET bolsa = %s
            WHERE SERVIDOR_siape = %s AND PROJETO_numero_processo = %s
            """,
            (bolsa, siape, numero),
        )


def desvincular_colaborador(numero, siape):
    with transacao() as cursor:
        cursor.execute(
            "DELETE FROM SERVIDOR_has_PROJETO WHERE SERVIDOR_siape = %s AND PROJETO_numero_processo = %s",
            (siape, numero),
        )
        if cursor.rowcount == 0:
            raise RegraVioladaError(SEM_VINCULO)
