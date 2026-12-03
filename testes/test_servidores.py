"""CRUD do servidor."""

import pytest

NOVO = {
    "nome": "Servidor Teste", "siape": "9100000", "categoria": "Docente",
    "sexo": "M", "unidade": "FCA",
}
DADOS = "SELECT nome, categoria, sexo, UNIDADE_ACADEMICA_sigla FROM SERVIDOR WHERE siape = %s"


def test_inserir_e_consultar(enviar, banco):
    texto = enviar("/servidores/novo", **NOVO)
    assert "Servidor cadastrado" in texto and "Servidor Teste" in texto
    assert banco.linhas(DADOS, ("9100000",)) == [("Servidor Teste", "Docente", "M", "FCA")]


@pytest.mark.parametrize("campo, valor, mensagem", [
    ("nome", "", "obrigatório"),
    ("siape", "12", "7 dígitos"),
    ("siape", "0000001", "com esse SIAPE"),
    ("categoria", "X", "opção válida"),
    ("unidade", "NADA", "opção válida"),
])
def test_inserir_invalido(enviar, banco, campo, valor, mensagem):
    antes = banco.copia()
    assert mensagem in enviar("/servidores/novo", **{**NOVO, campo: valor})
    assert banco.copia() == antes


def test_formulario_de_edicao_preenchido_com_chave_fixa(logado):
    texto = logado.get("/servidores/editar/0000001").text
    assert 'value="Alessandra Cristina Furtado"' in texto
    assert '<option value="FAED" selected>' in texto
    assert 'value="0000001" readonly disabled' in texto and 'name="siape"' not in texto


def test_alterar_ignora_chave_enviada(enviar, banco):
    texto = enviar("/servidores/editar/0000001", **{**NOVO, "nome": "Nome Novo"})
    assert "Servidor alterado" in texto
    assert banco.linhas(DADOS, ("0000001",)) == [("Nome Novo", "Docente", "M", "FCA")]
    assert banco.linhas(DADOS, ("9100000",)) == []


def test_alterar_invalido(enviar, banco):
    antes = banco.copia()
    texto = enviar("/servidores/editar/0000001", **{**NOVO, "unidade": "NADA"})
    assert "opção válida" in texto
    assert banco.copia() == antes


def test_excluir_sem_projetos(enviar, banco):
    enviar("/servidores/novo", **NOVO)
    assert "Servidor excluído" in enviar("/servidores/excluir/9100000")
    assert banco.linhas(DADOS, ("9100000",)) == []


@pytest.mark.parametrize("siape, motivo", [
    ("0000001", "este servidor coordena 1 projeto."),
    ("9000001", "este servidor colabora em 1 projeto."),
])
def test_bloqueia_exclusao_com_projetos(enviar, banco, siape, motivo):
    antes = banco.copia()
    assert motivo in enviar(f"/servidores/excluir/{siape}")
    assert banco.copia() == antes


def test_bloqueio_cita_os_dois_motivos(enviar):
    enviar("/vinculos/colaboradores/vincular/PBD-2026-002", servidor="0000001", bolsa="0")
    texto = enviar("/servidores/excluir/0000001")
    assert "coordena 1 projeto e colabora em 1 projeto" in texto


def test_inexistente(logado):
    assert logado.get("/servidores/editar/123").status_code == 404
    assert logado.post("/servidores/excluir/123").status_code == 404
