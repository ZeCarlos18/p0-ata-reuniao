"""Apresentação do resultado e das mensagens de erro no terminal."""

import sys


def exibir_ata(ata):
    print("\n===== ATA DA REUNIÃO =====\n")
    print(ata)


def exibir_erro(mensagem):
    print(f"\nErro: {mensagem}", file=sys.stderr)
