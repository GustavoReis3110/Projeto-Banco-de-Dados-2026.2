"""Rotas do módulo de alunos."""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import IntegrityError

from autenticacao import login_obrigatorio
from consultas.alunos import inserir_aluno, listar_alunos
from erros import explicar_integridade
from opcoes import SEXOS
from validacoes import Validador

alunos_bp = Blueprint("alunos", __name__)


@alunos_bp.route("/")
@login_obrigatorio
def listar():
    return render_template("alunos/lista.html", alunos=listar_alunos())


@alunos_bp.route("/novo", methods=["GET", "POST"])
@login_obrigatorio
def cadastrar():
    if request.method == "POST":
        v = Validador(request.form)
        aluno = {
            "nome": v.texto("nome", "Nome", 150),
            "rga": v.digitos("rga", "RGA", 14),
            "cpf": v.digitos("cpf", "CPF", 11),
            "sexo": v.escolha("sexo", "Sexo", SEXOS),
        }
        if not v.erros:
            try:
                inserir_aluno(aluno)
                flash("Aluno cadastrado.", "success")
                return redirect(url_for("alunos.listar"))
            except IntegrityError as erro:
                campo = "CPF" if "cpf_UNIQUE" in erro.msg else "RGA"
                v.erros.append(
                    explicar_integridade(erro, f"Já existe um aluno com esse {campo}.")
                )
        for mensagem in v.erros:
            flash(mensagem, "danger")
    return render_template("alunos/formulario.html", sexos=SEXOS)
