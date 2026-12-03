"""Comandos SQL da tabela ALUNO."""

from db import consultar, consultar_um, transacao
from erros import RegraVioladaError, contagem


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


def opcoes_alunos():
    """Pares (rga, texto) para as listas de seleção (área restrita)."""
    linhas = consultar("SELECT rga, nome FROM ALUNO ORDER BY nome")
    return [(a["rga"], texto_opcao(a)) for a in linhas]


def texto_opcao(aluno):
    """Como o aluno aparece nas listas de seleção."""
    return f"{aluno['nome']} (RGA {aluno['rga']})"


def buscar_aluno(rga):
    return consultar_um("SELECT rga, nome, sexo, cpf FROM ALUNO WHERE rga = %s", (rga,))


def atualizar_aluno(aluno):
    """Altera nome e sexo. RGA e CPF identificam a pessoa e nunca mudam."""
    with transacao() as cursor:
        cursor.execute(
            """
            UPDATE ALUNO SET nome = %(nome)s, sexo = %(sexo)s
            WHERE rga = %(rga)s
            """,
            aluno,
        )


def excluir_aluno(rga):
    """Exclui o aluno, se não participar de nenhum projeto."""
    with transacao() as cursor:
        cursor.execute(
            "SELECT COUNT(*) FROM ALUNO_has_PROJETO WHERE ALUNO_rga = %s", (rga,)
        )
        projetos = cursor.fetchone()[0]
        if projetos:
            raise RegraVioladaError(
                "Não é possível excluir: este aluno participa de "
                f"{contagem(projetos, 'projeto', 'projetos')}. "
                "Desvincule-o primeiro, na página de detalhe do projeto."
            )
        cursor.execute("DELETE FROM ALUNO WHERE rga = %s", (rga,))
