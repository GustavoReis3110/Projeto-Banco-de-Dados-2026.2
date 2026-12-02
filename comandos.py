"""Comandos de terminal do projeto."""

import click
import mysql.connector
from mysql.connector import errorcode
from werkzeug.security import generate_password_hash

from consultas.usuarios import inserir_usuario

TAMANHO_MINIMO_SENHA = 6


def registrar_comandos(app):
    @app.cli.command("criar-admin")
    @click.option("--nome", prompt="Nome", help="Nome exibido no menu.")
    @click.option("--login", prompt="Login", help="Usado para entrar no site.")
    @click.password_option("--senha", prompt="Senha", help="Não aparece ao digitar.")
    def criar_admin(nome, login, senha):
        """Cria um usuário para a área restrita."""
        nome, login = nome.strip(), login.strip()
        if not nome or len(nome) > 150 or not login or len(login) > 50:
            raise click.ClickException("Nome (até 150) e login (até 50) são obrigatórios.")
        if len(senha) < TAMANHO_MINIMO_SENHA:
            raise click.ClickException(
                f"A senha deve ter pelo menos {TAMANHO_MINIMO_SENHA} caracteres."
            )
        try:
            inserir_usuario(nome, login, generate_password_hash(senha))
        except mysql.connector.Error as erro:
            if erro.errno == errorcode.ER_DUP_ENTRY:
                raise click.ClickException("Já existe um usuário com esse login.")
            if erro.errno == errorcode.ER_NO_SUCH_TABLE:
                raise click.ClickException("Rode antes o script Banco/02_usuario.sql.")
            raise click.ClickException(f"Erro no banco de dados: {erro}")
        click.echo(f"Usuário '{login}' criado.")
