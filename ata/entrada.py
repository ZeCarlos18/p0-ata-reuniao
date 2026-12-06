"""Captura e validação das anotações de reunião (terminal ou arquivo)."""

import logging

from ata.erros import EntradaInvalida

PALAVRA_FIM = "FIM"

log = logging.getLogger(__name__)


def ler_do_terminal():
    print(f"Cole as anotações da reunião. Ao terminar, digite {PALAVRA_FIM} em uma linha sozinha.")
    linhas = []
    while True:
        try:
            # O PowerShell envia um BOM (﻿) no início do texto passado por pipe
            linha = input().lstrip("﻿")
        except EOFError:
            break
        if linha.strip().upper() == PALAVRA_FIM:
            break
        linhas.append(linha)
    return "\n".join(linhas)


def ler_do_arquivo(caminho):
    try:
        # utf-8-sig também aceita arquivos salvos com BOM pelo Bloco de Notas
        with open(caminho, encoding="utf-8-sig") as arquivo:
            return arquivo.read()
    except FileNotFoundError:
        raise EntradaInvalida(f"O arquivo '{caminho}' não foi encontrado.") from None
    except UnicodeDecodeError:
        raise EntradaInvalida(
            f"O arquivo '{caminho}' não está em UTF-8. Salve-o com a codificação UTF-8 e tente de novo."
        ) from None
    except OSError:
        raise EntradaInvalida(
            f"Não foi possível ler '{caminho}'. Confira se o caminho aponta para um arquivo de texto."
        ) from None


def validar_anotacoes(texto, limite_caracteres):
    texto = texto.strip()
    if not texto:
        raise EntradaInvalida("Nenhuma anotação foi informada. Escreva ou cole as anotações da reunião.")
    if len(texto) > limite_caracteres:
        raise EntradaInvalida(
            f"As anotações têm {len(texto)} caracteres e o limite é {limite_caracteres}. "
            "Divida o texto em partes menores."
        )
    return texto


def obter_anotacoes(argumentos, limite_caracteres):
    if len(argumentos) > 1:
        raise EntradaInvalida("Informe no máximo um arquivo. Uso: python main.py [arquivo.txt]")
    texto = validar_anotacoes(ler_do_arquivo(argumentos[0]) if argumentos else ler_do_terminal(), limite_caracteres)
    # Só o tamanho é registrado: o texto tem nomes de pessoas
    log.info("anotações recebidas | caracteres=%d | linhas=%d", len(texto), len(texto.splitlines()))
    return texto
