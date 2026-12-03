"""Comandos SQL usados na página inicial."""

from db import consultar_um


def buscar_totais():
    """Conta os projetos, alunos e servidores com uma única consulta."""
    return consultar_um(
        """
        SELECT
            (SELECT COUNT(*) FROM PROJETO)  AS projetos,
            (SELECT COUNT(*) FROM ALUNO)    AS alunos,
            (SELECT COUNT(*) FROM SERVIDOR) AS servidores
        """
    )
