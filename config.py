"""Configurações do projeto: lê o arquivo .env e guarda os valores em uma classe."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Pasta onde este arquivo está (a raiz do projeto).
PASTA_PROJETO = Path(__file__).resolve().parent

# Lê o .env e coloca cada linha como variável de ambiente.
load_dotenv(PASTA_PROJETO / ".env")


class Config:
    # Servidor Flask
    SECRET_KEY = os.getenv("SECRET_KEY")
    # O cookie de login não é enviado em formulários vindos de outros sites.
    SESSION_COOKIE_SAMESITE = "Lax"
    HOST = os.getenv("FLASK_HOST", "127.0.0.1")
    PORTA = int(os.getenv("FLASK_PORT", "5000"))
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"

    # Banco de dados MySQL
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_NAME = os.getenv("DB_NAME", "PBD")
