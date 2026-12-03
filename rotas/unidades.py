"""Rotas do módulo de unidades acadêmicas."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from mysql.connector import IntegrityError

from autenticacao import login_obrigatorio
from consultas.unidades import (
    atualizar_unidade,
    buscar_unidade,
    excluir_unidade,
    inserir_unidade,
    listar_unidades,
)
from erros import RegraVioladaError, explicar_integridade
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
        sigla = v.codigo("sigla", "Sigla", 45).upper()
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
        v.mostrar_erros()
    return render_template("unidades/formulario.html", valores=request.form)


@unidades_bp.route("/editar/<path:sigla>", methods=["GET", "POST"])
@login_obrigatorio
def editar(sigla):
    unidade = buscar_unidade(sigla) or abort(404)
    valores = unidade
    if request.method == "POST":
        v = Validador(request.form)
        nome = v.texto("nome", "Nome", 150)
        if not v.erros:
            atualizar_unidade(unidade["sigla"], nome)
            flash("Unidade acadêmica alterada.", "success")
            return redirect(url_for("unidades.listar"))
        v.mostrar_erros()
        valores = request.form
    return render_template("unidades/formulario.html", valores=valores, chave=unidade["sigla"])


@unidades_bp.route("/excluir/<path:sigla>", methods=["POST"])
@login_obrigatorio
def excluir(sigla):
    buscar_unidade(sigla) or abort(404)
    try:
        excluir_unidade(sigla)
        flash("Unidade acadêmica excluída.", "success")
    except RegraVioladaError as erro:
        flash(str(erro), "danger")
    except IntegrityError as erro:
        flash(explicar_integridade(erro), "danger")
    return redirect(url_for("unidades.listar"))
