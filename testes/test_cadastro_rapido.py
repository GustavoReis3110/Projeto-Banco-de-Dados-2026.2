"""Cadastro rápido de aluno e servidor pelos modais do formulário de projeto."""

import pytest

SERVIDOR = {
    "nome": "Servidor Rápido", "siape": "9200000", "categoria": "Docente",
    "sexo": "F", "unidade": "FCA",
}
ALUNO = {"nome": "Aluno Rápido", "rga": "20260000000088", "cpf": "90000000088", "sexo": "M"}


def test_servidor_salvo_responde_o_item_da_lista(logado, banco):
    resposta = logado.post("/servidores/novo-rapido", data=SERVIDOR)
    assert resposta.status_code == 201
    assert resposta.json == {"valor": "9200000", "texto": "Servidor Rápido (SIAPE 9200000)"}
    assert banco.linhas(
        "SELECT nome, UNIDADE_ACADEMICA_sigla FROM SERVIDOR WHERE siape = '9200000'"
    ) == [("Servidor Rápido", "FCA")]


def test_aluno_salvo_responde_o_item_da_lista(logado, banco):
    resposta = logado.post("/alunos/novo-rapido", data=ALUNO)
    assert resposta.status_code == 201
    assert resposta.json == {
        "valor": "20260000000088", "texto": "Aluno Rápido (RGA 20260000000088)",
    }
    assert banco.valor("SELECT cpf FROM ALUNO WHERE rga = '20260000000088'") == "90000000088"


@pytest.mark.parametrize("rota, dados, campo, valor, mensagem", [
    ("servidores", SERVIDOR, "nome", "", "obrigatório"),
    ("servidores", SERVIDOR, "siape", "12", "7 dígitos"),
    ("servidores", SERVIDOR, "siape", "0000001", "com esse SIAPE"),
    ("servidores", SERVIDOR, "unidade", "NADA", "opção válida"),
    ("alunos", ALUNO, "cpf", "1", "11 dígitos"),
    ("alunos", ALUNO, "rga", "1", "14 dígitos"),
    ("alunos", ALUNO, "rga", "20260000000001", "com esse RGA"),
    ("alunos", ALUNO, "cpf", "90000000001", "com esse CPF"),
])
def test_mesmas_validacoes_do_cadastro(logado, banco, rota, dados, campo, valor, mensagem):
    antes = banco.copia()
    resposta = logado.post(f"/{rota}/novo-rapido", data={**dados, campo: valor})
    assert resposta.status_code == 400
    assert any(mensagem in erro for erro in resposta.json["erros"])
    assert banco.copia() == antes


def test_pessoa_nova_pode_ser_usada_no_projeto(logado, enviar, dados_projeto):
    logado.post("/servidores/novo-rapido", data=SERVIDOR)
    logado.post("/alunos/novo-rapido", data=ALUNO)
    texto = enviar("/projetos/novo", **{
        **dados_projeto, "coordenador": "9200000",
        "aluno": "20260000000088", "aluno_bolsa": "1",
    })
    assert "Projeto cadastrado" in texto
    assert "Servidor Rápido" in texto and "Aluno Rápido" in texto
