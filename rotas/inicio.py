"""Página inicial: a busca pública de projetos."""

from flask import Blueprint, render_template, request

from consultas.inicio import buscar_totais
from consultas.ods import listar_ods
from consultas.projetos import buscar_projetos
from consultas.unidades import opcoes_unidades
from opcoes import MODOS_BUSCA, SITUACOES, TIPOS
from validacoes import trocar_emojis

# Tudo que a busca usa no endereço: /?modo=...&termo=...&unidade=...
PARAMETROS_BUSCA = ("modo", "termo", "unidade", "ods", "situacao", "tipo")

inicio_bp = Blueprint("inicio", __name__)


@inicio_bp.route("/")
def pagina_inicial():
    categorias = _categorias_de_filtro()
    modo = _escolhido("modo", MODOS_BUSCA) or "titulo"
    termo = trocar_emojis(request.args.get("termo", "").strip())
    filtros = {c["nome"]: _escolhido(c["nome"], c["opcoes"]) for c in categorias}

    # Só o que está em uso, para montar os links dos chips e dos cards.
    busca = {nome: valor for nome, valor in filtros.items() if valor}
    if termo:
        busca.update(modo=modo, termo=termo)

    return render_template(
        "inicio.html",
        totais=buscar_totais(),
        projetos=buscar_projetos(modo=modo, termo=termo, **filtros),
        modos=MODOS_BUSCA,
        modo=modo,
        termo=termo,
        categorias=categorias,
        filtros=filtros,
        chips=_montar_chips(categorias, filtros, busca),
        busca=busca,
    )


def _categorias_de_filtro():
    """Categorias do painel de filtros, cada uma com pares (valor, texto)."""
    ods = [(str(o["id"]), f"{o['id']} - {o['descricao']}") for o in listar_ods()]
    return [
        {"nome": "unidade", "titulo": "Unidade acadêmica", "opcoes": opcoes_unidades()},
        {"nome": "ods", "titulo": "ODS", "opcoes": ods},
        {"nome": "situacao", "titulo": "Situação", "opcoes": SITUACOES},
        {"nome": "tipo", "titulo": "Tipo", "opcoes": TIPOS},
    ]


def _escolhido(nome, opcoes):
    """Lê um parâmetro do endereço; valor que não está nas opções é ignorado."""
    valor = request.args.get(nome, "")
    return valor if valor in dict(opcoes) else None


def _montar_chips(categorias, filtros, busca):
    """Um chip por filtro ativo. O link do chip é a mesma busca sem aquele filtro."""
    chips = []
    for categoria in categorias:
        nome = categoria["nome"]
        valor = filtros[nome]
        if valor:
            texto = dict(categoria["opcoes"])[valor]
            sem_este = {n: v for n, v in busca.items() if n != nome}
            chips.append({"texto": f"{categoria['titulo']}: {texto}", "busca": sem_este})
    return chips
