"""Ponto de entrada do site: cria o Flask, junta as partes e liga o servidor."""

from flask import Flask

import db
from config import Config
from erros import registrar_erros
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
    return app


# Só liga o servidor quando o arquivo é executado direto: python app.py
if __name__ == "__main__":
    app = criar_app()
    app.run(
        host=app.config["HOST"],
        port=app.config["PORTA"],
        debug=app.config["DEBUG"],
    )
