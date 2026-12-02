"""Filtros do Jinja: formatam os valores do banco para exibição."""


def sim_nao(valor):
    """TINYINT do banco -> texto: 1 vira Sim e 0 vira Não."""
    return "Sim" if valor else "Não"


def data_br(valor):
    """DATE do banco -> dd/mm/aaaa."""
    return valor.strftime("%d/%m/%Y") if valor else "Não informada"


def registrar_filtros(app):
    app.add_template_filter(sim_nao)
    app.add_template_filter(data_br)
