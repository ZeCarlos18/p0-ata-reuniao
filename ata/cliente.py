"""Chamada à API REST da Groq e tradução das falhas em mensagens compreensíveis."""

import requests

from ata.erros import (
    EntradaInvalida,
    ErroComunicacao,
    ErroConfiguracao,
    ErroCredencial,
    RespostaInvalida,
    ServicoIndisponivel,
)

TEMPO_LIMITE = 60  # segundos


def chamar_modelo(corpo, config):
    try:
        resposta = requests.post(
            config.url_api,
            headers={"Authorization": f"Bearer {config.chave_api}"},
            json=corpo,
            timeout=TEMPO_LIMITE,
        )
    # Timeout vem antes porque o timeout de conexão também é um ConnectionError
    except requests.Timeout:
        raise ErroComunicacao(
            f"A Groq não respondeu em {TEMPO_LIMITE} segundos. Tente novamente em instantes."
        ) from None
    except requests.ConnectionError:
        raise ErroComunicacao(
            "Não foi possível conectar à API da Groq. Verifique sua conexão com a internet e tente novamente."
        ) from None

    if not resposta.ok:
        tratar_erro_http(resposta, config)

    try:
        return resposta.json()
    except ValueError:
        raise RespostaInvalida("A Groq enviou uma resposta que não está no formato JSON esperado.") from None


def mensagem_da_api(resposta):
    try:
        return resposta.json()["error"]["message"]
    except (ValueError, KeyError, TypeError):
        return ""


def tratar_erro_http(resposta, config):
    status = resposta.status_code
    if status == 401:
        raise ErroCredencial(
            "A Groq recusou a chave de acesso (GROQ_API_KEY). Confira se ela foi copiada corretamente "
            "ou gere uma nova em https://console.groq.com/keys."
        )
    if status == 403:
        raise ErroCredencial("A chave de acesso não tem permissão para usar este recurso da Groq.")
    if status == 404:
        raise ErroConfiguracao(
            f"O modelo '{config.modelo}' não existe ou não está liberado para a sua conta. "
            "Confira o valor de GROQ_MODEL no arquivo .env."
        )
    if status == 413:
        raise EntradaInvalida("As anotações são grandes demais para uma única solicitação. Divida o texto em partes menores.")
    if status == 429:
        espera = resposta.headers.get("retry-after")
        quando = f"em {espera} segundos" if espera else "em alguns instantes"
        raise ServicoIndisponivel(f"O limite de uso da conta gratuita da Groq foi atingido. Tente novamente {quando}.")
    if status >= 500:
        raise ServicoIndisponivel(
            f"O serviço da Groq está indisponível no momento (erro {status}). Tente novamente mais tarde."
        )
    detalhe = mensagem_da_api(resposta)
    raise ErroComunicacao(f"A Groq recusou a solicitação (erro {status})." + (f" Detalhe: {detalhe}" if detalhe else ""))
