"""Conexão com o MySQL. Só este arquivo sabe como abrir e fechar a conexão."""

from contextlib import contextmanager

import mysql.connector
from flask import current_app, g


def obter_conexao():
    """Devolve a conexão da requisição atual, abrindo-a na primeira vez.

    O "g" é um espaço do Flask que existe só durante uma requisição. Assim,
    várias consultas da mesma página reaproveitam uma única conexão.
    """
    if "conexao" not in g:
        g.conexao = mysql.connector.connect(
            host=current_app.config["DB_HOST"],
            port=current_app.config["DB_PORT"],
            user=current_app.config["DB_USER"],
            password=current_app.config["DB_PASSWORD"],
            database=current_app.config["DB_NAME"],
            charset="utf8mb4",
            connection_timeout=5,
        )
    return g.conexao


def fechar_conexao(erro=None):
    """Fecha a conexão. O Flask chama esta função ao fim de cada requisição."""
    conexao = g.pop("conexao", None)
    if conexao is not None:
        conexao.close()


def consultar(sql, parametros=()):
    """Executa um SELECT e devolve uma lista de dicionários (um por linha).

    Os valores entram no lugar dos %s do SQL por meio de "parametros".
    Nunca juntamos texto do usuário no SQL: isso evita SQL Injection.
    """
    cursor = obter_conexao().cursor(dictionary=True)
    try:
        cursor.execute(sql, parametros)
        return cursor.fetchall()
    finally:
        cursor.close()


def consultar_um(sql, parametros=()):
    """Executa um SELECT e devolve só a primeira linha (ou None se não houver)."""
    linhas = consultar(sql, parametros)
    return linhas[0] if linhas else None


@contextmanager
def transacao():
    """Agrupa vários comandos: ou TODOS são gravados, ou NENHUM é.

    Uso:
        with transacao() as cursor:
            cursor.execute("INSERT ...", valores)
            cursor.execute("INSERT ...", valores)
    """
    conexao = obter_conexao()
    cursor = conexao.cursor()
    try:
        yield cursor          # aqui rodam os comandos de dentro do "with"
        conexao.commit()      # deu tudo certo: grava de vez
    except BaseException:
        conexao.rollback()    # algo falhou: desfaz tudo
        raise
    finally:
        cursor.close()
