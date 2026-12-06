"""Registro (log) das execuções em arquivo.

Registra apenas metadados úteis para investigar o comportamento: modelo,
parâmetros, tamanho da entrada, status HTTP, tempo e tokens consumidos.
Nunca registra a chave de acesso, o texto das anotações nem a ata gerada,
porque as anotações contêm nomes de pessoas.
"""

import logging

FORMATO = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

_registrador = logging.getLogger("ata")
# Sem isso, avisos emitidos antes de configurar o arquivo apareceriam no terminal
_registrador.addHandler(logging.NullHandler())
_registrador.propagate = False


def configurar(arquivo, nivel):
    """Direciona o log para o arquivo. Devolve False se não for possível gravá-lo."""
    encerrar()
    try:
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        manipulador = logging.FileHandler(arquivo, encoding="utf-8")
    except OSError:
        return False
    manipulador.setFormatter(logging.Formatter(FORMATO))
    _registrador.addHandler(manipulador)
    _registrador.setLevel(nivel)
    return True


def encerrar():
    for manipulador in list(_registrador.handlers):
        if isinstance(manipulador, logging.FileHandler):
            _registrador.removeHandler(manipulador)
            manipulador.close()
