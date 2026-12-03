"""Tratamento de erros: troca os erros técnicos por páginas amigáveis."""

import mysql.connector
from flask import current_app, render_template
from mysql.connector import errorcode

# Código de erro do MySQL -> explicação simples mostrada na tela.
MENSAGENS_BANCO = {
    errorcode.ER_ACCESS_DENIED_ERROR: "Usuário ou senha do MySQL incorretos. Confira o arquivo .env.",
    errorcode.ER_DBACCESS_DENIED_ERROR: "O usuário do MySQL não tem permissão para acessar este banco.",
    errorcode.ER_BAD_DB_ERROR: "O banco de dados informado no arquivo .env não existe.",
    errorcode.ER_NO_SUCH_TABLE: "Uma tabela do banco não foi encontrada. Os scripts da pasta Banco foram executados?",
    errorcode.CR_CONNECTION_ERROR: "O servidor MySQL não respondeu. Verifique se ele está ligado.",
    errorcode.CR_CONN_HOST_ERROR: "O servidor MySQL não respondeu. Verifique se ele está ligado.",
    errorcode.CR_UNKNOWN_HOST: "O endereço do servidor MySQL não foi encontrado. Confira o arquivo .env.",
}
MENSAGEM_PADRAO = "Ocorreu um problema ao acessar o banco de dados."


class RegraVioladaError(Exception):
    """Uma regra do sistema impediu a operação. A mensagem é mostrada na tela."""


def contagem(quantidade, singular, plural):
    """contagem(1, "projeto", "projetos") -> "1 projeto"."""
    return f"{quantidade} {singular if quantidade == 1 else plural}"


def explicar_integridade(erro, mensagem_duplicado=""):
    """Explica por que o banco recusou a operação (chave repetida, inexistente ou em uso)."""
    if erro.errno == errorcode.ER_DUP_ENTRY:
        return mensagem_duplicado
    if erro.errno == errorcode.ER_NO_REFERENCED_ROW_2:
        return "Um dos itens escolhidos não existe mais. Confira as listas."
    if erro.errno == errorcode.ER_ROW_IS_REFERENCED_2:
        return "Não é possível excluir: este registro ainda está em uso."
    return "O banco recusou os dados. Confira o formulário."


def registrar_erros(app):
    """Diz ao Flask qual função chamar para cada tipo de erro."""

    @app.errorhandler(mysql.connector.Error)
    def erro_banco(erro):
        # O detalhe técnico vai para o terminal; o visitante vê a mensagem simples.
        current_app.logger.error("Erro no banco de dados: %s", erro)
        mensagem = MENSAGENS_BANCO.get(erro.errno, MENSAGEM_PADRAO)
        return render_template("erros/banco.html", mensagem=mensagem), 503

    # 405: alguém abriu pelo endereço uma ação que só aceita POST (ex.: excluir).
    @app.errorhandler(405)
    @app.errorhandler(404)
    def pagina_nao_encontrada(erro):
        return render_template("erros/404.html"), erro.code
