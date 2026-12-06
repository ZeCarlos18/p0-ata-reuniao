# Gerador de Atas de Reunião

Projeto P0 — Primeiro fluxo com LLM.

Aplicação Python de terminal que recebe anotações soltas de uma reunião e usa um LLM para devolver uma ata organizada em decisões, tarefas e pendências.

## Problema

> Como estudante que participa de reuniões de trabalhos em grupo e projetos, eu preciso transformar as **anotações soltas** que faço durante a reunião em uma **ata organizada com decisões, tarefas (responsável e prazo) e pendências**, porque hoje essas informações ficam espalhadas no meio do texto e tarefas acabam esquecidas ou sem dono.

- **Usuário:** eu mesmo, como a pessoa que anota as reuniões do grupo.
- **Entrada:** texto livre com as anotações da reunião, digitado ou colado no terminal, ou lido de um arquivo `.txt`.
- **Saída:** ata em texto com três seções fixas: `DECISÕES`, `TAREFAS` e `PENDÊNCIAS`.

## Por que usar um LLM

As anotações são escritas de forma informal e cada pessoa escreve de um jeito: "Ana vê isso até sexta", "ficou combinado que...", "o João ficou de mandar o slide". Identificar o que é decisão, o que é tarefa, quem é o responsável e qual é o prazo exige interpretar linguagem natural. Uma regra fixa (palavras-chave ou expressões regulares) não cobre essas variações.

## Como funciona

1. Carrega a configuração de acesso (chave e modelo) do arquivo `.env`.
2. Lê as anotações do terminal ou de um arquivo e bloqueia texto vazio ou grande demais.
3. Monta a solicitação: instruções fixas (formato da ata, proibição de inventar informações) + anotações.
4. Envia a solicitação à API REST da Groq.
5. Valida a resposta: precisa ter as três seções; texto que não é de reunião é recusado.
6. Exibe a ata ou uma mensagem de erro compreensível.

Cada etapa fica em um módulo separado:

```
p0-ata-reuniao/
├── main.py              # orquestra as etapas e trata os erros previstos
├── ata/
│   ├── configuracao.py  # leitura e validação do .env
│   ├── entrada.py       # captura e validação das anotações
│   ├── solicitacao.py   # instruções do prompt e corpo da requisição
│   ├── cliente.py       # chamada HTTP à Groq e tratamento das falhas
│   ├── resposta.py      # extração e validação da ata
│   ├── saida.py         # mensagens no terminal
│   └── erros.py         # erros previstos da aplicação
├── tests/               # testes automatizados (sem chamada real ao LLM)
├── exemplos/            # anotações fictícias para testar
├── requirements.txt
└── .env.example
```

## Limites do projeto

