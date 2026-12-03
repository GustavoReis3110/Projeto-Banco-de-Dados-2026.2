"""Rotas do módulo de ODS (Objetivos de Desenvolvimento Sustentável)."""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import IntegrityError

from autenticacao import login_obrigatorio
from consultas.ods import inserir_ods, listar_ods
from erros import explicar_integridade
from validacoes import Validador

ods_bp = Blueprint("ods", __name__)


@ods_bp.route("/")
@login_obrigatorio
def listar():
    return render_template("ods/lista.html", lista_ods=listar_ods())


@ods_bp.route("/novo", methods=["GET", "POST"])
@login_obrigatorio
def cadastrar():
    if request.method == "POST":
        v = Validador(request.form)
        id_ods = v.inteiro("id", "Número", 1, 17)  # a Agenda 2030 tem 17 ODS
        descricao = v.texto("descricao", "Descrição", 200)
        if not v.erros:
            try:
                inserir_ods(id_ods, descricao)
                flash("ODS cadastrado.", "success")
                return redirect(url_for("ods.listar"))
            except IntegrityError as erro:
                v.erros.append(
                    explicar_integridade(erro, "Já existe um ODS com esse número.")
                )
        for mensagem in v.erros:
            flash(mensagem, "danger")
    return render_template("ods/formulario.html")
