"""CRUD do projeto, transações com as tabelas multivaloradas e busca."""

import re

import mysql.connector
import pytest

from consultas.projetos import atualizar_projeto, excluir_projeto, inserir_projeto

NUMERO = "PBD-2026-006"  # tem FUNDECT, 5 palavras-chave, ODS 2 e 2 alunos
ASSOCIATIVAS = (
    "ALUNO_has_PROJETO", "SERVIDOR_has_PROJETO", "ODS_has_PROJETO",
    "PROJETO_SUB_AREA", "PROJETO_PALAVRA_CHAVE", "PROJETO_FINANCIADOR",
)
COORDENADOR = "SELECT SERVIDOR_siape FROM PROJETO WHERE numero_processo = %s"


def listas_no_banco(banco, numero):
    onde = "WHERE PROJETO_numero_processo = %s"
    return {
        "sub_areas": banco.coluna(f"SELECT sub_area FROM PROJETO_SUB_AREA {onde}", (numero,)),
        "palavras": banco.coluna(
            f"SELECT palavra_chave FROM PROJETO_PALAVRA_CHAVE {onde}", (numero,)
        ),
        "financiadores": banco.coluna(
            f"SELECT financiador FROM PROJETO_FINANCIADOR {onde}", (numero,)
        ),
        "ods": banco.coluna(f"SELECT ODS_id FROM ODS_has_PROJETO {onde}", (numero,)),
    }


LISTAS_NOVAS = {
    "sub_areas": {"Banco de Dados"},
    "palavras": {"sql", "web", "python"},
    "financiadores": {"CNPq", "Capes"},
    "ods": {4, 9},
}


def projeto_para_funcao(numero):
    """Dados no formato que as funções de consultas/projetos.py recebem."""
    return {
        "numero_processo": numero, "titulo": "Título alterado", "tipo": "Pesquisa",
        "situacao": "Concluído", "data_inicio": "2026-01-01", "data_termino": None,
        "area": "X", "local": "X", "ocorrencia": "X", "coordenador": "0000006",
        "unidade": "FAEN", "bolsa_coordena": 0, "relevancia_regional": 0, "it": 0, "mpf": 0,
    }


# ---------- Inserir e consultar ----------

def test_inserir_grava_as_cinco_tabelas(enviar, banco, dados_projeto):
    texto = enviar("/projetos/novo", **dados_projeto)
    assert "Projeto cadastrado" in texto and "31/12/2026" in texto and "CNPq" in texto
    numero = dados_projeto["numero_processo"]
    assert banco.linhas(
        """SELECT titulo, SERVIDOR_siape, bolsa_coordena, it, mpf, local
           FROM PROJETO WHERE numero_processo = %s""",
        (numero,),
    ) == [("Projeto de teste", "0000001", 1, 1, 0, "Não informado")]
    assert listas_no_banco(banco, numero) == LISTAS_NOVAS


@pytest.mark.parametrize("campo, valor, mensagem", [
    ("titulo", "", "obrigatório"),
    ("data_inicio", "", "obrigatório"),
    ("data_termino", "2026-01-01", "posterior"),
    ("numero_processo", "PBD-2026-001", "Já existe"),
    ("numero_processo", "../x y", "Número do processo: use"),
    ("ods", ["99"], "opções válidas em ODS"),
    ("palavras_chave", "x" * 46, "máximo 45"),
    ("coordenador", "123", "opção válida"),
])
def test_inserir_invalido(enviar, banco, dados_projeto, campo, valor, mensagem):
    antes = banco.copia()
    assert mensagem in enviar("/projetos/novo", **{**dados_projeto, campo: valor})
    assert banco.copia() == antes


def test_rollback_na_insercao(contexto, banco):
    """PROJETO e 3 tabelas são inseridos, mas o ODS 99 não existe: nada pode ficar."""
    antes = banco.copia()
    with pytest.raises(mysql.connector.IntegrityError):
        inserir_projeto(projeto_para_funcao("ROLLBACK-1"), ["a"], ["b"], ["c"], [99])
    assert banco.copia() == antes


# ---------- Participantes no cadastro ----------

