"""Valores fixos das listas de seleção dos formulários (valor, texto)."""

SEXOS = [("F", "Feminino"), ("M", "Masculino")]
CATEGORIAS = [(c, c) for c in ("Docente", "Técnico-Administrativo")]
TIPOS = [(t, t) for t in ("Pesquisa", "Extensão")]
SITUACOES = [(s, s) for s in ("Em andamento", "Deve relatório", "Concluído")]

SIM_NAO = [("1", "Sim"), ("0", "Não")]

# Modos da busca pública. As chaves são as mesmas de consultas/projetos.py.
MODOS_BUSCA = [
    ("titulo", "Título"),
    ("numero", "Número do processo"),
    ("servidor", "Servidor (coordenador ou colaborador)"),
    ("aluno", "Aluno participante"),
]
