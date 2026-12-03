"""Preparação dos testes: cria um banco SEPARADO a partir dos scripts de Banco/.

O PBD real nunca é usado: o nome do banco é trocado antes de o site ser carregado.
"""

import os
import re
from pathlib import Path

BANCO_TESTES = "pbd_testes"
# Tem que vir ANTES de importar o site: o .env não sobrescreve o que já existe.
os.environ["DB_NAME"] = BANCO_TESTES
os.environ.setdefault("SECRET_KEY", "chave-usada-somente-nos-testes")

import mysql.connector
import pytest

from app import app as aplicacao
from config import Config

PASTA_BANCO = Path(__file__).resolve().parent.parent / "Banco"
SCRIPTS = ("script_PBD_completo.sql", "02_usuario.sql", "03_ods_completo.sql")

# Filhas antes das mães, para respeitar as chaves estrangeiras.
TABELAS = (
    "ALUNO_has_PROJETO", "SERVIDOR_has_PROJETO", "ODS_has_PROJETO",
    "PROJETO_SUB_AREA", "PROJETO_PALAVRA_CHAVE", "PROJETO_FINANCIADOR",
    "PROJETO", "SERVIDOR", "ALUNO", "UNIDADE_ACADEMICA", "ODS", "USUARIO",
)


def _ler_comandos(nome):
    """Separa o script em comandos, sem nada que aponte para o PBD real."""
    texto = (PASTA_BANCO / nome).read_text(encoding="utf-8")
    texto = re.sub(r"^\s*--.*$", "", texto, flags=re.MULTILINE)
    texto = texto.replace("`PBD`.", "")  # `PBD`.`ALUNO` -> `ALUNO`
    comandos = [c.strip() for c in re.split(r";\s*$", texto, flags=re.MULTILINE)]
    comandos = [c for c in comandos if c and not re.match(r"(USE|CREATE SCHEMA)\b", c)]
    assert not any("`PBD`" in c for c in comandos), "Comando apontando para o PBD real!"
    return comandos


class Banco:
    """Acesso direto ao banco de testes, para conferir o que o site gravou."""

    def __init__(self, conexao):
        self.conexao = conexao

    def linhas(self, sql, valores=()):
        cursor = self.conexao.cursor()
        cursor.execute(sql, valores)
        resultado = cursor.fetchall()
        cursor.close()
        return resultado

    def valor(self, sql, valores=()):
        return self.linhas(sql, valores)[0][0]

    def coluna(self, sql, valores=()):
        return {linha[0] for linha in self.linhas(sql, valores)}

    def copia(self):
        """Todas as linhas de todas as tabelas (para provar que nada mudou)."""
        return {t: sorted(map(repr, self.linhas(f"SELECT * FROM {t}"))) for t in TABELAS}


@pytest.fixture(scope="session")
def conexao():
    """Cria o banco de testes no início e o apaga no fim."""
    assert BANCO_TESTES.upper() != "PBD" and Config.DB_NAME == BANCO_TESTES
    acesso = {
        "host": Config.DB_HOST, "port": Config.DB_PORT, "user": Config.DB_USER,
        "password": Config.DB_PASSWORD, "charset": "utf8mb4", "autocommit": True,
    }
    servidor = mysql.connector.connect(**acesso)
    cursor = servidor.cursor()
    # Pode ter sobrado de uma execução interrompida.
    cursor.execute(f"DROP DATABASE IF EXISTS {BANCO_TESTES}")
    cursor.execute(f"CREATE DATABASE {BANCO_TESTES} CHARACTER SET utf8")
    try:
        banco = mysql.connector.connect(database=BANCO_TESTES, **acesso)
        cursor_banco = banco.cursor()
        for script in SCRIPTS:
            for comando in _ler_comandos(script):
                cursor_banco.execute(comando)
        yield banco
        banco.close()
    finally:
        cursor.execute(f"DROP DATABASE {BANCO_TESTES}")
        servidor.close()


@pytest.fixture(scope="session")
def comandos_insert():
    return [c for s in SCRIPTS for c in _ler_comandos(s) if c.startswith("INSERT")]


@pytest.fixture
def banco(conexao, comandos_insert):
    """Banco com a carga original: cada teste começa do mesmo ponto."""
    cursor = conexao.cursor()
    cursor.execute("START TRANSACTION")
    for tabela in TABELAS:
        cursor.execute(f"DELETE FROM {tabela}")
    for comando in comandos_insert:
        cursor.execute(comando)
    cursor.execute("COMMIT")
    cursor.close()
    return Banco(conexao)


@pytest.fixture
def visitante(banco):
    """Navegador de quem não fez login."""
    return aplicacao.test_client()


@pytest.fixture
def logado(banco):
    """Navegador de quem fez login de verdade, com o usuário de demonstração."""
    cliente = aplicacao.test_client()
    resposta = cliente.post("/login", data={"login": "professor", "senha": "pbd2026"})
    assert resposta.status_code == 302
    return cliente


@pytest.fixture
def contexto(banco):
    """Permite chamar as funções de consultas/ direto, sem passar pelas páginas."""
    with aplicacao.app_context():
        yield


@pytest.fixture
def enviar(logado):
    """Envia um formulário, segue o redirecionamento e devolve o texto da página."""

    def _enviar(endereco, **dados):
        resposta = logado.post(endereco, data=dados, follow_redirects=True)
        assert resposta.status_code == 200
        return resposta.text

    return _enviar


@pytest.fixture
def dados_projeto():
    return {
        "numero_processo": "23005.001/2026-11", "titulo": "Projeto de teste",
        "tipo": "Extensão", "situacao": "Em andamento",
        "data_inicio": "2026-01-01", "data_termino": "2026-12-31",
        "area": "Computação", "coordenador": "0000001", "unidade": "FAED",
        "bolsa_coordena": "1", "it": "1",
        "sub_areas": "Banco de Dados", "palavras_chave": "sql, web, python",
        "financiadores": "CNPq, Capes", "ods": ["4", "9"],
    }