COM_PARTICIPANTES = {
    "colaborador": ["9000001", "9000002"], "colaborador_bolsa": ["1", "0"],
    "aluno": ["20260000000001", "20260000000002"], "aluno_bolsa": ["0", "1"],
}
COLABORADORES = """SELECT SERVIDOR_siape, bolsa FROM SERVIDOR_has_PROJETO
                   WHERE PROJETO_numero_processo = %s ORDER BY 1"""
ALUNOS = """SELECT ALUNO_rga, bolsa FROM ALUNO_has_PROJETO
            WHERE PROJETO_numero_processo = %s ORDER BY 1"""


def test_inserir_com_participantes(enviar, banco, dados_projeto):
    texto = enviar("/projetos/novo", **dados_projeto, **COM_PARTICIPANTES)
    assert "Projeto cadastrado" in texto and "Ricardo Almeida Torres" in texto
    numero = dados_projeto["numero_processo"]
    assert banco.linhas(COLABORADORES, (numero,)) == [("9000001", 1), ("9000002", 0)]
    assert banco.linhas(ALUNOS, (numero,)) == [("20260000000001", 0), ("20260000000002", 1)]
    assert listas_no_banco(banco, numero) == LISTAS_NOVAS


@pytest.mark.parametrize("mudanca, mensagem", [
    ({"colaborador": ["0000001", "9000002"]}, "coordenador não pode estar entre"),
    ({"colaborador": ["9000001", "9000001"]}, "Colaboradores: há pessoas repetidas"),
    ({"aluno": ["20260000000001"] * 2}, "Alunos participantes: há pessoas repetidas"),
    ({"colaborador": ["9000001", "999"]}, "Colaboradores: há uma opção inválida"),
    ({"aluno": ["20260000000001", ""]}, "Alunos participantes: há uma opção inválida"),
    ({"aluno_bolsa": ["0", "2"]}, "Alunos participantes: há uma opção inválida"),
    ({"aluno_bolsa": ["0"]}, "Alunos participantes: há uma opção inválida"),
    ({"titulo": ""}, "obrigatório"),
])
def test_participantes_invalidos_nao_gravam_nada(enviar, banco, dados_projeto, mudanca, mensagem):
    antes = banco.copia()
    dados = {**dados_projeto, **COM_PARTICIPANTES, **mudanca}
    assert mensagem in enviar("/projetos/novo", **dados)
    assert banco.copia() == antes


def test_erro_mantem_os_participantes_na_tela(enviar, dados_projeto):
    texto = enviar("/projetos/novo", **{**dados_projeto, **COM_PARTICIPANTES, "titulo": ""})
    linhas = re.findall(
        r'name="(colaborador|aluno)" value="(\w+)">.*?value="(\d)" selected', texto, re.S
    )
    assert linhas == [
        ("colaborador", "9000001", "1"), ("colaborador", "9000002", "0"),
        ("aluno", "20260000000001", "0"), ("aluno", "20260000000002", "1"),
    ]


@pytest.mark.parametrize("colaboradores, alunos", [
    ([("9000001", 1), ("XXXXXXX", 0)], []),
    ([("9000001", 1)], [("20260000000001", 1), ("X", 0)]),
])
def test_rollback_com_participantes(contexto, banco, colaboradores, alunos):
    """Tudo já foi inserido quando a última pessoa falha: nada pode ficar."""
    antes = banco.copia()
    with pytest.raises(mysql.connector.IntegrityError):
        inserir_projeto(
            projeto_para_funcao("ROLLBACK-2"), ["a"], ["b"], ["c"], [4], colaboradores, alunos
        )
    assert banco.copia() == antes


def test_formulario_de_cadastro_tem_listas_e_modais(logado):
    texto = logado.get("/projetos/novo").text
    assert "Ricardo Almeida Torres (SIAPE 9000001)" in texto
    assert "Ana Beatriz Martins (RGA 20260000000001)" in texto
    assert 'id="modal-servidor"' in texto and 'id="modal-aluno"' in texto
    identificadores = re.findall(r'\sid="([^"]+)"', texto)
    assert len(identificadores) == len(set(identificadores))  # nenhum id repetido


