"""Rota da página inicial."""

from flask import Blueprint, render_template

from consultas.inicio import buscar_totais

inicio_bp = Blueprint("inicio", __name__)


@inicio_bp.route("/")
def pagina_inicial():
    return render_template("inicio.html", totais=buscar_totais())
