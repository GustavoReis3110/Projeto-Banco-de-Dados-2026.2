"""Comandos SQL de PROJETO e das tabelas ligadas a ele.

As consultas da lista e do detalhe partem do notebook
PBD_N2_consultas_Emilly.ipynb.
"""

from db import consultar, consultar_um, transacao


def listar_projetos(situacao=None, unidade=None, busca=None):
    """Lista os projetos. Filtro com valor None é ignorado.

    (%s IS NULL OR campo = %s): sem filtro, a primeira parte é verdadeira e
    nada é filtrado. Por isso cada valor aparece duas vezes.
    """
    padrao = _padrao_like(busca) if busca else None
    return consultar(
        """
        SELECT p.numero_processo, p.titulo, p.situacao, p.tipo,
               s.nome AS coordenador, u.sigla AS unidade
        FROM PROJETO p
        JOIN SERVIDOR s          ON p.SERVIDOR_siape = s.siape
        JOIN UNIDADE_ACADEMICA u ON p.UNIDADE_ACADEMICA_sigla = u.sigla
        WHERE (%s IS NULL OR p.situacao = %s)
          AND (%s IS NULL OR u.sigla = %s)
          AND (%s IS NULL OR p.titulo LIKE %s)
        ORDER BY p.data_inicio DESC
        """,
        (situacao, situacao, unidade, unidade, padrao, padrao),
    )


def _padrao_like(busca):
    """Monta o padrão do LIKE; % e _ digitados valem como caracteres comuns."""
    for especial in ("\\", "%", "_"):
        busca = busca.replace(especial, "\\" + especial)
    return f"%{busca}%"


def listar_situacoes():
    """Situações que existem no banco, para o filtro da lista."""
    linhas = consultar("SELECT DISTINCT situacao FROM PROJETO ORDER BY situacao")
    return [linha["situacao"] for linha in linhas]


def buscar_projeto(numero):
    """Devolve o projeto com tudo que está ligado a ele, ou None.

    É uma consulta por seção: um único JOIN com tudo repetiria as linhas
    (3 palavras-chave x 2 alunos = 6 linhas).
    """
    projeto = consultar_um(
        """
        SELECT p.*, s.nome AS coordenador, s.siape AS coordenador_siape,
               u.nome AS unidade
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
        SELECT s.nome, s.siape, s.categoria, sp.bolsa
        FROM SERVIDOR_has_PROJETO sp
        JOIN SERVIDOR s ON s.siape = sp.SERVIDOR_siape
        WHERE sp.PROJETO_numero_processo = %s
        ORDER BY s.nome
        """,
        (numero,),
    )
    projeto["alunos"] = consultar(
        """
        SELECT a.nome, a.rga, a.cpf, ap.bolsa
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


def inserir_projeto(projeto, sub_areas, palavras_chave, financiadores, ods):
    """Grava o projeto e suas tabelas ligadas em UMA transação.

    O PROJETO vem primeiro porque as outras tabelas apontam para ele (chave
    estrangeira). Se qualquer INSERT falhar, o rollback desfaz todos.
    """
    numero = projeto["numero_processo"]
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
