"""Erros previstos da aplicação.

A mensagem de cada erro é escrita para o usuário e é exibida no lugar do
traceback. Ela nunca deve conter a chave de acesso.
"""


class ErroAplicacao(Exception):
    """Base de todos os erros previstos."""


class EntradaInvalida(ErroAplicacao):
    """Anotações vazias, grandes demais ou arquivo ilegível."""


class ErroConfiguracao(ErroAplicacao):
    """Configuração de acesso ao modelo inválida (ex.: modelo inexistente)."""


class ErroCredencial(ErroAplicacao):
    """Chave de acesso ausente ou recusada."""


class ErroComunicacao(ErroAplicacao):
    """Falha de rede, timeout ou solicitação recusada pela API."""


class ServicoIndisponivel(ErroAplicacao):
    """A API está fora do ar ou o limite de uso foi atingido."""


class RespostaInvalida(ErroAplicacao):
    """Resposta vazia, cortada ou fora do formato de ata esperado."""
