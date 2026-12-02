"""Comandos SQL da tabela SERVIDOR."""

from db import consultar, transacao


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
    """Pares (siape, texto) para a lista de coordenadores (área restrita)."""
    linhas = consultar(
        "SELECT siape, nome, UNIDADE_ACADEMICA_sigla AS unidade FROM SERVIDOR ORDER BY nome"
    )
    return [(s["siape"], f"{s['nome']} ({s['unidade']})") for s in linhas]


def inserir_servidor(servidor):
    with transacao() as cursor:
        cursor.execute(
            """
            INSERT INTO SERVIDOR (siape, categoria, nome, sexo, UNIDADE_ACADEMICA_sigla)
            VALUES (%(siape)s, %(categoria)s, %(nome)s, %(sexo)s, %(unidade)s)
            """,
            servidor,
        )
