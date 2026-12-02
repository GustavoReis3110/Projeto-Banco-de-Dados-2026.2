"""Rotas do módulo de ODS (Objetivos de Desenvolvimento Sustentável)."""

from flask import Blueprint, render_template

ods_bp = Blueprint("ods", __name__)


@ods_bp.route("/")
def listar():
    return render_template("em_construcao.html", titulo="ODS")
