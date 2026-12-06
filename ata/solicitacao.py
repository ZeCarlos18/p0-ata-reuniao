"""Preparação da solicitação enviada ao modelo."""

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


def montar_solicitacao(anotacoes, modelo):
    return {
        "model": modelo,
        "messages": [
            {"role": "system", "content": INSTRUCOES},
            {"role": "user", "content": anotacoes},
        ],
        "temperature": 0.2,
        "max_completion_tokens": 2048,
        "reasoning_effort": "low",
    }
