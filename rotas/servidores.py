"""Rotas do módulo de servidores."""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import IntegrityError

from autenticacao import login_obrigatorio
from consultas.servidores import inserir_servidor, listar_servidores
from consultas.unidades import opcoes_unidades
from erros import explicar_integridade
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
        servidor = {
            "nome": v.texto("nome", "Nome", 150),
            "siape": v.digitos("siape", "SIAPE", 7),
            "categoria": v.escolha("categoria", "Categoria", CATEGORIAS),
            "sexo": v.escolha("sexo", "Sexo", SEXOS),
            "unidade": v.escolha("unidade", "Unidade acadêmica", unidades),
        }
        if not v.erros:
            try:
                inserir_servidor(servidor)
                flash("Servidor cadastrado.", "success")
                return redirect(url_for("servidores.listar"))
            except IntegrityError as erro:
                v.erros.append(
                    explicar_integridade(erro, "Já existe um servidor com esse SIAPE.")
                )
        for mensagem in v.erros:
            flash(mensagem, "danger")
    return render_template(
        "servidores/formulario.html", sexos=SEXOS, categorias=CATEGORIAS, unidades=unidades
    )
