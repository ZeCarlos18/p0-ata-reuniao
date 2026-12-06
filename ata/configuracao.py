"""Carregamento da configuração de acesso à API da Groq."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

URL_API = "https://api.groq.com/openai/v1/chat/completions"
MODELO = "openai/gpt-oss-120b"


@dataclass(frozen=True)
class Configuracao:
    # repr=False impede que a chave apareça se o objeto for exibido
    chave_api: str = field(repr=False)
    modelo: str
    url_api: str = URL_API


def carregar_configuracao():
    load_dotenv()
    return Configuracao(chave_api=os.getenv("GROQ_API_KEY"), modelo=MODELO)
