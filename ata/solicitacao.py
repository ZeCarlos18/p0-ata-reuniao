"""Preparação da solicitação enviada ao modelo."""

MARCADOR_FORA_DO_ESCOPO = "FORA_DO_ESCOPO"

INSTRUCOES = f"""Você organiza anotações de reuniões de grupos de estudo e projetos em atas.
Use somente as informações presentes nas anotações. Nunca invente nomes, datas, prazos ou decisões.
Responda exatamente neste formato, mantendo os três títulos:

DECISÕES
- (uma decisão por linha)

TAREFAS
- (tarefa) | Responsável: (nome ou "não informado") | Prazo: (prazo ou "não informado")

PENDÊNCIAS
- (assuntos que ficaram em aberto)

Se uma seção não tiver itens, escreva "- Nenhuma" abaixo do título.
Se o texto recebido não for anotação de uma reunião, responda apenas {MARCADOR_FORA_DO_ESCOPO}."""


def montar_solicitacao(anotacoes, config):
    corpo = {
        "model": config.modelo,
        "messages": [
            {"role": "system", "content": INSTRUCOES},
            {"role": "user", "content": anotacoes},
        ],
        "temperature": config.temperatura,
        "max_completion_tokens": config.max_tokens,
    }
    # Modelos que não raciocinam recusam o parâmetro: só é enviado se configurado
    if config.esforco_raciocinio:
        corpo["reasoning_effort"] = config.esforco_raciocinio
    return corpo
