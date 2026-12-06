"""Carregamento e validação da configuração de acesso à API da Groq."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

from ata.erros import ErroCredencial

URL_API = "https://api.groq.com/openai/v1/chat/completions"
MODELO_PADRAO = "openai/gpt-oss-120b"
CHAVE_DE_EXEMPLO = "sua_chave_aqui"


@dataclass(frozen=True)
class Configuracao:
    # repr=False impede que a chave apareça se o objeto for exibido
    chave_api: str = field(repr=False)
    modelo: str
    url_api: str = URL_API


def carregar_configuracao():
    load_dotenv()
    chave = os.getenv("GROQ_API_KEY", "").strip()
    if not chave or chave == CHAVE_DE_EXEMPLO:
        raise ErroCredencial(
            "A chave de acesso à Groq não foi configurada.\n"
            "Copie o arquivo .env.example para .env e preencha GROQ_API_KEY com uma chave "
            "gerada em https://console.groq.com/keys."
        )
    modelo = os.getenv("GROQ_MODEL", "").strip() or MODELO_PADRAO
    return Configuracao(chave_api=chave, modelo=modelo)
