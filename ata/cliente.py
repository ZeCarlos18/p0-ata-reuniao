"""Chamada à API REST da Groq e tradução das falhas em mensagens compreensíveis."""

import logging
import time

import requests

from ata.erros import (
    EntradaInvalida,
    ErroComunicacao,
    ErroConfiguracao,
    ErroCredencial,
    RespostaInvalida,
    ServicoIndisponivel,
)

log = logging.getLogger(__name__)


def chamar_modelo(corpo, config):
    log.info(
        "chamada à API | modelo=%s | temperatura=%s | max_tokens=%s | esforco=%s | timeout=%ss",
        corpo.get("model"),
        corpo.get("temperature"),
        corpo.get("max_completion_tokens"),
        corpo.get("reasoning_effort", "-"),
        config.timeout_segundos,
    )
    inicio = time.monotonic()
    try:
        resposta = requests.post(
            config.url_api,
            headers={"Authorization": f"Bearer {config.chave_api}"},
            json=corpo,
            timeout=config.timeout_segundos,
        )
    # Timeout vem antes porque o timeout de conexão também é um ConnectionError
    except requests.Timeout:
        log.warning("falha na chamada | tipo=timeout | duracao=%.2fs", time.monotonic() - inicio)
        raise ErroComunicacao(
            f"A Groq não respondeu em {config.timeout_segundos:g} segundos. Tente novamente em instantes."
        ) from None
    except requests.ConnectionError:
        log.warning("falha na chamada | tipo=conexao | duracao=%.2fs", time.monotonic() - inicio)
        raise ErroComunicacao(
            "Não foi possível conectar à API da Groq. Verifique sua conexão com a internet e tente novamente."
        ) from None

    log.info("resposta HTTP | status=%d | duracao=%.2fs", resposta.status_code, time.monotonic() - inicio)
    if not resposta.ok:
        tratar_erro_http(resposta, config)

    try:
        dados = resposta.json()
    except ValueError:
        raise RespostaInvalida("A Groq enviou uma resposta que não está no formato JSON esperado.") from None
    registrar_consumo(dados)
    return dados


def registrar_consumo(dados):
    uso = dados.get("usage") if isinstance(dados, dict) else None
    if isinstance(uso, dict):
        log.info(
            "consumo | tokens_entrada=%s | tokens_saida=%s | tokens_total=%s",
            uso.get("prompt_tokens"),
            uso.get("completion_tokens"),
            uso.get("total_tokens"),
        )


def detalhes_da_api(resposta):
    try:
        erro = resposta.json()["error"]
        return erro.get("message", ""), erro.get("code", "")
    except (ValueError, KeyError, TypeError, AttributeError):
        return "", ""


def tratar_erro_http(resposta, config):
    status = resposta.status_code
    mensagem, codigo = detalhes_da_api(resposta)
    log.warning("erro HTTP | status=%d | codigo=%s", status, codigo or "-")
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
            "Confira o valor de modelo.nome no config.toml."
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
    raise ErroComunicacao(f"A Groq recusou a solicitação (erro {status})." + (f" Detalhe: {mensagem}" if mensagem else ""))
