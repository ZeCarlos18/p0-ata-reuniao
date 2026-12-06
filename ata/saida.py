"""Apresentação do resultado e das mensagens de erro no terminal."""

import sys


def preparar_terminal():
    # Um caractere que o terminal não suporta vira "?" em vez de encerrar o programa
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(errors="replace")


def informar(mensagem):
    print(mensagem, file=sys.stderr)


def exibir_ata(ata):
    print("\n===== ATA DA REUNIÃO =====\n")
    print(ata)


def exibir_erro(mensagem):
    print(f"\nErro: {mensagem}", file=sys.stderr)
