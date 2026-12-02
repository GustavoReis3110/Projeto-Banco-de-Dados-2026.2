"""Controle de quem está logado no site.

Depois do login, o id e o nome do usuário ficam na "session" do Flask: um
cookie assinado com a SECRET_KEY, que o visitante não consegue falsificar.
"""

from functools import wraps

from flask import flash, redirect, request, session, url_for


def usuario_logado():
    """Devolve os dados de quem está logado, ou None para visitantes."""
    if "usuario_id" not in session:
        return None
    return {"id": session["usuario_id"], "nome": session["usuario_nome"]}


def entrar(usuario):
    """Guarda o usuário na sessão (faz o login)."""
    session.clear()
    session["usuario_id"] = usuario["id"]
    session["usuario_nome"] = usuario["nome"]


def sair():
    """Esvazia a sessão (faz o logout)."""
    session.clear()


def login_obrigatorio(rota):
    """Decorador que bloqueia a rota para quem não está logado."""

    @wraps(rota)
    def rota_protegida(*args, **kwargs):
        if usuario_logado() is None:
            flash("Faça login para acessar esta página.", "warning")
            return redirect(url_for("login.entrar", proximo=request.path))
        return rota(*args, **kwargs)

    return rota_protegida


def registrar_autenticacao(app):
    """Deixa a variável "usuario" disponível em todos os templates."""

    @app.context_processor
    def enviar_usuario():
        return {"usuario": usuario_logado()}
