"""Rotas do módulo de servidores."""

from flask import Blueprint, render_template

servidores_bp = Blueprint("servidores", __name__)


@servidores_bp.route("/")
def listar():
    return render_template("em_construcao.html", titulo="Servidores")