def test_edicao_tem_aviso_e_ignora_participantes(logado, enviar, banco, dados_projeto):
    texto = logado.get(f"/projetos/editar/{NUMERO}").text
    assert "Para alterar colaboradores e alunos" in texto
    assert f"/projetos/detalhe/{NUMERO}#participantes" in texto
    assert "col-12 participantes" not in texto and "modal-servidor" not in texto
    antes = banco.linhas(ALUNOS, (NUMERO,)), banco.linhas(COLABORADORES, (NUMERO,))
    enviar(f"/projetos/editar/{NUMERO}", **dados_projeto, **COM_PARTICIPANTES)
    assert (banco.linhas(ALUNOS, (NUMERO,)), banco.linhas(COLABORADORES, (NUMERO,))) == antes


# ---------- Alterar ----------

def test_formulario_de_edicao_preenchido_com_chave_fixa(logado):
    texto = logado.get(f"/projetos/editar/{NUMERO}").text
    assert 'value="2022-09-19"' in texto and 'value="FUNDECT"' in texto
    assert "Caryocar brasiliense" in texto and '<option value="0000006" selected>' in texto
    assert re.search(r'id="ods2" value="2"\s+checked', texto)
    assert not re.search(r'id="ods3" value="3"\s+checked', texto)
    assert re.search(r'name="it" value="1"\s+checked', texto)
    assert not re.search(r'name="mpf" value="1"\s+checked', texto)
    assert f'value="{NUMERO}" readonly disabled' in texto
    assert 'name="numero_processo"' not in texto


def test_alterar_troca_dados_e_listas(enviar, banco, dados_projeto):
    # dados_projeto leva outro numero_processo: ele deve ser ignorado.
    assert "Projeto alterado" in enviar(f"/projetos/editar/{NUMERO}", **dados_projeto)
    titulo = banco.valor("SELECT titulo FROM PROJETO WHERE numero_processo = %s", (NUMERO,))
    assert titulo == "Projeto de teste"
    assert listas_no_banco(banco, NUMERO) == LISTAS_NOVAS
    assert banco.valor("SELECT COUNT(*) FROM PROJETO") == 7
    # Os alunos continuam no projeto, e os outros projetos não são afetados.
    assert banco.valor(
        "SELECT COUNT(*) FROM ALUNO_has_PROJETO WHERE PROJETO_numero_processo = %s", (NUMERO,)
    ) == 2
    assert listas_no_banco(banco, "PBD-2026-007")["financiadores"] == {"Capes"}


@pytest.mark.parametrize("numero", [f"PBD-2026-00{i}" for i in range(1, 8)])
def test_abrir_e_salvar_sem_mudar_nada(logado, banco, numero):
    """O que a tela mostra, se enviado de volta, deve deixar tudo igual."""
    antes = banco.copia()
    texto = logado.get(f"/projetos/editar/{numero}").text
    dados = dict(re.findall(r'<input class="form-control"[^>]*name="(\w+)"\s+value="([^"]*)"', texto))
    for nome in re.findall(r'name="(\w+)" value="1"\s+checked', texto):
        dados[nome] = "1"
    dados["ods"] = re.findall(r'id="ods\d+" value="(\d+)"\s+checked', texto)
    dados["titulo"] = re.search(r"<textarea[^>]*>(.*?)</textarea>", texto, re.S)[1]
    for nome, opcoes in re.findall(r'<select[^>]*name="(\w+)"[^>]*>(.*?)</select>', texto, re.S):
        dados[nome] = re.search(r'value="([^"]*)" selected', opcoes)[1]
    resposta = logado.post(f"/projetos/editar/{numero}", data=dados, follow_redirects=True)
    assert "Projeto alterado" in resposta.text
    assert banco.copia() == antes


def test_alterar_esvaziando_as_listas(enviar, banco, dados_projeto):
    vazios = {
        "sub_areas": "", "palavras_chave": "", "financiadores": "", "ods": [], "data_termino": "",
    }
    texto = enviar(f"/projetos/editar/{NUMERO}", **{**dados_projeto, **vazios})
    assert "Projeto alterado" in texto
    assert not any(listas_no_banco(banco, NUMERO).values())
    assert banco.valor(
        "SELECT data_termino FROM PROJETO WHERE numero_processo = %s", (NUMERO,)
    ) is None


