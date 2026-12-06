"""Chamada à API REST da Groq."""

import requests

TEMPO_LIMITE = 60  # segundos


def chamar_modelo(corpo, config):
    resposta = requests.post(
        config.url_api,
        headers={"Authorization": f"Bearer {config.chave_api}"},
        json=corpo,
        timeout=TEMPO_LIMITE,
    )
    resposta.raise_for_status()
    return resposta.json()
