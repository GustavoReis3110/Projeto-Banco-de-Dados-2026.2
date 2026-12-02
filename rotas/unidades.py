"""Rotas do módulo de unidades acadêmicas."""

from flask import Blueprint, render_template

unidades_bp = Blueprint("unidades", __name__)


@unidades_bp.route("/")
def listar():
    return render_template("em_construcao.html", titulo="Unidades Acadêmicas")
