"""Comandos SQL usados na página inicial."""

from db import consultar, consultar_um


def buscar_totais():
    """Faz todas as contagens com uma única consulta.

    DISTINCT e UNION evitam contar duas vezes quem tem mais de uma bolsa.
    """
    return consultar_um(
        """
        SELECT
            (SELECT COUNT(*) FROM PROJETO)  AS projetos,
            (SELECT COUNT(*) FROM ALUNO)    AS alunos,
            (SELECT COUNT(*) FROM SERVIDOR) AS servidores,
            (SELECT COUNT(DISTINCT ALUNO_rga)
               FROM ALUNO_has_PROJETO WHERE bolsa = 1) AS alunos_bolsistas,
            (SELECT COUNT(*) FROM (
                SELECT SERVIDOR_siape FROM PROJETO WHERE bolsa_coordena = 1
                UNION
                SELECT SERVIDOR_siape FROM SERVIDOR_has_PROJETO WHERE bolsa = 1
            ) AS bolsistas) AS servidores_bolsistas
        """
    )


def contar_por_situacao():
    return consultar(
        """
        SELECT situacao, COUNT(*) AS quantidade
        FROM PROJETO
        GROUP BY situacao
        ORDER BY situacao
        """
    )