def test_alterar_invalido_nao_grava_e_mantem_o_digitado(enviar, banco, dados_projeto):
    antes = banco.copia()
    texto = enviar(f"/projetos/editar/{NUMERO}", **{**dados_projeto, "data_termino": "2020-01-01"})
    assert "posterior" in texto and "Projeto de teste</textarea>" in texto
    assert banco.copia() == antes


def test_rollback_na_alteracao(contexto, banco):
    """O UPDATE e os DELETEs já rodaram quando o ODS 99 falha: tudo deve voltar."""
    antes = banco.copia()
    with pytest.raises(mysql.connector.IntegrityError):
        atualizar_projeto(projeto_para_funcao(NUMERO), ["a"], ["b"], ["c"], [99])
    assert banco.copia() == antes


def test_novo_coordenador_nao_pode_ser_colaborador(enviar, banco, dados_projeto):
    antes = banco.copia()
    texto = enviar("/projetos/editar/PBD-2026-001", **{**dados_projeto, "coordenador": "9000001"})
    assert "já é colaborador deste projeto" in texto
    assert banco.copia() == antes


def test_trocar_coordenador_por_quem_nao_colabora(enviar, banco, dados_projeto):
    texto = enviar("/projetos/editar/PBD-2026-001", **{**dados_projeto, "coordenador": "9000003"})
    assert "Projeto alterado" in texto
    assert banco.valor(COORDENADOR, ("PBD-2026-001",)) == "9000003"


# ---------- Excluir ----------

def test_excluir_apaga_projeto_e_associativas(enviar, banco):
    numero = "PBD-2026-007"  # tem linhas nas 6 tabelas associativas
    conta = "SELECT COUNT(*) FROM {} WHERE PROJETO_numero_processo = %s"
    for tabela in ASSOCIATIVAS:
        assert banco.valor(conta.format(tabela), (numero,)) > 0
    antes = banco.copia()

    assert "Projeto excluído" in enviar(f"/projetos/excluir/{numero}")

    depois = banco.copia()
    assert len(depois["PROJETO"]) == len(antes["PROJETO"]) - 1
    for tabela in ASSOCIATIVAS:
        assert banco.valor(conta.format(tabela), (numero,)) == 0
    # Alunos, servidores, unidades e ODS continuam no banco.
    for tabela in ("ALUNO", "SERVIDOR", "UNIDADE_ACADEMICA", "ODS"):
        assert depois[tabela] == antes[tabela]


def test_rollback_na_exclusao(contexto, banco):
    """Um gatilho faz o DELETE do PROJETO falhar; os vínculos devem voltar."""
    antes = banco.copia()
    cursor = banco.conexao.cursor()
    cursor.execute(
        "CREATE TRIGGER impede_exclusao BEFORE DELETE ON PROJETO FOR EACH ROW "
        "SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'falha provocada pelo teste'"
    )
    try:
        with pytest.raises(mysql.connector.Error, match="falha provocada"):
            excluir_projeto("PBD-2026-007")
    finally:
        cursor.execute("DROP TRIGGER impede_exclusao")
    assert banco.copia() == antes


def test_inexistente(logado):
    assert logado.get("/projetos/editar/NADA").status_code == 404
    assert logado.post("/projetos/excluir/NADA").status_code == 404
    assert logado.get("/projetos/detalhe/NADA").status_code == 404


# ---------- Busca pública ----------

@pytest.mark.parametrize("busca, esperado", [
    ({}, 7),
    ({"termo": "onu"}, 1),
    ({"modo": "numero", "termo": "007"}, 1),
    ({"modo": "servidor", "termo": "moretti"}, 1),
    ({"modo": "servidor", "termo": "ricardo"}, 1),
    ({"modo": "servidor", "termo": "ricardo", "unidade": "FCH"}, 0),
    ({"modo": "aluno", "termo": "martins"}, 2),
    ({"modo": "aluno", "termo": "martins", "unidade": "FAEN"}, 1),
    ({"ods": "16"}, 2),
    ({"ods": "16", "situacao": "Concluído"}, 1),
    ({"tipo": "Extensão"}, 0),
    ({"termo": "' OR 1=1 -- "}, 0),
    ({"termo": "%"}, 0),
])
def test_busca(visitante, busca, esperado):
    texto = visitante.get("/", query_string=busca).text
    assert int(re.search(r"(\d+) projetos? encontrado", texto)[1]) == esperado
