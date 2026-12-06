# Relatório de Execução — P0

Gerador de atas de reunião com LLM. Instalação, uso e testes estão no [README](README.md); este relatório registra a evolução, as decisões e as evidências.

## 1. Evolução por nível

| Nível | Tag | O que foi construído |
|---|---|---|
| Básico | `p0-basico` | Programa de um arquivo que lê as anotações (terminal ou arquivo), chama a API REST da Groq e exibe a ata. Chave no `.env`, dependências fixadas no `requirements.txt`, repositório público. |
| Intermediário | `p0-intermediario` | Código separado em módulos por responsabilidade (entrada, configuração, solicitação, cliente, resposta, saída). Bloqueio de entrada vazia; tratamento de credencial ausente e inválida, modelo inexistente, falha de conexão, timeout, limite de uso, indisponibilidade e resposta vazia, cortada ou fora do formato; detecção de texto fora do escopo. `.env.example`, 27 testes simulados, branch `desenvolvimento` integrada por pull request (#1). |
| Avançado | `p0-avancado` | Parâmetros do modelo e da execução no `config.toml`, alteráveis sem mexer no código e validados. Log de execução apenas com metadados. Verificação da versão do Python e versões documentadas. Testes ampliados para 46. Validação em ambiente limpo, que revelou uma falha corrigida (seção 4). |

No Básico, um erro de credencial encerrava o programa com o traceback do `requests` (`HTTPError: 401 Unauthorized`), o que motivou o tratamento de erros do Intermediário.

## 2. Decisões principais

| Decisão tomada | Alternativa considerada | Justificativa |
|---|---|---|
| Usar a Groq com o modelo `openai/gpt-oss-120b` | LLM institucional; `llama-3.3-70b-versatile` na Groq | A Groq tem camada gratuita e API compatível com o formato OpenAI. O `llama-3.3-70b-versatile`, escolhido primeiro, respondeu 404 (`model_not_found`) na conta gratuita; consultei a lista de modelos liberados (`GET /openai/v1/models`) e escolhi o maior modelo de texto disponível em produção. |
| Chamar a API REST diretamente com `requests` | SDK oficial da Groq | Deixa explícitos a requisição, a autenticação e os códigos HTTP, que precisam de tratamento específico (competência C03), com uma dependência a menos. |
| Saída em texto com três seções fixas, validadas pelo programa | Pedir a resposta em JSON | A ata é lida por pessoas, e o curso não garante saída estruturada nativa no LLM. Seções com títulos fixos são fáceis de validar e o programa recusa a resposta se alguma faltar. |
| Esforço de raciocínio `low` | Esforço padrão do modelo | Com a mesma entrada, o padrão gastou 621 tokens de saída e o `low` gastou 238, sem diferença perceptível na ata. Reduz consumo e o risco de a resposta ser cortada pelo limite de tokens. |
| Chave no `.env` e demais parâmetros no `config.toml` versionado | Tudo em variáveis de ambiente, ou constantes no código | Separa o segredo (fora do Git) do que pode ser público e comentado. Quem clona o projeto já recebe os parâmetros padrão e só precisa configurar a chave. |

## 3. Testes e resultados

46 testes automatizados (`python -m unittest`), todos passando, sem chamada real ao LLM. Os testes reais foram executados no PowerShell com a API da Groq.

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
|---|---|---|---|
| T01 (real) | `exemplos/reuniao_exemplo.txt` | Ata com as três seções, sem inventar dados | Ata com 3 decisões, 4 tarefas e 2 pendências; Carla com prazo "não informado" e a pergunta ao professor sem responsável, como nas anotações |
| T02 (real) | `exemplos/reuniao_sem_decisoes.txt` | "- Nenhuma" em DECISÕES e TAREFAS | Conforme esperado; as dúvidas foram para PENDÊNCIAS |
| T03 (real) | `exemplos/fora_do_escopo.txt` (receita de bolo) | Recusar como fora do escopo | Mensagem de fora do escopo, código 1 |
| T04 (real) | Digitar apenas `FIM` | Bloquear sem chamar a API | "Nenhuma anotação foi informada", código 1; o log confirma que não houve chamada |
| T05 (real) | `"FIM" \| python main.py` no PowerShell | Bloquear sem chamar a API | **Falhou** antes da correção (texto enviado ao modelo); após a correção, bloqueado (seção 4) |
| T06 (real) | Arquivo inexistente, fora do UTF-8, uma pasta e dois argumentos | Mensagem sobre o arquivo | Mensagem específica para cada caso, código 1 |
| T07 (real) | Arquivo com 15.001 caracteres | Bloquear pelo limite | "As anotações têm 15001 caracteres e o limite é 15000", código 1 |
| T08 (real) | `GROQ_API_KEY` vazia ou com `sua_chave_aqui` | Explicar como configurar, sem exibir segredo | Mensagem com o passo a passo, antes de pedir as anotações |
| T09 (real) | `GROQ_API_KEY="chave_invalida"` | Término controlado | HTTP 401 tratado: "A Groq recusou a chave de acesso"; o log registra `codigo=invalid_api_key` sem a chave |
| T10 (real) | Modelo `modelo-que-nao-existe` | Mensagem sobre o modelo | HTTP 404 tratado: pede para conferir `modelo.nome` |
| T11 (real) | `HTTPS_PROXY=http://127.0.0.1:9` (proxy inexistente) | Mensagem compreensível de falha de comunicação | "Não foi possível conectar à API da Groq. Verifique sua conexão" |
| T12 (real) | `.env` salvo em UTF-16 | Mensagem compreensível | **Falhou** na validação em ambiente limpo (traceback); após a correção, pede para recriar o arquivo em UTF-8 (seção 4) |
| T13 (simulado) | Timeout da API | Pedir para tentar novamente | Conforme esperado |
| T14 (simulado) | HTTP 429 com `retry-after: 12` | Informar quanto esperar | "Tente novamente em 12 segundos" |
| T15 (simulado) | HTTP 503 | Informar indisponibilidade | Conforme esperado |
| T16 (simulado) | Resposta vazia, nula, cortada (`length`), sem JSON, sem uma seção ou com estrutura inesperada | Recusar com mensagem | Cada caso recusado com mensagem própria |
| T17 (simulado) | `config.toml` ausente, com erro de sintaxe, parâmetro faltando, tipo errado ou fora da faixa | Indicar o problema | Mensagem cita o parâmetro com problema |
| T18 (simulado e real) | Conteúdo do log após sucesso e após erro 401 | Só metadados; sem chave, anotações ou ata | Teste automatizado passou; nas execuções reais, a busca por nomes das anotações e pela chave no log não encontrou ocorrências |

### Validação em ambiente limpo

Feita em 06/12/2026, seguindo apenas o README: clone do GitHub em uma pasta nova, ambiente virtual novo com Python 3.12.10, `pip install -r requirements.txt`, `copy .env.example .env` e preenchimento da chave. Resultados:

- Sem `.env` e com o `.env` ainda com o valor de exemplo, o programa explicou como configurar a chave.
- Os testes automatizados passaram sem chave configurada.
- As execuções reais (T01, T03 e T04) funcionaram como no ambiente de desenvolvimento.
- **Problema encontrado:** o `.env` gravado em UTF-16 encerrava o programa com traceback (T12). Corrigido no commit `9941bda` e validado de novo com um clone novo, desta vez sem erros.
- **Problema de documentação:** o log, gravado em UTF-8, aparecia com acentos quebrados no `Get-Content` do PowerShell 5.1. O README passou a indicar `Get-Content logs\execucoes.log -Encoding UTF8`.

## 4. Falhas e limitações

### Falhas encontradas e corrigidas

| O que aconteceu | Como foi identificado | Como foi tratado |
|---|---|---|
| O modelo `llama-3.3-70b-versatile` respondia HTTP 404 | Primeira execução real com a chave; a mensagem da API indicava `model_not_found`. Listei os modelos liberados para a conta pela própria API | Troca para `openai/gpt-oss-120b` e, no Intermediário, mensagem específica para o erro 404 |
| A resposta do modelo trazia espaços e hífens tipográficos (` `, `‑`) e o `print` quebrava com `UnicodeEncodeError` quando a saída era redirecionada | Teste com a saída redirecionada para arquivo | Os caracteres são normalizados e a saída troca por `?` o que o terminal não suporta |
| No PowerShell, `"FIM" \| python main.py` enviava o texto ao modelo em vez de bloquear a entrada vazia | Teste real (T05): a resposta veio como "fora do escopo". Ao inspecionar a entrada, a linha chegava como `﻿FIM` | O PowerShell insere um BOM no texto enviado por pipe. O BOM é removido de cada linha lida, com teste automatizado |
| `.env` em UTF-16 encerrava o programa com traceback | Validação em ambiente limpo (T12) | Mensagem explicando como recriar o arquivo; o `.env` passou a ser lido só da pasta do projeto |

### Limitações que permanecem

- **O modelo pode reformular ou enfeitar tarefas.** Na execução real, "Carla fica com o banco" virou "Definir e implementar o banco de dados". Foi observado comparando a ata com as anotações. Permanece porque as instruções já proíbem inventar informações e a validação do programa confere a estrutura da ata, não o significado de cada item. Por isso a ata é uma sugestão para revisão humana.
- **Itens podem se repetir entre seções**, como um prazo não informado em TAREFAS que reaparece em PENDÊNCIAS. Não prejudica o uso, mas deixa a ata mais longa.
- **Timeout, limite de uso (429) e indisponibilidade (5xx) só foram testados de forma simulada**, porque não é possível provocá-los de forma confiável na API real.

## 5. Uso de IA no desenvolvimento

| Ferramenta | Tarefa delegada | Resultado aproveitado | Correções ou alterações | Forma de verificação |
|---|---|---|---|---|
| Claude Code (modelo Claude Opus 5.5) | Sugerir problemas que atendessem ao enunciado | Lista de quatro ideias, com a análise de quando o LLM se justifica | Escolhi a ideia da ata e defini que o usuário seria eu mesmo | Comparação com os critérios do enunciado |
| Claude Code | Consultar a documentação da Groq e escrever o código de cada nível | Código dos módulos, prompt, tratamento de erros, `config.toml` e log | O modelo sugerido inicialmente não estava liberado na conta gratuita e foi trocado; o README indicava `python main.py < arquivo.txt`, que não funciona no PowerShell, e passou a usar o caminho como argumento; a mensagem para uma pasta no lugar de arquivo, que saía em inglês, foi reescrita | Execuções reais no meu terminal e leitura do código de cada módulo |
| Claude Code | Escrever os testes automatizados | 46 testes com `unittest` e `unittest.mock` | Testes acrescentados para as falhas encontradas nos testes reais (BOM do PowerShell, `.env` em UTF-16) | Execução da suíte e conferência de que cada cenário real tem resultado igual ao documentado |
| Claude Code | Executar comandos de Git (commits, branches, pull request) e validar em ambiente limpo | Histórico incremental e validação documentada | O merge do pull request foi feito por mim | Revisão do pull request e do histórico no GitHub |
| Claude Code | Rascunhar o README e este relatório | Estrutura e tabelas preenchidas com os resultados reais | Revisão do texto; a reflexão final é minha | Conferência de cada resultado com as execuções e os testes |

## 6. Reflexão final

> ✍️ **A escrever por José Carlos, com suas palavras:**
>
> - **Principal aprendizado:**
> - **Competência mais desenvolvida** (C01, C02, C03 ou C04) **e por quê:**
> - **Aspecto que ainda precisa ser aprimorado:**
