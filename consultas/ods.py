"""Comandos SQL da tabela ODS (só leitura: os 17 ODS vêm do 03_ods_completo.sql)."""

from db import consultar


def listar_ods():
    """ODS para o filtro da busca e para o formulário de projeto."""
    return consultar("SELECT id, descricao FROM ODS ORDER BY id")
