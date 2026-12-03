"""Comandos SQL da tabela ODS (só leitura: os 17 ODS vêm do 03_ods_completo.sql)."""

from db import consultar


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
