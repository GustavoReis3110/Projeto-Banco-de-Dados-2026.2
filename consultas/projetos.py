"""Comandos SQL de PROJETO e das tabelas ligadas a ele.

As consultas da lista e do detalhe partem do notebook
PBD_N2_consultas_Emilly.ipynb.
"""

from db import consultar, consultar_um, transacao
from erros import RegraVioladaError


# Cada modo de busca tem um trecho fixo de SQL. O usuário só escolhe QUAL usar:
# o que ele digita entra sempre como parâmetro (%(termo)s), nunca no SQL.
CONDICAO_POR_MODO = {
    "titulo": "p.titulo LIKE %(termo)s",
    "numero": "p.numero_processo LIKE %(termo)s",
    # s é o coordenador (vem do JOIN); c é um colaborador. Os parênteses fazem o
    # OR valer só aqui dentro, sem se misturar com o AND dos filtros.
    # EXISTS pergunta: "existe alguma linha que liga este projeto a essa pessoa?"
    # Assim o projeto aparece uma vez só, mesmo que várias pessoas combinem.
    "servidor": """(s.nome LIKE %(termo)s OR EXISTS (
        SELECT 1
        FROM SERVIDOR_has_PROJETO sp
        JOIN SERVIDOR c ON c.siape = sp.SERVIDOR_siape
        WHERE sp.PROJETO_numero_processo = p.numero_processo
          AND c.nome LIKE %(termo)s))""",
    "aluno": """EXISTS (
        SELECT 1
        FROM ALUNO_has_PROJETO ap
        JOIN ALUNO a ON a.rga = ap.ALUNO_rga
        WHERE ap.PROJETO_numero_processo = p.numero_processo
          AND a.nome LIKE %(termo)s)""",
}

CONDICAO_POR_FILTRO = {
    "unidade": "p.UNIDADE_ACADEMICA_sigla = %(unidade)s",
    "situacao": "p.situacao = %(situacao)s",
    "tipo": "p.tipo = %(tipo)s",
    "ods": """EXISTS (
        SELECT 1
        FROM ODS_has_PROJETO op
        WHERE op.PROJETO_numero_processo = p.numero_processo
          AND op.ODS_id = %(ods)s)""",
}


def buscar_projetos(modo="titulo", termo=None, **filtros):
    """Lista os projetos que atendem à busca E a todos os filtros.

    Só entram no WHERE as condições usadas; sem nenhuma, vêm todos os projetos.
    """
    condicoes = []
    valores = {}
    if termo:
        condicoes.append(CONDICAO_POR_MODO[modo])
        valores["termo"] = _padrao_like(termo)
    for nome, valor in filtros.items():
        if valor:
            condicoes.append(CONDICAO_POR_FILTRO[nome])
            valores[nome] = valor

    onde = "WHERE " + " AND ".join(condicoes) if condicoes else ""
    return consultar(
        f"""
        SELECT p.numero_processo, p.titulo, p.situacao, p.tipo,
               s.nome AS coordenador, u.sigla AS unidade, u.nome AS unidade_nome
        FROM PROJETO p
        JOIN SERVIDOR s          ON p.SERVIDOR_siape = s.siape
        JOIN UNIDADE_ACADEMICA u ON p.UNIDADE_ACADEMICA_sigla = u.sigla
        {onde}
        ORDER BY p.data_inicio DESC, p.numero_processo
        """,
        valores,
    )


def _padrao_like(busca):
    """Monta o padrão do LIKE; % e _ digitados valem como caracteres comuns."""
    for especial in ("\\", "%", "_"):
        busca = busca.replace(especial, "\\" + especial)
    return f"%{busca}%"


