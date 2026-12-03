"""Rotas dos participantes de um projeto (alunos e colaboradores).

Todas são ações por POST e voltam para o detalhe do projeto.
"""

from flask import Blueprint, flash, redirect, request, url_for
from mysql.connector import IntegrityError

from autenticacao import login_obrigatorio
from consultas import vinculos
from consultas.alunos import opcoes_alunos
from consultas.servidores import opcoes_servidores
from erros import RegraVioladaError, explicar_integridade
from opcoes import SIM_NAO
from validacoes import Validador, trocar_emojis

vinculos_bp = Blueprint("vinculos", __name__)


# ---------- Alunos ----------

@vinculos_bp.route("/alunos/vincular/<path:numero>", methods=["POST"])
@login_obrigatorio
def vincular_aluno(numero):
    return _executar(
        numero, _ler_aluno, vinculos.vincular_aluno,
        "Aluno vinculado.", "Este aluno já está vinculado ao projeto.",
    )


@vinculos_bp.route("/alunos/bolsa/<path:numero>", methods=["POST"])
@login_obrigatorio
def alterar_bolsa_aluno(numero):
    return _executar(numero, _ler_aluno, vinculos.alterar_bolsa_aluno, "Bolsa alterada.")


@vinculos_bp.route("/alunos/desvincular/<path:numero>", methods=["POST"])
@login_obrigatorio
def desvincular_aluno(numero):
    return _executar(
        numero, _ler_aluno, vinculos.desvincular_aluno, "Aluno desvinculado.", com_bolsa=False
    )


# ---------- Colaboradores ----------

@vinculos_bp.route("/colaboradores/vincular/<path:numero>", methods=["POST"])
@login_obrigatorio
def vincular_colaborador(numero):
    return _executar(
        numero, _ler_servidor, vinculos.vincular_colaborador,
        "Colaborador vinculado.", "Este servidor já é colaborador do projeto.",
    )


@vinculos_bp.route("/colaboradores/bolsa/<path:numero>", methods=["POST"])
@login_obrigatorio
def alterar_bolsa_colaborador(numero):
    return _executar(
        numero, _ler_servidor, vinculos.alterar_bolsa_colaborador, "Bolsa alterada."
    )


@vinculos_bp.route("/colaboradores/desvincular/<path:numero>", methods=["POST"])
@login_obrigatorio
def desvincular_colaborador(numero):
    return _executar(
        numero, _ler_servidor, vinculos.desvincular_colaborador,
        "Colaborador desvinculado.", com_bolsa=False,
    )


# ---------- Partes comuns ----------

def _ler_aluno(v):
    return v.escolha("aluno", "Aluno", opcoes_alunos())


def _ler_servidor(v):
    return v.escolha("servidor", "Servidor", opcoes_servidores())


def _executar(numero, ler_pessoa, operacao, sucesso, duplicado="", com_bolsa=True):
    """Valida o formulário, executa a operação no banco e volta ao detalhe."""
    numero = trocar_emojis(numero)
    v = Validador(request.form)
    valores = [ler_pessoa(v)]
    if com_bolsa:
        valores.append(v.escolha("bolsa", "Bolsa", SIM_NAO))
    if v.erros:
        v.mostrar_erros()
    else:
        try:
            operacao(numero, *valores)
            flash(sucesso, "success")
        except RegraVioladaError as erro:
            flash(str(erro), "danger")
        except IntegrityError as erro:
            flash(explicar_integridade(erro, duplicado), "danger")
    return redirect(url_for("projetos.detalhar", numero=numero, _anchor="participantes"))
