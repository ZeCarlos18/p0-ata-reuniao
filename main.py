"""Gerador de atas: transforma anotações soltas de reunião em uma ata organizada."""

import os
import sys

import requests
from dotenv import load_dotenv

URL_API = "https://api.groq.com/openai/v1/chat/completions"
MODELO = "openai/gpt-oss-120b"

INSTRUCOES = """Você organiza anotações de reuniões de grupos de estudo e projetos em atas.
Use somente as informações presentes nas anotações. Nunca invente nomes, datas, prazos ou decisões.
Responda exatamente neste formato, mantendo os três títulos:

DECISÕES
- (uma decisão por linha)

TAREFAS
- (tarefa) | Responsável: (nome ou "não informado") | Prazo: (prazo ou "não informado")

PENDÊNCIAS
- (assuntos que ficaram em aberto)

Se uma seção não tiver itens, escreva "- Nenhuma" abaixo do título."""


def ler_anotacoes():
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as arquivo:
            return arquivo.read()

    print("Cole as anotações da reunião. Ao terminar, digite FIM em uma linha sozinha.")
    linhas = []
    while True:
        try:
            linha = input()
        except EOFError:
            break
        if linha.strip().upper() == "FIM":
            break
        linhas.append(linha)
    return "\n".join(linhas)


def gerar_ata(anotacoes, chave):
    resposta = requests.post(
        URL_API,
        headers={"Authorization": f"Bearer {chave}"},
        json={
            "model": MODELO,
            "messages": [
                {"role": "system", "content": INSTRUCOES},
                {"role": "user", "content": anotacoes},
            ],
            "temperature": 0.2,
            "max_completion_tokens": 2048,
            "reasoning_effort": "low",
        },
        timeout=60,
    )
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]["content"]


def main():
    load_dotenv()
    chave = os.getenv("GROQ_API_KEY")
    anotacoes = ler_anotacoes()
    ata = gerar_ata(anotacoes, chave)
    print("\n===== ATA DA REUNIÃO =====\n")
    print(ata)


if __name__ == "__main__":
    main()
