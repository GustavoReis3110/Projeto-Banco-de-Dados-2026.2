"""Rotas do módulo de ODS (só consulta: a lista da ONU é fixa)."""

from flask import Blueprint, render_template

from autenticacao import login_obrigatorio
from consultas.ods import listar_ods

ods_bp = Blueprint("ods", __name__)


@ods_bp.route("/")
@login_obrigatorio
def listar():
    return render_template("ods/lista.html", lista_ods=listar_ods())
