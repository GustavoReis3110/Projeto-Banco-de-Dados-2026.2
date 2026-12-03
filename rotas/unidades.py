"""Rotas do módulo de unidades acadêmicas."""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import IntegrityError

from autenticacao import login_obrigatorio
from consultas.unidades import inserir_unidade, listar_unidades
from erros import explicar_integridade
from validacoes import Validador

unidades_bp = Blueprint("unidades", __name__)


@unidades_bp.route("/")
@login_obrigatorio
def listar():
    return render_template("unidades/lista.html", unidades=listar_unidades())


@unidades_bp.route("/nova", methods=["GET", "POST"])
@login_obrigatorio
def cadastrar():
    if request.method == "POST":
        v = Validador(request.form)
        sigla = v.texto("sigla", "Sigla", 45).upper()
        nome = v.texto("nome", "Nome", 150)
        if not v.erros:
            try:
                inserir_unidade(sigla, nome)
                flash("Unidade acadêmica cadastrada.", "success")
                return redirect(url_for("unidades.listar"))
            except IntegrityError as erro:
                v.erros.append(
                    explicar_integridade(erro, "Já existe uma unidade com essa sigla.")
                )
        for mensagem in v.erros:
            flash(mensagem, "danger")
    return render_template("unidades/formulario.html")
