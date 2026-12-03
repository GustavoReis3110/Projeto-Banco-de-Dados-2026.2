"""Vínculos aluno-projeto e servidor-projeto."""

import pytest

PROJETO = "PBD-2026-001"  # coordenado por 0000001, com o colaborador 9000001
BOLSA_ALUNO = """SELECT bolsa FROM ALUNO_has_PROJETO
                 WHERE ALUNO_rga = %s AND PROJETO_numero_processo = %s"""
BOLSA_SERVIDOR = """SELECT bolsa FROM SERVIDOR_has_PROJETO
                    WHERE SERVIDOR_siape = %s AND PROJETO_numero_processo = %s"""

# Os mesmos testes valem para os dois tipos de vínculo.
OS_DOIS_TIPOS = pytest.mark.parametrize("rota, campo, novo, vinculado, consulta", [
    ("alunos", "aluno", "20260000000005", "20260000000001", BOLSA_ALUNO),
    ("colaboradores", "servidor", "9000003", "9000001", BOLSA_SERVIDOR),
])


@OS_DOIS_TIPOS
@pytest.mark.parametrize("bolsa", ["0", "1"])
def test_vincular_e_consultar(enviar, banco, rota, campo, novo, vinculado, consulta, bolsa):
    texto = enviar(f"/vinculos/{rota}/vincular/{PROJETO}", **{campo: novo, "bolsa": bolsa})
    assert "vinculado." in texto and f"<td>{novo}</td>" in texto
    assert banco.linhas(consulta, (novo, PROJETO)) == [(int(bolsa),)]


@OS_DOIS_TIPOS
def test_nao_vincula_duas_vezes(enviar, banco, rota, campo, novo, vinculado, consulta):
    antes = banco.copia()
    texto = enviar(f"/vinculos/{rota}/vincular/{PROJETO}", **{campo: vinculado, "bolsa": "1"})
    assert "já está vinculado" in texto or "já é colaborador" in texto
    assert banco.copia() == antes


@OS_DOIS_TIPOS
def test_alterar_bolsa(enviar, banco, rota, campo, novo, vinculado, consulta):
    trocada = 1 - banco.valor(consulta, (vinculado, PROJETO))
    dados = {campo: vinculado, "bolsa": str(trocada)}
    assert "Bolsa alterada" in enviar(f"/vinculos/{rota}/bolsa/{PROJETO}", **dados)
    assert banco.valor(consulta, (vinculado, PROJETO)) == trocada
    # Salvar de novo, sem mudar nada, também deve dar certo.
    assert "Bolsa alterada" in enviar(f"/vinculos/{rota}/bolsa/{PROJETO}", **dados)


@OS_DOIS_TIPOS
def test_desvincular(enviar, banco, rota, campo, novo, vinculado, consulta):
    texto = enviar(f"/vinculos/{rota}/desvincular/{PROJETO}", **{campo: vinculado})
    assert "desvinculado" in texto
    assert banco.linhas(consulta, (vinculado, PROJETO)) == []


@OS_DOIS_TIPOS
def test_quem_nao_esta_vinculado(enviar, rota, campo, novo, vinculado, consulta):
    mensagem = "não está mais vinculada"
    dados = {campo: novo, "bolsa": "1"}
    assert mensagem in enviar(f"/vinculos/{rota}/bolsa/{PROJETO}", **dados)
    assert mensagem in enviar(f"/vinculos/{rota}/desvincular/{PROJETO}", **dados)


@OS_DOIS_TIPOS
def test_dados_invalidos(enviar, banco, rota, campo, novo, vinculado, consulta):
    antes = banco.copia()
    for pessoa, bolsa in (("", "1"), ("999", "1"), (novo, "2")):
        texto = enviar(f"/vinculos/{rota}/vincular/{PROJETO}", **{campo: pessoa, "bolsa": bolsa})
        assert "opção válida" in texto
    assert banco.copia() == antes


@OS_DOIS_TIPOS
def test_projeto_inexistente(logado, banco, rota, campo, novo, vinculado, consulta):
    antes = banco.copia()
    resposta = logado.post(f"/vinculos/{rota}/vincular/NADA", data={campo: novo, "bolsa": "1"})
    assert resposta.status_code == 302
    assert banco.copia() == antes


def test_coordenador_nao_vira_colaborador(enviar, banco):
    antes = banco.copia()
    texto = enviar(
        f"/vinculos/colaboradores/vincular/{PROJETO}", servidor="0000001", bolsa="0"
    )
    assert "é o coordenador do projeto" in texto
    assert banco.copia() == antes


def test_lista_nao_oferece_coordenador_nem_vinculados(logado):
    texto = logado.get(f"/projetos/detalhe/{PROJETO}").text
    assert '<option value="9000003">' in texto
    for codigo in ("0000001", "9000001", "20260000000001"):
        assert f'<option value="{codigo}">' not in texto
