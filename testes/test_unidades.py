"""CRUD da unidade acadêmica."""

NOME = "SELECT nome FROM UNIDADE_ACADEMICA WHERE sigla = %s"


def test_inserir_e_consultar(enviar, banco):
    texto = enviar("/unidades/nova", sigla="facet", nome="Exatas e Tecnologia")
    assert "cadastrada" in texto and "Exatas e Tecnologia" in texto
    assert banco.linhas(NOME, ("FACET",)) == [("Exatas e Tecnologia",)]


def test_sigla_repetida(enviar, banco):
    antes = banco.copia()
    assert "Já existe" in enviar("/unidades/nova", sigla="FAED", nome="x")
    assert banco.copia() == antes


def test_formulario_de_edicao_preenchido_com_chave_fixa(logado):
    texto = logado.get("/unidades/editar/FAED").text
    assert 'value="Faculdade de Educação"' in texto
    assert 'value="FAED" readonly disabled' in texto and 'name="sigla"' not in texto


def test_alterar_ignora_chave_enviada(enviar, banco):
    assert "alterada" in enviar("/unidades/editar/FAED", nome="Novo nome", sigla="OUTRA")
    assert banco.linhas(NOME, ("FAED",)) == [("Novo nome",)]
    assert banco.linhas(NOME, ("OUTRA",)) == []


def test_alterar_com_nome_vazio(enviar, banco):
    antes = banco.copia()
    assert "obrigatório" in enviar("/unidades/editar/FAED", nome="  ")
    assert banco.copia() == antes


def test_excluir_sem_vinculos(enviar, banco):
    enviar("/unidades/nova", sigla="VAZIA", nome="Sem vínculos")
    assert "excluída" in enviar("/unidades/excluir/VAZIA")
    assert banco.linhas(NOME, ("VAZIA",)) == []


def test_bloqueia_exclusao_com_servidores_e_projetos(enviar, banco):
    antes = banco.copia()
    texto = enviar("/unidades/excluir/FAED")
    assert "2 servidores lotados e 1 projeto vinculado" in texto
    assert banco.copia() == antes


def test_bloqueia_exclusao_so_com_servidores(enviar, banco):
    enviar("/projetos/excluir/PBD-2026-006")
    antes = banco.copia()
    assert "esta unidade tem 1 servidor lotado." in enviar("/unidades/excluir/FAEN")
    assert banco.copia() == antes


def test_inexistente(logado):
    assert logado.get("/unidades/editar/NADA").status_code == 404
    assert logado.post("/unidades/excluir/NADA").status_code == 404
