"""Carregamento e validação da configuração.

A chave de acesso vem do .env (segredo, não versionado). Os demais
parâmetros vêm do config.toml (versionado), para que possam ser
alterados sem mexer no código.
"""

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

from ata.erros import ErroConfiguracao, ErroCredencial

URL_API = "https://api.groq.com/openai/v1/chat/completions"
PASTA_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_CONFIG = PASTA_PROJETO / "config.toml"
ARQUIVO_ENV = PASTA_PROJETO / ".env"
CHAVE_DE_EXEMPLO = "sua_chave_aqui"
ESFORCOS_VALIDOS = ("", "low", "medium", "high")
NIVEIS_DE_LOG = ("DEBUG", "INFO", "WARNING", "ERROR")


@dataclass(frozen=True)
class Configuracao:
    # repr=False impede que a chave apareça se o objeto for exibido
    chave_api: str = field(repr=False)
    modelo: str
    temperatura: float
    max_tokens: int
    esforco_raciocinio: str
    timeout_segundos: float
    limite_caracteres: int
    arquivo_log: Path
    nivel_log: str
    url_api: str = URL_API


def carregar_configuracao(caminho=None):
    caminho = Path(caminho or ARQUIVO_CONFIG)
    chave = ler_chave()
    return Configuracao(chave_api=chave, **ler_parametros(caminho))


def ler_chave():
    # Caminho fixo: sem ele, o python-dotenv também procura .env nas pastas acima do projeto
    try:
        load_dotenv(ARQUIVO_ENV)
    except UnicodeDecodeError:
        # Acontece com .env criado no PowerShell 5.1 com ">", que grava em UTF-16
        raise ErroConfiguracao(
            "O arquivo .env não está em UTF-8. Recrie-o com 'copy .env.example .env' e preencha a chave "
            "no Bloco de Notas, ou salve-o com a codificação UTF-8."
        ) from None
    chave = os.getenv("GROQ_API_KEY", "").strip()
    if not chave or chave == CHAVE_DE_EXEMPLO:
        raise ErroCredencial(
            "A chave de acesso à Groq não foi configurada.\n"
            "Copie o arquivo .env.example para .env e preencha GROQ_API_KEY com uma chave "
            "gerada em https://console.groq.com/keys."
        )
    return chave


def ler_parametros(caminho):
    try:
        with open(caminho, "rb") as arquivo:
            dados = tomllib.load(arquivo)
    except FileNotFoundError:
        raise ErroConfiguracao(f"O arquivo de configuração '{caminho.name}' não foi encontrado.") from None
    except tomllib.TOMLDecodeError as erro:
        raise ErroConfiguracao(f"O arquivo '{caminho.name}' tem um erro de sintaxe: {erro}.") from None

    parametros = {
        "modelo": obter(dados, "modelo", "nome", str).strip(),
        "temperatura": obter(dados, "modelo", "temperatura", (int, float)),
        "max_tokens": obter(dados, "modelo", "max_tokens", int),
        "esforco_raciocinio": obter(dados, "modelo", "esforco_raciocinio", str).strip().lower(),
        "timeout_segundos": obter(dados, "execucao", "timeout_segundos", (int, float)),
        "limite_caracteres": obter(dados, "execucao", "limite_caracteres", int),
        "arquivo_log": caminho.parent / obter(dados, "log", "arquivo", str),
        "nivel_log": obter(dados, "log", "nivel", str).strip().upper(),
    }

    exigir(parametros["modelo"], "modelo.nome não pode ficar vazio")
    exigir(0 <= parametros["temperatura"] <= 2, "modelo.temperatura deve estar entre 0 e 2")
    exigir(parametros["max_tokens"] > 0, "modelo.max_tokens deve ser maior que zero")
    exigir(
        parametros["esforco_raciocinio"] in ESFORCOS_VALIDOS,
        'modelo.esforco_raciocinio deve ser "low", "medium", "high" ou ""',
    )
    exigir(parametros["timeout_segundos"] > 0, "execucao.timeout_segundos deve ser maior que zero")
    exigir(parametros["limite_caracteres"] > 0, "execucao.limite_caracteres deve ser maior que zero")
    exigir(parametros["nivel_log"] in NIVEIS_DE_LOG, "log.nivel deve ser DEBUG, INFO, WARNING ou ERROR")
    return parametros


def obter(dados, secao, chave, tipo):
    valores_secao = dados.get(secao)
    valor = valores_secao.get(chave) if isinstance(valores_secao, dict) else None
    if valor is None:
        raise ErroConfiguracao(f"Falta o parâmetro '{chave}' na seção [{secao}] do config.toml.")
    # bool é subclasse de int em Python: true/false não valem como número
    if isinstance(valor, bool) or not isinstance(valor, tipo):
        raise ErroConfiguracao(f"O parâmetro '{secao}.{chave}' do config.toml tem um valor inválido: {valor!r}.")
    return valor


def exigir(condicao, mensagem):
    if not condicao:
        raise ErroConfiguracao(f"Valor inválido no config.toml: {mensagem}.")
