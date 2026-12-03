"""CRUD do aluno."""

import pytest

NOVO = {"nome": "Aluno Teste", "rga": "20260000000099", "cpf": "900.000.000-99", "sexo": "F"}
EXISTENTE = "20260000000001"
DADOS = "SELECT nome, cpf, sexo FROM ALUNO WHERE rga = %s"


def test_inserir_e_consultar(enviar, banco):
    texto = enviar("/alunos/novo", **NOVO)
    assert "Aluno cadastrado" in texto and "Aluno Teste" in texto
    assert banco.linhas(DADOS, (NOVO["rga"],)) == [("Aluno Teste", "90000000099", "F")]


@pytest.mark.parametrize("campo, valor, mensagem", [
    ("nome", "", "obrigatório"),
    ("cpf", "123", "11 dígitos"),
    ("rga", "1", "14 dígitos"),
    ("sexo", "X", "opção válida"),
    ("rga", EXISTENTE, "com esse RGA"),
    ("cpf", "90000000001", "com esse CPF"),
])
def test_inserir_invalido(enviar, banco, campo, valor, mensagem):
    antes = banco.copia()
    assert mensagem in enviar("/alunos/novo", **{**NOVO, campo: valor})
    assert banco.copia() == antes


def test_formulario_de_edicao_preenchido_com_chave_fixa(logado):
    texto = logado.get(f"/alunos/editar/{EXISTENTE}").text
    assert 'value="Ana Beatriz Martins"' in texto and 'value="90000000001"' in texto
    assert f'value="{EXISTENTE}" readonly disabled' in texto and 'name="rga"' not in texto


def test_alterar_ignora_chave_enviada(enviar, banco):
    dados = {"nome": "Ana Nova", "cpf": "90000000001", "sexo": "F", "rga": NOVO["rga"]}
    assert "Aluno alterado" in enviar(f"/alunos/editar/{EXISTENTE}", **dados)
    assert banco.linhas(DADOS, (EXISTENTE,)) == [("Ana Nova", "90000000001", "F")]
    assert banco.linhas(DADOS, (NOVO["rga"],)) == []


def test_alterar_para_cpf_de_outro(enviar, banco):
    antes = banco.copia()
    texto = enviar(f"/alunos/editar/{EXISTENTE}", nome="Ana", cpf="90000000002", sexo="F")
    assert "com esse CPF" in texto
    assert banco.copia() == antes


def test_excluir_sem_projetos(enviar, banco):
    enviar("/alunos/novo", **NOVO)
    assert "Aluno excluído" in enviar(f"/alunos/excluir/{NOVO['rga']}")
    assert banco.linhas(DADOS, (NOVO["rga"],)) == []


def test_bloqueia_exclusao_de_participante(enviar, banco):
    enviar("/vinculos/alunos/vincular/PBD-2026-002", aluno=EXISTENTE, bolsa="0")
    antes = banco.copia()
    texto = enviar(f"/alunos/excluir/{EXISTENTE}")
    assert "participa de 2 projetos" in texto and "Desvincule-o primeiro" in texto
    assert banco.copia() == antes


def test_excluir_depois_de_desvincular(enviar, banco):
    enviar("/vinculos/alunos/desvincular/PBD-2026-001", aluno=EXISTENTE)
    assert "Aluno excluído" in enviar(f"/alunos/excluir/{EXISTENTE}")
    assert banco.linhas(DADOS, (EXISTENTE,)) == []


def test_inexistente(logado):
    assert logado.get("/alunos/editar/123").status_code == 404
    assert logado.post("/alunos/excluir/123").status_code == 404
