"""Rotas de login e logout."""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from werkzeug.security import check_password_hash

import autenticacao
from consultas.usuarios import buscar_por_login

login_bp = Blueprint("login", __name__)


@login_bp.route("/login", methods=["GET", "POST"])
def entrar():
    destino = _destino_seguro(request.args.get("proximo", ""))
    if request.method == "POST":
        usuario = buscar_por_login(request.form.get("login", "").strip())
        senha = request.form.get("senha", "")
        if usuario and check_password_hash(usuario["senha_hash"], senha):
            autenticacao.entrar(usuario)
            flash(f"Bem-vindo(a), {usuario['nome']}!", "success")
            return redirect(destino)
        # A mesma mensagem nos dois casos, para não revelar quais logins existem.
        flash("Login ou senha incorretos.", "danger")
        return render_template("login.html"), 401
    if autenticacao.usuario_logado():
        return redirect(destino)
    return render_template("login.html")


@login_bp.route("/logout", methods=["POST"])
def sair():
    autenticacao.sair()
    flash("Você saiu do sistema.", "info")
    return redirect(url_for("inicio.pagina_inicial"))


def _destino_seguro(proximo):
    """Só aceita voltar para páginas deste site (nunca para outro endereço)."""
    comeca_certo = proximo.startswith("/") and not proximo.startswith("//")
    if comeca_certo and "\\" not in proximo and proximo.isprintable():
        return proximo
    return url_for("inicio.pagina_inicial")
