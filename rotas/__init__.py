"""Reúne os Blueprints (um por módulo) e os registra no Flask."""

from rotas.alunos import alunos_bp
from rotas.inicio import inicio_bp
from rotas.login import login_bp
from rotas.projetos import projetos_bp
from rotas.servidores import servidores_bp
from rotas.unidades import unidades_bp
from rotas.vinculos import vinculos_bp


def registrar_rotas(app):
    """Liga cada módulo ao seu endereço no site."""
    app.register_blueprint(inicio_bp)
    app.register_blueprint(login_bp)
    app.register_blueprint(projetos_bp, url_prefix="/projetos")
    app.register_blueprint(alunos_bp, url_prefix="/alunos")
    app.register_blueprint(servidores_bp, url_prefix="/servidores")
    app.register_blueprint(unidades_bp, url_prefix="/unidades")
    app.register_blueprint(vinculos_bp, url_prefix="/vinculos")
