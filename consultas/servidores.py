"""Comandos SQL da tabela SERVIDOR."""

from db import consultar, consultar_um, transacao
from erros import RegraVioladaError, contagem


def listar_servidores():
    """Devolve os servidores; cada um com sua lista de projetos e o papel."""
    servidores = consultar(
        """
        SELECT siape, nome, categoria, sexo, UNIDADE_ACADEMICA_sigla AS unidade
        FROM SERVIDOR
        ORDER BY nome
        """
    )
    # O vínculo está em dois lugares: coordenador fica em PROJETO e colaborador
    # em SERVIDOR_has_PROJETO. O UNION ALL junta os dois resultados.
    vinculos = consultar(
        """
        SELECT SERVIDOR_siape AS siape, numero_processo, titulo,
               'Coordenador' AS papel
        FROM PROJETO
        UNION ALL
        SELECT sp.SERVIDOR_siape, p.numero_processo, p.titulo, 'Colaborador'
        FROM SERVIDOR_has_PROJETO sp
        JOIN PROJETO p ON p.numero_processo = sp.PROJETO_numero_processo
        ORDER BY titulo
        """
    )
    for servidor in servidores:
        servidor["projetos"] = [v for v in vinculos if v["siape"] == servidor["siape"]]
    return servidores


def opcoes_servidores():
    """Pares (siape, texto) para as listas de seleção (área restrita)."""
    linhas = consultar("SELECT siape, nome FROM SERVIDOR ORDER BY nome")
    return [(s["siape"], texto_opcao(s)) for s in linhas]


def texto_opcao(servidor):
    """Como o servidor aparece nas listas de seleção."""
    return f"{servidor['nome']} (SIAPE {servidor['siape']})"


def inserir_servidor(servidor):
    with transacao() as cursor:
        cursor.execute(
            """
            INSERT INTO SERVIDOR (siape, categoria, nome, sexo, UNIDADE_ACADEMICA_sigla)
            VALUES (%(siape)s, %(categoria)s, %(nome)s, %(sexo)s, %(unidade)s)
            """,
            servidor,
        )


def buscar_servidor(siape):
    return consultar_um(
        """
        SELECT siape, nome, categoria, sexo, UNIDADE_ACADEMICA_sigla AS unidade
        FROM SERVIDOR
        WHERE siape = %s
        """,
        (siape,),
    )


def atualizar_servidor(servidor):
    with transacao() as cursor:
        cursor.execute(
            """
            UPDATE SERVIDOR
            SET nome = %(nome)s, categoria = %(categoria)s, sexo = %(sexo)s,
                UNIDADE_ACADEMICA_sigla = %(unidade)s
            WHERE siape = %(siape)s
            """,
            servidor,
        )


def excluir_servidor(siape):
    """Exclui o servidor, se não coordenar nem colaborar em projetos."""
    with transacao() as cursor:
        cursor.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM PROJETO WHERE SERVIDOR_siape = %s),
                (SELECT COUNT(*) FROM SERVIDOR_has_PROJETO WHERE SERVIDOR_siape = %s)
            """,
            (siape, siape),
        )
        coordena, colabora = cursor.fetchone()
        motivos = []
        if coordena:
            motivos.append(f"coordena {contagem(coordena, 'projeto', 'projetos')}")
        if colabora:
            motivos.append(f"colabora em {contagem(colabora, 'projeto', 'projetos')}")
        if motivos:
            raise RegraVioladaError(
                f"Não é possível excluir: este servidor {' e '.join(motivos)}."
            )
        cursor.execute("DELETE FROM SERVIDOR WHERE siape = %s", (siape,))
