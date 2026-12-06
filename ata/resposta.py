"""Tratamento da resposta do modelo."""


def extrair_ata(dados):
    return dados["choices"][0]["message"]["content"]
