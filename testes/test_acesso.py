"""Login, bloqueio das rotas restritas e privacidade dos visitantes."""

import re

import pytest

PAGINAS_RESTRITAS = [
    "/projetos/", "/alunos/", "/servidores/", "/unidades/",
    "/projetos/novo", "/alunos/novo", "/servidores/novo", "/unidades/nova",
    "/projetos/editar/PBD-2026-001", "/alunos/editar/20260000000001",
    "/servidores/editar/0000001", "/unidades/editar/FAED",
]
SO_POST = [
    "/alunos/novo-rapido", "/servidores/novo-rapido",
    "/projetos/excluir/PBD-2026-001", "/alunos/excluir/20260000000001",
    "/servidores/excluir/0000001", "/unidades/excluir/FAED",
    "/vinculos/alunos/vincular/PBD-2026-001",
    "/vinculos/alunos/bolsa/PBD-2026-001",
    "/vinculos/alunos/desvincular/PBD-2026-001",
    "/vinculos/colaboradores/vincular/PBD-2026-001",
    "/vinculos/colaboradores/bolsa/PBD-2026-001",
    "/vinculos/colaboradores/desvincular/PBD-2026-001",
]
COM_FORMULARIO = [p for p in PAGINAS_RESTRITAS if not p.endswith("/")]
DADOS_PESSOAIS = r"2026000000\d{4}|9000000\d{4}|\b900000\d\b|\b000000\d\b"


@pytest.mark.parametrize("endereco", PAGINAS_RESTRITAS)
def test_visitante_nao_abre_pagina_restrita(visitante, endereco):
    resposta = visitante.get(endereco)
    assert resposta.status_code == 302 and resposta.location.startswith("/login")


@pytest.mark.parametrize("endereco", COM_FORMULARIO + SO_POST)
def test_visitante_nao_executa_acao(visitante, banco, endereco):
    antes = banco.copia()
    resposta = visitante.post(
        endereco, data={"aluno": "20260000000001", "servidor": "9000001", "bolsa": "1"}
    )
    assert resposta.status_code == 302 and resposta.location.startswith("/login")
    assert banco.copia() == antes


@pytest.mark.parametrize("endereco", SO_POST)
def test_acao_nao_aceita_get(logado, banco, endereco):
    antes = banco.copia()
    assert logado.get(endereco).status_code == 405
    assert banco.copia() == antes


def test_toda_rota_nova_exige_login(visitante):
    """Se uma rota for criada sem proteção, este teste avisa."""
    publicas = {
        "static", "inicio.pagina_inicial", "login.entrar", "login.sair", "projetos.detalhar",
    }
    for regra in visitante.application.url_map.iter_rules():
        if regra.endpoint not in publicas:
            endereco = re.sub(r"<[^>]+>", "X", regra.rule)
            metodo = visitante.get if "GET" in regra.methods else visitante.post
            resposta = metodo(endereco)
            assert resposta.status_code == 302 and "/login" in resposta.location, endereco


def test_senha_errada(visitante):
    resposta = visitante.post("/login", data={"login": "professor", "senha": "x"})
    assert resposta.status_code == 401


def test_logout(logado):
    logado.post("/logout")
    assert logado.get("/alunos/").status_code == 302


def test_visitante_nao_ve_dados_pessoais_nem_botoes(visitante):
    paginas = ["/"] + [f"/projetos/detalhe/PBD-2026-00{i}" for i in range(1, 8)]
    texto = "".join(visitante.get(pagina).text for pagina in paginas)
    assert not re.search(DADOS_PESSOAIS, texto)
    assert "Excluir" not in texto and "Editar" not in texto and "incular" not in texto
    assert "Ana Beatriz Martins" in texto  # os nomes continuam públicos


def test_logado_ve_botoes_no_detalhe(logado):
    texto = logado.get("/projetos/detalhe/PBD-2026-001").text
    assert "Editar" in texto and "Desvincular" in texto and "modal-confirmar" in texto
