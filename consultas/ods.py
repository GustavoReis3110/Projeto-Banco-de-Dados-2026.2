"""Comandos SQL da tabela ODS."""

from db import consultar, transacao


def listar_ods():
    return consultar(
        """
        SELECT o.id, o.descricao,
               COUNT(op.PROJETO_numero_processo) AS quantidade_projetos
        FROM ODS o
        LEFT JOIN ODS_has_PROJETO op ON op.ODS_id = o.id
        GROUP BY o.id, o.descricao
        ORDER BY o.id
        """
    )


def inserir_ods(id_ods, descricao):
    with transacao() as cursor:
        cursor.execute(
            "INSERT INTO ODS (id, descricao) VALUES (%s, %s)", (id_ods, descricao)
        )
