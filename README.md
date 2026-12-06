# Gerador de Atas de Reunião

Projeto P0 — Primeiro fluxo com LLM.

## Problema

> Como estudante que participa de reuniões de trabalhos em grupo e projetos, eu preciso transformar as **anotações soltas** que faço durante a reunião em uma **ata organizada com decisões, tarefas (responsável e prazo) e pendências**, porque hoje essas informações ficam espalhadas no meio do texto e tarefas acabam esquecidas ou sem dono.

- **Usuário:** eu mesmo, como a pessoa que anota as reuniões do grupo.
- **Entrada:** texto livre com as anotações da reunião, digitado ou colado no terminal.
- **Saída:** ata em texto com três seções fixas: `DECISÕES`, `TAREFAS` e `PENDÊNCIAS`.

## Por que usar um LLM

As anotações são escritas de forma informal e cada pessoa escreve de um jeito: "Ana vê isso até sexta", "ficou combinado que...", "o João ficou de mandar o slide". Identificar o que é decisão, o que é tarefa, quem é o responsável e qual é o prazo exige interpretar linguagem natural. Uma regra fixa (palavras-chave ou expressões regulares) não cobre essas variações.

## LLM utilizado

- **Provedor:** [Groq](https://console.groq.com) (camada gratuita), em substituição ao LLM institucional.
- **Modelo:** `openai/gpt-oss-120b`, com `reasoning_effort` baixo (o modelo raciocina antes de responder; o esforço baixo reduz o consumo de tokens sem perda perceptível na ata).
- **Acesso:** API REST `POST https://api.groq.com/openai/v1/chat/completions`, autenticada por chave de API.

## Instalação

Requer Python 3.12.

```bash
git clone https://github.com/ZeCarlos18/p0-ata-reuniao.git
cd p0-ata-reuniao
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Configuração

1. Crie uma conta em <https://console.groq.com> e gere uma chave em **API Keys**.
2. Na raiz do projeto, copie o arquivo de exemplo:

```bash
copy .env.example .env
```

3. Abra o `.env` e troque `sua_chave_aqui` pela sua chave.

O arquivo `.env` está no `.gitignore` e nunca deve ser versionado.

## Execução

```bash
python main.py
```

Cole as anotações e, ao terminar, digite `FIM` em uma linha sozinha.

Também é possível ler as anotações de um arquivo de texto (UTF-8), passando o caminho como argumento:

```bash
python main.py exemplos/reuniao_exemplo.txt
```
