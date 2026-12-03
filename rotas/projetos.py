"""Rotas do módulo de projetos."""

import re

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from mysql.connector import IntegrityError

from autenticacao import login_obrigatorio
from consultas.ods import listar_ods
from consultas.projetos import buscar_projeto, buscar_projetos, inserir_projeto
from consultas.servidores import opcoes_servidores
from consultas.unidades import opcoes_unidades
from erros import explicar_integridade
from opcoes import SITUACOES, TIPOS
from rotas.inicio import PARAMETROS_BUSCA
from validacoes import Validador, trocar_emojis

projetos_bp = Blueprint("projetos", __name__)


@projetos_bp.route("/")
@login_obrigatorio
def listar():
    # Os filtros vêm no endereço: /projetos/?situacao=...&unidade=...&termo=...
    # "or None": um filtro vazio vira None, que a consulta ignora.
    filtros = {
        "situacao": trocar_emojis(request.args.get("situacao", "")) or None,
        "unidade": trocar_emojis(request.args.get("unidade", "")) or None,
        "termo": trocar_emojis(request.args.get("termo", "").strip()) or None,
    }
    return render_template(
        "projetos/lista.html",
        projetos=buscar_projetos(**filtros),
        filtros=filtros,
        situacoes=SITUACOES,
        unidades=opcoes_unidades(),
    )


# <path:...> aceita barras, comuns em número de processo (23005.001/2026-11).
@projetos_bp.route("/detalhe/<path:numero>")
def detalhar(numero):
    projeto = buscar_projeto(trocar_emojis(numero))
    if projeto is None:
        abort(404)
    # Guarda a busca de onde a pessoa veio, para o link "Voltar à busca".
    busca = {nome: request.args[nome] for nome in PARAMETROS_BUSCA if nome in request.args}
    return render_template("projetos/detalhe.html", projeto=projeto, busca=busca)


@projetos_bp.route("/novo", methods=["GET", "POST"])
@login_obrigatorio
def cadastrar():
    servidores = opcoes_servidores()
    unidades = opcoes_unidades()
    lista_ods = listar_ods()

    if request.method == "POST":
        v = Validador(request.form)
        projeto = _ler_projeto(v, servidores, unidades)
        sub_areas = v.lista("sub_areas", "Subáreas", 100)
        palavras_chave = v.lista("palavras_chave", "Palavras-chave", 45)
        financiadores = v.lista("financiadores", "Financiadores", 100)
        ods = _ler_ods(v, lista_ods)

        if not v.erros:
            try:
                inserir_projeto(projeto, sub_areas, palavras_chave, financiadores, ods)
                flash("Projeto cadastrado.", "success")
                return redirect(
                    url_for("projetos.detalhar", numero=projeto["numero_processo"])
                )
            except IntegrityError as erro:
                # O nome da chave no erro diz em qual tabela houve repetição.
                if "projeto.primary" in erro.msg.lower():
                    duplicado = "Já existe um projeto com esse número de processo."
                else:
                    duplicado = "Há um item repetido nas subáreas, palavras-chave ou financiadores."
                v.erros.append(explicar_integridade(erro, duplicado))
        for mensagem in v.erros:
            flash(mensagem, "danger")

    return render_template(
        "projetos/formulario.html",
        servidores=servidores,
        unidades=unidades,
        lista_ods=lista_ods,
        situacoes=SITUACOES,
        tipos=TIPOS,
    )


def _ler_projeto(v, servidores, unidades):
    """Lê e valida os campos que vão para a tabela PROJETO."""
    projeto = {
        "numero_processo": v.texto("numero_processo", "Número do processo", 100),
        "titulo": v.texto("titulo", "Título", 5000),
        "tipo": v.escolha("tipo", "Tipo", TIPOS),
        "situacao": v.escolha("situacao", "Situação", SITUACOES),
        "data_inicio": v.data("data_inicio", "Data de início"),
        "data_termino": v.data("data_termino", "Data de término", obrigatorio=False),
        "area": v.texto("area", "Área", 45),
        # Colunas obrigatórias no banco: vazio vira "Não informado", como na carga.
        "local": v.texto("local", "Local", 200, obrigatorio=False) or "Não informado",
        "ocorrencia": v.texto("ocorrencia", "Ocorrência", 100, obrigatorio=False)
        or "Não informado",
        "coordenador": v.escolha("coordenador", "Coordenador", servidores),
        "bolsa_coordena": v.marcado("bolsa_coordena"),
        "unidade": v.escolha("unidade", "Unidade acadêmica", unidades),
        "relevancia_regional": v.marcado("relevancia_regional"),
        "it": v.marcado("it"),
        "mpf": v.marcado("mpf"),
    }
    numero = projeto["numero_processo"]
    # O número vai no endereço da página, então só aceita caracteres simples.
    if numero and not re.fullmatch(r"[A-Za-z0-9]+([./-][A-Za-z0-9]+)*", numero):
        v.erros.append(
            "Número do processo: use letras e números, separados por ponto, hífen ou barra."
        )
    inicio, termino = projeto["data_inicio"], projeto["data_termino"]
    if inicio and termino and termino <= inicio:
        v.erros.append("A data de término deve ser posterior à data de início.")
    return projeto


def _ler_ods(v, lista_ods):
    """Lê os checkboxes de ODS, conferindo se todos existem."""
    marcados = set(request.form.getlist("ods"))
    if not marcados <= {str(o["id"]) for o in lista_ods}:
        v.erros.append("Escolha opções válidas em ODS.")
        return []
    return sorted(int(id_ods) for id_ods in marcados)
