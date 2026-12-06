"""Dados compartilhados pelos testes."""

from dataclasses import replace
from pathlib import Path

from ata.configuracao import Configuracao

CHAVE_FALSA = "chave-falsa-de-teste"

CONFIG_PADRAO = Configuracao(
    chave_api=CHAVE_FALSA,
    modelo="modelo-de-teste",
    temperatura=0.2,
    max_tokens=2048,
    esforco_raciocinio="low",
    timeout_segundos=60,
    limite_caracteres=15000,
    arquivo_log=Path("logs/teste.log"),
    nivel_log="INFO",
)


def config_de_teste(**alteracoes):
    return replace(CONFIG_PADRAO, **alteracoes)