- Uma reunião por execução, com até 15.000 caracteres de anotações.
- Somente texto; sem interface gráfica, banco de dados ou histórico de atas.
- A ata é uma sugestão para revisão humana: o modelo pode errar (veja [Limitações conhecidas](#limitações-conhecidas)).

## LLM utilizado

- **Provedor:** [Groq](https://console.groq.com) (camada gratuita), em substituição ao LLM institucional.
- **Modelo:** `openai/gpt-oss-120b`, com `reasoning_effort` baixo (o modelo raciocina antes de responder; o esforço baixo reduz o consumo de tokens sem perda perceptível na ata).
- **Acesso:** API REST `POST https://api.groq.com/openai/v1/chat/completions`, autenticada por chave de API no cabeçalho `Authorization: Bearer`.

## Instalação

Requer Python 3.12 e Git.

```bash
git clone https://github.com/ZeCarlos18/p0-ata-reuniao.git
cd p0-ata-reuniao
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Os comandos acima são para o Windows. No Linux ou macOS, ative o ambiente com `source .venv/bin/activate`.

## Configuração

1. Crie uma conta em <https://console.groq.com> e gere uma chave em **API Keys**.
2. Na raiz do projeto, copie o arquivo de exemplo:

```bash
copy .env.example .env
```

3. Abra o `.env` e troque `sua_chave_aqui` pela sua chave.

| Variável | Obrigatória | Descrição |
|---|---|---|
| `GROQ_API_KEY` | sim | Chave de acesso à API da Groq |
| `GROQ_MODEL` | não | Modelo da Groq; se vazia, usa `openai/gpt-oss-120b` |

O arquivo `.env` está no `.gitignore` e nunca deve ser versionado. Variáveis definidas no terminal têm prioridade sobre o `.env`.

## Execução

```bash
python main.py
```

Cole as anotações e, ao terminar, digite `FIM` em uma linha sozinha.

Também é possível ler as anotações de um arquivo de texto (UTF-8), passando o caminho como argumento:

```bash
python main.py exemplos/reuniao_exemplo.txt
```

## Exemplos de entrada e saída

**Entrada** ([exemplos/reuniao_exemplo.txt](exemplos/reuniao_exemplo.txt), dados fictícios):

```
reunião do grupo do trabalho de eng. de software - 02/12
presentes: Ana, Bruno, Carla, eu

- professor mudou a entrega da parte 2 pra dia 15/12
- ficou combinado que vamos usar Flask e não Django, Bruno já conhece
- Ana vai montar o diagrama de casos de uso até sexta
- Carla fica com o banco, mas não falou quando termina
- eu fico de revisar o documento de requisitos
- ninguém sabe ainda se precisa de testes automatizados, perguntar pro prof
- próxima reunião quarta depois da aula
```

**Saída** (execução real):

```
===== ATA DA REUNIÃO =====

DECISÕES
- O professor mudou a entrega da parte 2 para 15/12.
- O grupo decidiu usar Flask em vez de Django.
- Próxima reunião será na quarta-feira após a aula.

TAREFAS
- Montar o diagrama de casos de uso | Responsável: Ana | Prazo: sexta-feira
- Definir e implementar o banco de dados | Responsável: Carla | Prazo: não informado
- Revisar o documento de requisitos | Responsável: eu | Prazo: não informado
- Perguntar ao professor se são necessários testes automatizados | Responsável: não informado | Prazo: não informado

PENDÊNCIAS
- Data de conclusão do banco de dados.
- Definição de responsabilidade para perguntar ao professor sobre testes automatizados.
```

**Texto fora do escopo** ([exemplos/fora_do_escopo.txt](exemplos/fora_do_escopo.txt), uma receita):

```
Erro: O texto informado não parece ser anotação de reunião. Informe anotações com o que foi discutido, decidido ou combinado.
```

**Chave ausente:**

```
Erro: A chave de acesso à Groq não foi configurada.
Copie o arquivo .env.example para .env e preencha GROQ_API_KEY com uma chave gerada em https://console.groq.com/keys.
```

## Erros tratados

Todo erro previsto encerra o programa com uma mensagem explicativa e código de saída `1`, sem exibir traceback nem a chave de acesso.

| Situação | O que o programa faz |
|---|---|
| Anotações vazias | Bloqueia o envio e pede as anotações |
| Arquivo inexistente, ilegível ou fora do UTF-8 | Explica o problema com o arquivo |
| Anotações acima de 15.000 caracteres | Pede para dividir o texto |
| Chave ausente ou com o valor de exemplo | Explica como configurar o `.env` |
| Chave recusada (HTTP 401/403) | Pede para conferir ou gerar outra chave |
| Modelo inexistente ou sem acesso (HTTP 404) | Pede para conferir `GROQ_MODEL` |
| Falha de conexão | Pede para verificar a internet |
| Timeout (60 s) | Pede para tentar novamente |
| Limite de uso atingido (HTTP 429) | Informa quanto tempo esperar |
| Serviço indisponível (HTTP 5xx) | Pede para tentar mais tarde |
| Resposta vazia, cortada, sem JSON ou sem as três seções | Informa que a resposta veio fora do formato |
| Texto que não é de reunião | Informa que o texto está fora do escopo |

## Testes

### Testes automatizados (simulados)

Rodam sem chave e sem acessar a Groq: a chamada HTTP é substituída por respostas simuladas com `unittest.mock`.

```bash
python -m unittest -v
```

| Arquivo | O que verifica |
|---|---|
| `tests/test_entrada.py` | Leitura até `FIM`, BOM do PowerShell, entrada vazia e limite de tamanho |
| `tests/test_cliente.py` | Timeout, falha de conexão, HTTP 401/404/429/503/400, resposta sem JSON e que a chave não aparece nas mensagens |
| `tests/test_resposta.py` | Ata válida, títulos em Markdown, resposta vazia, cortada, sem seções, formato inesperado e fora do escopo |

### Testes reais (com a API da Groq)

Reproduzidos manualmente no PowerShell, com a chave configurada no `.env`:

| Cenário | Como reproduzir |
|---|---|
| Entrada válida | `python main.py exemplos/reuniao_exemplo.txt` |
| Reunião sem decisões | `python main.py exemplos/reuniao_sem_decisoes.txt` |
| Texto fora do escopo | `python main.py exemplos/fora_do_escopo.txt` |
| Entrada vazia | `python main.py` e digitar apenas `FIM` |
| Chave ausente | `$env:GROQ_API_KEY=" "` e depois `python main.py exemplos/reuniao_exemplo.txt` |
| Chave inválida | `$env:GROQ_API_KEY="chave_invalida"` e depois `python main.py exemplos/reuniao_exemplo.txt` |
| Modelo inexistente | `$env:GROQ_MODEL="modelo-que-nao-existe"` e depois `python main.py exemplos/reuniao_exemplo.txt` |
| Falha de comunicação | `$env:HTTPS_PROXY="http://127.0.0.1:9"` (proxy inexistente) ou desligar a internet, e depois `python main.py exemplos/reuniao_exemplo.txt` |

Para desfazer as variáveis de teste:

```bash
Remove-Item Env:GROQ_API_KEY, Env:GROQ_MODEL, Env:HTTPS_PROXY -ErrorAction SilentlyContinue
```

Timeout, limite de uso (429), serviço indisponível (5xx) e respostas malformadas não podem ser provocados de forma confiável na API real; por isso são cobertos apenas pelos testes simulados.

## Limitações conhecidas

- **O modelo pode reformular ou enfeitar tarefas.** Exemplo: "Carla fica com o banco" virou "Definir e implementar o banco de dados". A ata deve ser revisada antes de ser compartilhada.
- **Itens podem se repetir entre seções**, por exemplo um prazo não informado em TAREFAS que também aparece em PENDÊNCIAS.
- **A validação confere a estrutura, não o conteúdo:** o programa garante que as três seções existem, mas não consegue verificar se cada item corresponde fielmente às anotações.
- **O modelo `llama-3.3-70b-versatile` não está disponível na conta gratuita da Groq** (a API responde 404); por isso o padrão é `openai/gpt-oss-120b`.
- **A camada gratuita da Groq tem limites de uso** por minuto e por dia; ao atingi-los, o programa pede para esperar.
