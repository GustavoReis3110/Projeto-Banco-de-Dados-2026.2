"""Rotas do módulo de alunos."""

from flask import Blueprint, render_template

alunos_bp = Blueprint("alunos", __name__)


@alunos_bp.route("/")
def listar():
    return render_template("em_construcao.html", titulo="Alunos")
