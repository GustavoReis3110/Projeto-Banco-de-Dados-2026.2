"""Comandos SQL da tabela USUARIO."""

from db import consultar_um, transacao


def buscar_por_login(login):
    return consultar_um(
        "SELECT id, nome, senha_hash FROM USUARIO WHERE login = %s", (login,)
    )


def inserir_usuario(nome, login, senha_hash):
    with transacao() as cursor:
        cursor.execute(
            "INSERT INTO USUARIO (nome, login, senha_hash) VALUES (%s, %s, %s)",
            (nome, login, senha_hash),
        )
