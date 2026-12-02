"""Ponto de entrada do site: cria o Flask, junta as partes e liga o servidor."""

from flask import Flask

import db
from autenticacao import registrar_autenticacao
from comandos import registrar_comandos
from config import Config
from erros import registrar_erros
from filtros import registrar_filtros
from rotas import registrar_rotas


def criar_app():
    """Monta e devolve a aplicação Flask."""
    app = Flask(__name__)
    app.config.from_object(Config)

    if not app.config["SECRET_KEY"]:
        raise SystemExit(
            "SECRET_KEY não definida. Copie o .env.example para .env e preencha."
        )

    # Fecha a conexão com o banco ao fim de cada requisição.
    app.teardown_appcontext(db.fechar_conexao)

    registrar_rotas(app)
    registrar_erros(app)
    registrar_autenticacao(app)
    registrar_filtros(app)
    registrar_comandos(app)
    return app


# Fica fora do "if" para o comando "flask" também encontrar a aplicação.
app = criar_app()

# Só liga o servidor quando o arquivo é executado direto: python app.py
if __name__ == "__main__":
    app.run(
        host=app.config["HOST"],
        port=app.config["PORTA"],
        debug=app.config["DEBUG"],
    )