def buscar_projeto(numero):
    """Devolve o projeto com tudo que está ligado a ele, ou None.

    A página é pública: por isso as consultas nem trazem CPF, RGA e SIAPE.

    É uma consulta por seção: um único JOIN com tudo repetiria as linhas
    (3 palavras-chave x 2 alunos = 6 linhas).
    """
    projeto = consultar_um(
        """
        SELECT p.numero_processo, p.titulo, p.data_inicio, p.data_termino,
               p.situacao, p.area, p.local, p.relevancia_regional, p.it, p.mpf,
               p.tipo, p.ocorrencia, p.bolsa_coordena,
               s.nome AS coordenador, u.nome AS unidade
        FROM PROJETO p
        JOIN SERVIDOR s          ON p.SERVIDOR_siape = s.siape
        JOIN UNIDADE_ACADEMICA u ON p.UNIDADE_ACADEMICA_sigla = u.sigla
        WHERE p.numero_processo = %s
        """,
        (numero,),
    )
    if projeto is None:
        return None

    projeto["colaboradores"] = consultar(
        """
        SELECT s.nome, s.categoria, sp.bolsa
        FROM SERVIDOR_has_PROJETO sp
        JOIN SERVIDOR s ON s.siape = sp.SERVIDOR_siape
        WHERE sp.PROJETO_numero_processo = %s
        ORDER BY s.nome
        """,
        (numero,),
    )
    projeto["alunos"] = consultar(
        """
        SELECT a.nome, ap.bolsa
        FROM ALUNO_has_PROJETO ap
        JOIN ALUNO a ON a.rga = ap.ALUNO_rga
        WHERE ap.PROJETO_numero_processo = %s
        ORDER BY a.nome
        """,
        (numero,),
    )
    projeto["ods"] = consultar(
        """
        SELECT o.id, o.descricao
        FROM ODS_has_PROJETO op
        JOIN ODS o ON o.id = op.ODS_id
        WHERE op.PROJETO_numero_processo = %s
        ORDER BY o.id
        """,
        (numero,),
    )
    projeto["sub_areas"] = consultar(
        "SELECT sub_area AS valor FROM PROJETO_SUB_AREA WHERE PROJETO_numero_processo = %s",
        (numero,),
    )
    projeto["palavras_chave"] = consultar(
        "SELECT palavra_chave AS valor FROM PROJETO_PALAVRA_CHAVE WHERE PROJETO_numero_processo = %s",
        (numero,),
    )
    projeto["financiadores"] = consultar(
        "SELECT financiador AS valor FROM PROJETO_FINANCIADOR WHERE PROJETO_numero_processo = %s",
        (numero,),
    )
    return projeto


def inserir_projeto(
    projeto, sub_areas, palavras_chave, financiadores, ods, colaboradores=(), alunos=()
):
    """Grava o projeto, suas listas e seus participantes em UMA transação.

    colaboradores e alunos são pares (siape ou rga, bolsa).

    O PROJETO vem primeiro porque as outras tabelas apontam para ele (chave
    estrangeira). Se qualquer INSERT falhar, o rollback desfaz todos.
    """
    numero = projeto["numero_processo"]
    if projeto["coordenador"] in [siape for siape, _ in colaboradores]:
        raise RegraVioladaError("O coordenador não pode estar entre os colaboradores.")
    with transacao() as cursor:
        cursor.execute(
            """
            INSERT INTO PROJETO
                (numero_processo, titulo, data_inicio, data_termino, situacao,
                 area, local, relevancia_regional, it, mpf, tipo, ocorrencia,
                 SERVIDOR_siape, UNIDADE_ACADEMICA_sigla, bolsa_coordena)
            VALUES
                (%(numero_processo)s, %(titulo)s, %(data_inicio)s, %(data_termino)s,
                 %(situacao)s, %(area)s, %(local)s, %(relevancia_regional)s, %(it)s,
                 %(mpf)s, %(tipo)s, %(ocorrencia)s, %(coordenador)s, %(unidade)s,
                 %(bolsa_coordena)s)
            """,
            projeto,
        )
        _inserir_multivalorados(cursor, numero, sub_areas, palavras_chave, financiadores, ods)
        for siape, bolsa in colaboradores:
            cursor.execute(
                """
                INSERT INTO SERVIDOR_has_PROJETO (SERVIDOR_siape, PROJETO_numero_processo, bolsa)
                VALUES (%s, %s, %s)
                """,
                (siape, numero, bolsa),
            )
        for rga, bolsa in alunos:
            cursor.execute(
                """
                INSERT INTO ALUNO_has_PROJETO (ALUNO_rga, PROJETO_numero_processo, bolsa)
                VALUES (%s, %s, %s)
                """,
                (rga, numero, bolsa),
            )


def buscar_para_edicao(numero):
    """Dados do PROJETO com os nomes dos campos do formulário, ou None."""
    return consultar_um(
        """
        SELECT numero_processo, titulo, data_inicio, data_termino, situacao, area,
               local, relevancia_regional, it, mpf, tipo, ocorrencia, bolsa_coordena,
               SERVIDOR_siape AS coordenador, UNIDADE_ACADEMICA_sigla AS unidade
        FROM PROJETO
        WHERE numero_processo = %s
        """,
        (numero,),
    )


