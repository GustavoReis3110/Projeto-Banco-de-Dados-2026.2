"""Rotas do módulo de projetos."""

from flask import Blueprint, render_template

projetos_bp = Blueprint("projetos", __name__)


@projetos_bp.route("/")
def listar():
    return render_template("em_construcao.html", titulo="Projetos")
