"""Rotas do módulo de projetos."""

from itertools import zip_longest

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from mysql.connector import IntegrityError

from autenticacao import login_obrigatorio, usuario_logado
from consultas.alunos import opcoes_alunos
from consultas.ods import listar_ods
from consultas.projetos import (
    atualizar_projeto,
    buscar_para_edicao,
    buscar_projeto,
    buscar_projetos,
    excluir_projeto,
    inserir_projeto,
)
from consultas.servidores import opcoes_servidores
from consultas.unidades import opcoes_unidades
from consultas.vinculos import listar_alunos_vinculados, listar_colaboradores_vinculados
from erros import RegraVioladaError, explicar_integridade
from opcoes import CATEGORIAS, SEXOS, SIM_NAO, SITUACOES, TIPOS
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
    # RGA e SIAPE só são consultados quando há alguém logado.
    vinculos = _dados_dos_vinculos(projeto["numero_processo"]) if usuario_logado() else None
    return render_template(
        "projetos/detalhe.html",
        projeto=projeto,
        busca=busca,
        vinculos=vinculos,
        sim_nao_opcoes=SIM_NAO,
    )


@projetos_bp.route("/novo", methods=["GET", "POST"])
@login_obrigatorio
def cadastrar():
    opcoes = _opcoes_do_formulario()
    alunos = opcoes_alunos()
    colaboradores = _participantes_enviados("colaborador", opcoes["servidores"])
    participantes_alunos = _participantes_enviados("aluno", alunos)

    if request.method == "POST":
        v = Validador(request.form)
        projeto = _ler_projeto(v, opcoes)
        projeto["numero_processo"] = v.codigo("numero_processo", "Número do processo", 100)
        listas = _ler_listas(v, opcoes)
        listas["colaboradores"] = _ler_participantes(v, "Colaboradores", colaboradores)
        listas["alunos"] = _ler_participantes(v, "Alunos participantes", participantes_alunos)
        if not v.erros:
            try:
                inserir_projeto(projeto, **listas)
                flash("Projeto cadastrado.", "success")
                return redirect(
                    url_for("projetos.detalhar", numero=projeto["numero_processo"])
                )
            except RegraVioladaError as erro:
                v.erros.append(str(erro))
            except IntegrityError as erro:
                v.erros.append(_explicar(erro))
        v.mostrar_erros()
    return render_template(
        "projetos/formulario.html",
        valores=request.form,
        ods_marcados=request.form.getlist("ods"),
        alunos=alunos,
        colaboradores=colaboradores,
        participantes_alunos=participantes_alunos,
        # Usados pelos modais "+ Novo servidor" e "+ Novo aluno".
        sexos=SEXOS,
        categorias=CATEGORIAS,
        **opcoes,
    )


@projetos_bp.route("/editar/<path:numero>", methods=["GET", "POST"])
@login_obrigatorio
def editar(numero):
    valores = buscar_para_edicao(trocar_emojis(numero)) or abort(404)
    chave = valores["numero_processo"]
    opcoes = _opcoes_do_formulario()

    if request.method == "POST":
        v = Validador(request.form)
        projeto = _ler_projeto(v, opcoes)
        projeto["numero_processo"] = chave  # vem do banco, nunca do formulário
        listas = _ler_listas(v, opcoes)
        if not v.erros:
            try:
                atualizar_projeto(projeto, **listas)
                flash("Projeto alterado.", "success")
                return redirect(url_for("projetos.detalhar", numero=chave))
            except RegraVioladaError as erro:
                v.erros.append(str(erro))
            except IntegrityError as erro:
                v.erros.append(_explicar(erro))
        v.mostrar_erros()
        valores = request.form
        ods_marcados = request.form.getlist("ods")
    else:
        # Transforma as listas do banco no texto separado por vírgulas.
        completo = buscar_projeto(chave) or abort(404)
        for nome in ("sub_areas", "palavras_chave", "financiadores"):
            valores[nome] = ", ".join(item["valor"] for item in completo[nome])
        ods_marcados = [str(o["id"]) for o in completo["ods"]]

    return render_template(
        "projetos/formulario.html",
        valores=valores,
        chave=chave,
        ods_marcados=ods_marcados,
        **opcoes,
    )


