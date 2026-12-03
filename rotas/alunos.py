"""Rotas do módulo de alunos."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from mysql.connector import IntegrityError

from autenticacao import login_obrigatorio
from consultas.alunos import (
    atualizar_aluno,
    buscar_aluno,
    excluir_aluno,
    inserir_aluno,
    listar_alunos,
    texto_opcao,
)
from erros import RegraVioladaError, explicar_integridade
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
        if _tentar_inserir(v):
            flash("Aluno cadastrado.", "success")
            return redirect(url_for("alunos.listar"))
        v.mostrar_erros()
    return render_template("alunos/formulario.html", valores=request.form, sexos=SEXOS)


@alunos_bp.route("/novo-rapido", methods=["POST"])
@login_obrigatorio
def cadastrar_rapido():
    """Cadastro pelo modal: responde em JSON, que o JavaScript da página lê."""
    v = Validador(request.form)
    aluno = _tentar_inserir(v)
    if aluno is None:
        return {"erros": v.erros}, 400
    return {"valor": aluno["rga"], "texto": texto_opcao(aluno)}, 201


@alunos_bp.route("/editar/<rga>", methods=["GET", "POST"])
@login_obrigatorio
def editar(rga):
    valores = buscar_aluno(rga) or abort(404)
    chave, cpf = valores["rga"], valores["cpf"]  # só para mostrar: não são editáveis
    if request.method == "POST":
        v = Validador(request.form)
        aluno = _ler_aluno(v)
        aluno["rga"] = chave  # vem do banco, nunca do formulário
        if not v.erros:
            atualizar_aluno(aluno)
            flash("Aluno alterado.", "success")
            return redirect(url_for("alunos.listar"))
        v.mostrar_erros()
        valores = request.form
    return render_template(
        "alunos/formulario.html", valores=valores, chave=chave, cpf=cpf, sexos=SEXOS
    )


@alunos_bp.route("/excluir/<rga>", methods=["POST"])
@login_obrigatorio
def excluir(rga):
    buscar_aluno(rga) or abort(404)
    try:
        excluir_aluno(rga)
        flash("Aluno excluído.", "success")
    except RegraVioladaError as erro:
        flash(str(erro), "danger")
    except IntegrityError as erro:
        flash(explicar_integridade(erro), "danger")
    return redirect(url_for("alunos.listar"))


def _tentar_inserir(v):
    """Valida e grava um aluno novo. Devolve o aluno, ou None se houve erro."""
    aluno = _ler_aluno(v)
    aluno["rga"] = v.digitos("rga", "RGA", 14)
    aluno["cpf"] = v.digitos("cpf", "CPF", 11)
    if not v.erros:
        try:
            inserir_aluno(aluno)
            return aluno
        except IntegrityError as erro:
            campo = "CPF" if "cpf_UNIQUE" in erro.msg else "RGA"
            v.erros.append(
                explicar_integridade(erro, f"Já existe um aluno com esse {campo}.")
            )
    return None


def _ler_aluno(v):
    """Campos comuns ao cadastro e à edição (todos menos RGA e CPF)."""
    return {
        "nome": v.texto("nome", "Nome", 150),
        "sexo": v.escolha("sexo", "Sexo", SEXOS),
    }
