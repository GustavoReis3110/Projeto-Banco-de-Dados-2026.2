"""Rotas do módulo de servidores."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from mysql.connector import IntegrityError

from autenticacao import login_obrigatorio
from consultas.servidores import (
    atualizar_servidor,
    buscar_servidor,
    excluir_servidor,
    inserir_servidor,
    listar_servidores,
    texto_opcao,
)
from consultas.unidades import opcoes_unidades
from erros import RegraVioladaError, explicar_integridade
from opcoes import CATEGORIAS, SEXOS
from validacoes import Validador

servidores_bp = Blueprint("servidores", __name__)


@servidores_bp.route("/")
@login_obrigatorio
def listar():
    return render_template("servidores/lista.html", servidores=listar_servidores())


@servidores_bp.route("/novo", methods=["GET", "POST"])
@login_obrigatorio
def cadastrar():
    unidades = opcoes_unidades()
    if request.method == "POST":
        v = Validador(request.form)
        if _tentar_inserir(v, unidades):
            flash("Servidor cadastrado.", "success")
            return redirect(url_for("servidores.listar"))
        v.mostrar_erros()
    return _mostrar_formulario(unidades, request.form)


@servidores_bp.route("/novo-rapido", methods=["POST"])
@login_obrigatorio
def cadastrar_rapido():
    """Cadastro pelo modal: responde em JSON, que o JavaScript da página lê."""
    v = Validador(request.form)
    servidor = _tentar_inserir(v, opcoes_unidades())
    if servidor is None:
        return {"erros": v.erros}, 400
    return {"valor": servidor["siape"], "texto": texto_opcao(servidor)}, 201


@servidores_bp.route("/editar/<siape>", methods=["GET", "POST"])
@login_obrigatorio
def editar(siape):
    valores = buscar_servidor(siape) or abort(404)
    chave = valores["siape"]
    unidades = opcoes_unidades()
    if request.method == "POST":
        v = Validador(request.form)
        servidor = _ler_servidor(v, unidades)
        servidor["siape"] = chave  # vem do banco, nunca do formulário
        if not v.erros:
            try:
                atualizar_servidor(servidor)
                flash("Servidor alterado.", "success")
                return redirect(url_for("servidores.listar"))
            except IntegrityError as erro:
                v.erros.append(explicar_integridade(erro))
        v.mostrar_erros()
        valores = request.form
    return _mostrar_formulario(unidades, valores, chave)


@servidores_bp.route("/excluir/<siape>", methods=["POST"])
@login_obrigatorio
def excluir(siape):
    buscar_servidor(siape) or abort(404)
    try:
        excluir_servidor(siape)
        flash("Servidor excluído.", "success")
    except RegraVioladaError as erro:
        flash(str(erro), "danger")
    except IntegrityError as erro:
        flash(explicar_integridade(erro), "danger")
    return redirect(url_for("servidores.listar"))


def _tentar_inserir(v, unidades):
    """Valida e grava um servidor novo. Devolve o servidor, ou None se houve erro."""
    servidor = _ler_servidor(v, unidades)
    servidor["siape"] = v.digitos("siape", "SIAPE", 7)
    if not v.erros:
        try:
            inserir_servidor(servidor)
            return servidor
        except IntegrityError as erro:
            v.erros.append(
                explicar_integridade(erro, "Já existe um servidor com esse SIAPE.")
            )
    return None


def _ler_servidor(v, unidades):
    """Campos comuns ao cadastro e à edição (todos menos a chave)."""
    return {
        "nome": v.texto("nome", "Nome", 150),
        "categoria": v.escolha("categoria", "Categoria", CATEGORIAS),
        "sexo": v.escolha("sexo", "Sexo", SEXOS),
        "unidade": v.escolha("unidade", "Unidade acadêmica", unidades),
    }


def _mostrar_formulario(unidades, valores, chave=None):
    return render_template(
        "servidores/formulario.html",
        valores=valores,
        chave=chave,
        sexos=SEXOS,
        categorias=CATEGORIAS,
        unidades=unidades,
    )