@projetos_bp.route("/excluir/<path:numero>", methods=["POST"])
@login_obrigatorio
def excluir(numero):
    buscar_para_edicao(trocar_emojis(numero)) or abort(404)
    try:
        excluir_projeto(numero)
        flash("Projeto excluído.", "success")
    except IntegrityError as erro:
        flash(explicar_integridade(erro), "danger")
    return redirect(url_for("projetos.listar"))


def _opcoes_do_formulario():
    """Listas usadas para montar e para validar o formulário."""
    return {
        "servidores": opcoes_servidores(),
        "unidades": opcoes_unidades(),
        "lista_ods": listar_ods(),
        "situacoes": SITUACOES,
        "tipos": TIPOS,
    }


def _ler_projeto(v, opcoes):
    """Lê e valida os campos da tabela PROJETO (todos menos a chave)."""
    projeto = {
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
        "coordenador": v.escolha("coordenador", "Coordenador", opcoes["servidores"]),
        "bolsa_coordena": v.marcado("bolsa_coordena"),
        "unidade": v.escolha("unidade", "Unidade acadêmica", opcoes["unidades"]),
        "relevancia_regional": v.marcado("relevancia_regional"),
        "it": v.marcado("it"),
        "mpf": v.marcado("mpf"),
    }
    inicio, termino = projeto["data_inicio"], projeto["data_termino"]
    if inicio and termino and termino <= inicio:
        v.erros.append("A data de término deve ser posterior à data de início.")
    return projeto


def _ler_listas(v, opcoes):
    """Lê os campos que vão para as tabelas multivaloradas."""
    marcados = set(request.form.getlist("ods"))
    if not marcados <= {str(o["id"]) for o in opcoes["lista_ods"]}:
        v.erros.append("Escolha opções válidas em ODS.")
        marcados = set()
    return {
        "sub_areas": v.lista("sub_areas", "Subáreas", 100),
        "palavras_chave": v.lista("palavras_chave", "Palavras-chave", 45),
        "financiadores": v.lista("financiadores", "Financiadores", 100),
        "ods": sorted(int(id_ods) for id_ods in marcados),
    }


def _participantes_enviados(campo, opcoes):
    """Junta as linhas da tabela de participantes: pessoa e bolsa de cada uma.

    O formulário repete os campos, um par por linha:
    colaborador=0000001, colaborador_bolsa=1, colaborador=0000002, ...
    """
    textos = dict(opcoes)
    pessoas = request.form.getlist(campo)
    bolsas = request.form.getlist(f"{campo}_bolsa")
    return [
        # texto None = pessoa que não existe; bolsa "" = bolsa que não veio.
        {"valor": pessoa, "texto": textos.get(pessoa), "bolsa": bolsa}
        for pessoa, bolsa in zip_longest(pessoas, bolsas, fillvalue="")
    ]


def _ler_participantes(v, rotulo, participantes):
    """Valida os participantes e devolve os pares (pessoa, bolsa) para o banco."""
    codigos = [p["valor"] for p in participantes]
    if any(p["texto"] is None or p["bolsa"] not in ("0", "1") for p in participantes):
        v.erros.append(f"{rotulo}: há uma opção inválida.")
    if len(codigos) != len(set(codigos)):
        v.erros.append(f"{rotulo}: há pessoas repetidas.")
    return [(p["valor"], 1 if p["bolsa"] == "1" else 0) for p in participantes]


def _dados_dos_vinculos(numero):
    """Participantes já vinculados e quem ainda pode ser vinculado."""
    alunos = listar_alunos_vinculados(numero)
    colaboradores = listar_colaboradores_vinculados(numero)
    coordenador = buscar_para_edicao(numero)["coordenador"]
    rgas = {a["rga"] for a in alunos}
    siapes = {c["siape"] for c in colaboradores} | {coordenador}
    return {
        "alunos": alunos,
        "colaboradores": colaboradores,
        "alunos_livres": [o for o in opcoes_alunos() if o[0] not in rgas],
        "servidores_livres": [o for o in opcoes_servidores() if o[0] not in siapes],
    }


def _explicar(erro):
    # O nome da chave no erro diz em qual tabela houve repetição.
    if "projeto.primary" in erro.msg.lower():
        duplicado = "Já existe um projeto com esse número de processo."
    else:
        duplicado = "Há um item repetido nas subáreas, palavras-chave ou financiadores."
    return explicar_integridade(erro, duplicado)