def atualizar_projeto(projeto, sub_areas, palavras_chave, financiadores, ods):
    """Altera o projeto e suas tabelas multivaloradas em UMA transação."""
    numero = projeto["numero_processo"]
    with transacao() as cursor:
        _conferir_troca_de_coordenador(cursor, numero, projeto["coordenador"])
        cursor.execute(
            """
            UPDATE PROJETO
            SET titulo = %(titulo)s, data_inicio = %(data_inicio)s,
                data_termino = %(data_termino)s, situacao = %(situacao)s,
                area = %(area)s, local = %(local)s,
                relevancia_regional = %(relevancia_regional)s, it = %(it)s,
                mpf = %(mpf)s, tipo = %(tipo)s, ocorrencia = %(ocorrencia)s,
                SERVIDOR_siape = %(coordenador)s,
                UNIDADE_ACADEMICA_sigla = %(unidade)s,
                bolsa_coordena = %(bolsa_coordena)s
            WHERE numero_processo = %(numero_processo)s
            """,
            projeto,
        )
        # Apaga os valores antigos e insere os novos: mais simples do que
        # descobrir um a um o que entrou e o que saiu.
        _apagar_multivalorados(cursor, numero)
        _inserir_multivalorados(cursor, numero, sub_areas, palavras_chave, financiadores, ods)


def excluir_projeto(numero):
    """Exclui o projeto e tudo que aponta para ele, em UMA transação.

    As chaves estrangeiras são ON DELETE NO ACTION: o MySQL não deixa apagar o
    projeto enquanto houver linhas apontando para ele. Por isso os "filhos" vão
    primeiro. Alunos, servidores e ODS não são apagados, só as ligações.
    """
    with transacao() as cursor:
        cursor.execute(
            "DELETE FROM ALUNO_has_PROJETO WHERE PROJETO_numero_processo = %s", (numero,)
        )
        cursor.execute(
            "DELETE FROM SERVIDOR_has_PROJETO WHERE PROJETO_numero_processo = %s", (numero,)
        )
        _apagar_multivalorados(cursor, numero)
        cursor.execute("DELETE FROM PROJETO WHERE numero_processo = %s", (numero,))


def _conferir_troca_de_coordenador(cursor, numero, novo):
    """Impede que um colaborador do projeto vire também o coordenador."""
    # FOR UPDATE "segura" o projeto até o commit (ver vincular_colaborador).
    cursor.execute(
        "SELECT SERVIDOR_siape FROM PROJETO WHERE numero_processo = %s FOR UPDATE",
        (numero,),
    )
    atual = cursor.fetchone()
    if atual is None:
        raise RegraVioladaError("Este projeto não existe mais.")
    if atual[0] == novo:
        return
    cursor.execute(
        """
        SELECT 1 FROM SERVIDOR_has_PROJETO
        WHERE SERVIDOR_siape = %s AND PROJETO_numero_processo = %s
        FOR UPDATE
        """,
        (novo, numero),
    )
    if cursor.fetchone():
        raise RegraVioladaError(
            "O novo coordenador já é colaborador deste projeto. "
            "Desvincule-o dos colaboradores antes de torná-lo coordenador."
        )


def _apagar_multivalorados(cursor, numero):
    for comando in (
        "DELETE FROM PROJETO_SUB_AREA WHERE PROJETO_numero_processo = %s",
        "DELETE FROM PROJETO_PALAVRA_CHAVE WHERE PROJETO_numero_processo = %s",
        "DELETE FROM PROJETO_FINANCIADOR WHERE PROJETO_numero_processo = %s",
        "DELETE FROM ODS_has_PROJETO WHERE PROJETO_numero_processo = %s",
    ):
        cursor.execute(comando, (numero,))


def _inserir_multivalorados(cursor, numero, sub_areas, palavras_chave, financiadores, ods):
    """Insere uma linha por item. Usada no cadastro e na edição."""
    for sub_area in sub_areas:
        cursor.execute(
            "INSERT INTO PROJETO_SUB_AREA (sub_area, PROJETO_numero_processo) VALUES (%s, %s)",
            (sub_area, numero),
        )
    for palavra in palavras_chave:
        cursor.execute(
            "INSERT INTO PROJETO_PALAVRA_CHAVE (palavra_chave, PROJETO_numero_processo) VALUES (%s, %s)",
            (palavra, numero),
        )
    for financiador in financiadores:
        cursor.execute(
            "INSERT INTO PROJETO_FINANCIADOR (financiador, PROJETO_numero_processo) VALUES (%s, %s)",
            (financiador, numero),
        )
    for id_ods in ods:
        cursor.execute(
            "INSERT INTO ODS_has_PROJETO (ODS_id, PROJETO_numero_processo) VALUES (%s, %s)",
            (id_ods, numero),
        )
