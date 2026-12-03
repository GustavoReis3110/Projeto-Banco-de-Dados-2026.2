"""Conferência dos dados digitados nos formulários, antes de ir ao banco."""

import re
import unicodedata
from datetime import date

from flask import flash


class Validador:
    """Lê os campos de um formulário e junta as mensagens de erro em "erros"."""

    def __init__(self, formulario):
        self.formulario = formulario
        self.erros = []

    def mostrar_erros(self):
        """Envia as mensagens de erro para a tela."""
        for mensagem in self.erros:
            flash(mensagem, "danger")

    def texto(self, campo, rotulo, maximo, obrigatorio=True):
        """Lê um texto, sem espaços nas pontas, conferindo o tamanho."""
        valor = self.formulario.get(campo, "").strip()
        if not valor and obrigatorio:
            self.erros.append(f"O campo {rotulo} é obrigatório.")
        self._conferir_texto(valor, rotulo, maximo)
        return valor

    def codigo(self, campo, rotulo, maximo):
        """Lê um código que vai no endereço da página: só caracteres simples."""
        valor = self.texto(campo, rotulo, maximo)
        if valor and not re.fullmatch(r"[A-Za-z0-9]+([./-][A-Za-z0-9]+)*", valor):
            self.erros.append(
                f"{rotulo}: use letras sem acento e números, separados por ponto, hífen ou barra."
            )
        return valor

    def digitos(self, campo, rotulo, quantidade):
        """Lê um código que deve ter exatamente a quantidade de dígitos."""
        valor = self.formulario.get(campo, "").strip()
        # Aceita pontuação, como em 900.000.000-01.
        valor = re.sub(r"[.\-\s]", "", valor)
        if not re.fullmatch(rf"[0-9]{{{quantidade}}}", valor):
            self.erros.append(f"O campo {rotulo} deve ter {quantidade} dígitos.")
        return valor

    def escolha(self, campo, rotulo, opcoes):
        """Lê uma lista de seleção; só aceita valores que estão na lista."""
        valor = self.formulario.get(campo, "")
        if valor not in [opcao[0] for opcao in opcoes]:
            self.erros.append(f"Escolha uma opção válida em {rotulo}.")
        return valor

    def data(self, campo, rotulo, obrigatorio=True):
        valor = self.formulario.get(campo, "").strip()
        if not valor:
            if obrigatorio:
                self.erros.append(f"O campo {rotulo} é obrigatório.")
            return None
        try:
            data_lida = date.fromisoformat(valor)
        except ValueError:
            data_lida = None
        if data_lida is None or data_lida.year < 1900:
            self.erros.append(f"O campo {rotulo} tem uma data inválida.")
            return None
        return data_lida

    def marcado(self, campo):
        """Checkbox -> 1 (marcado) ou 0 (desmarcado), como no TINYINT do banco."""
        return 1 if campo in self.formulario else 0

    def lista(self, campo, rotulo, maximo):
        """Separa um texto por vírgulas, sem itens vazios nem repetidos."""
        itens = {}
        for item in self.formulario.get(campo, "").split(","):
            item = item.strip()
            if item:
                self._conferir_texto(item, rotulo, maximo)
                # O MySQL considera "Saude" e "saúde" iguais; aqui também.
                itens.setdefault(_sem_acento(item), item)
        return list(itens.values())

    def _conferir_texto(self, valor, rotulo, maximo):
        if len(valor) > maximo:
            self.erros.append(f"{rotulo}: use no máximo {maximo} caracteres.")
        # As tabelas usam utf8 de 3 bytes, que não guarda emojis.
        if any(ord(letra) > 0xFFFF for letra in valor):
            self.erros.append(f"{rotulo}: emojis e símbolos especiais não são aceitos.")


def trocar_emojis(texto):
    """Troca emojis por um caractere que o utf8 de 3 bytes do banco aceita."""
    return "".join("�" if ord(letra) > 0xFFFF else letra for letra in texto)


def _sem_acento(texto):
    separado = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(letra for letra in separado if not unicodedata.combining(letra))
