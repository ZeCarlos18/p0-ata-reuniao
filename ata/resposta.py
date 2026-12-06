"""Tratamento da resposta do modelo: extração, limpeza e validação do formato da ata."""

import logging

from ata.erros import EntradaInvalida, RespostaInvalida
from ata.solicitacao import MARCADOR_FORA_DO_ESCOPO

SECOES = ("DECISÕES", "TAREFAS", "PENDÊNCIAS")

# Espaços e hífens tipográficos que o modelo às vezes usa e que alguns terminais não exibem
SUBSTITUICOES = str.maketrans({" ": " ", " ": " ", "‑": "-"})

log = logging.getLogger(__name__)


def extrair_ata(dados):
    try:
        escolha = dados["choices"][0]
        texto = escolha["message"]["content"]
        motivo_fim = escolha.get("finish_reason")
    except (KeyError, IndexError, TypeError, AttributeError):
        raise RespostaInvalida("A resposta da Groq veio em um formato inesperado.") from None

    log.info(
        "resposta recebida | motivo_fim=%s | caracteres=%d", motivo_fim, len(texto) if isinstance(texto, str) else 0
    )
    if motivo_fim == "length":
        raise RespostaInvalida(
            "A resposta foi interrompida por atingir o limite de tokens. Tente com anotações menores."
        )
    if not isinstance(texto, str) or not texto.strip():
        raise RespostaInvalida("O modelo devolveu uma resposta vazia. Tente novamente.")

    texto = texto.translate(SUBSTITUICOES).strip()
    if MARCADOR_FORA_DO_ESCOPO in texto:
        raise EntradaInvalida(
            "O texto informado não parece ser anotação de reunião. "
            "Informe anotações com o que foi discutido, decidido ou combinado."
        )
    validar_secoes(texto)
    return texto


def validar_secoes(texto):
    # Aceita títulos com marcação Markdown, como "## DECISÕES" ou "**TAREFAS**"
    titulos = {linha.strip().strip("#*: ").upper() for linha in texto.splitlines()}
    faltando = [secao for secao in SECOES if secao not in titulos]
    if faltando:
        raise RespostaInvalida(
            f"A resposta do modelo não veio no formato de ata esperado (faltou: {', '.join(faltando)}). "
            "Tente novamente."
        )
