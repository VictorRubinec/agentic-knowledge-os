# Agentic Knowledge OS

> Sistema operacional de conhecimento, pesquisa e engenharia documental para agentes de IA autônomos.

Transforma um repositório Git em uma base de conhecimento viva: documentos gerados a partir de specs, memória de longo prazo, grafo navegável de assuntos, servidor MCP, automações e portões de qualidade. Esta é a **versão base**: contém apenas o núcleo reutilizável, sem dados de clientes ou projetos privados.

---

## Capacidades

| Área               | O que entrega                                                                                                | Onde está                                                                           |
| :----------------- | :----------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------- |
| Documentos (DS v3) | Relatórios, dossiês e tarefas em HTML5 standalone, compilados de spec YAML/JSON, com exportação para PDF A4  | `scripts/compilar_relatorio.py`, `templates/ds/`                                    |
| Diagramas          | Arquitetura com motor ELK + Rough.js, Excalidraw e Mermaid                                                   | `templates/ds/engine/`, `scripts/ds_components.py`, `scripts/mapear_arquitetura.py` |
| Grafo de assuntos  | Visualização interativa, `graph.json`, rótulos e relatório de arquitetura                                    | `scripts/gerar_grafo_assuntos.py`, `graphify-out/`                                  |
| Memória            | OptMem (árvore binária, leitura em tempo constante) e `MEMORY.md` de estado ativo                            | `scripts/optmem_memo.py`, `MEMORY.md`                                               |
| Servidor MCP       | Capacidades do repositório expostas a qualquer agente                                                        | `scripts/knowledge_os_mcp.py`, `mcp.json`                                           |
| Skills de agente   | Biblioteca de skills reutilizáveis                                                                           | `.agents/skills/`                                                                   |
| Automações         | Hermes (execução autônoma), pesquisa noturna, ingestão por WhatsApp, bot remoto no Telegram, webhook ClickUp | `scripts/`                                                                          |
| Qualidade          | Validadores, testes, hook de pré-commit e CI                                                                 | `scripts/verificar_repo.py`, `tests/`, `.github/workflows/`                         |
| Economia de tokens | Cache de leitura em Markdown e regras de busca seletiva                                                      | `scripts/converter_para_md.py`, `.ignore`                                           |
| Catálogo           | Índice mestre gerado automaticamente                                                                         | `ORGANIZATION.md`                                                                   |

---

## Início Rápido

```bash
# 1. Ambiente e hook de pré-commit
python scripts/setup.py

# 2. Testes
python -m pytest tests/

# 3. Compilar um relatório a partir de uma spec
python scripts/compilar_relatorio.py templates/ds/exemplos/02-dossie-tecnico-arquitetura-etl.yaml --output-pdf out.pdf
```

Use `--check-only` para validar a spec sem gravar arquivos. Prefira sempre editar o **spec**, nunca o HTML gerado.

---

## Documentos com Design System v3

- Specs de exemplo em `templates/ds/exemplos/` (relatório executivo, dossiê técnico, plano de lançamento, arquiteturas AWS e ELK, galeria de estilos, catálogo Excalidraw).
- `templates/ds/showroom.html` apresenta tokens, estilos e componentes.
- Ideação, prompts e documentação de sistema ficam em `.md`.
- O fluxo v2 (`novo_documento.py`, `gerar_pdf.py`) permanece apenas para manutenção pontual.

---

## Grafo de Assuntos

Gera um grafo a partir dos documentos `.html`, `.md` e `.mdx`, com filtro de índices e camada de entidades e tecnologias transversais.

```bash
python scripts/gerar_grafo_assuntos.py
```

Saídas em `graphify-out/`:

| Arquivo           | Conteúdo                         |
| :---------------- | :------------------------------- |
| `graph.html`      | Visualização interativa do grafo |
| `graph.json`      | Nós e arestas                    |
| `labels.json`     | Rótulos de comunidades           |
| `GRAPH_REPORT.md` | Relatório de arquitetura         |

Para consultas por agentes, a regra `.agents/rules/graphify.md` e o workflow `.agents/workflows/graphify.md` definem o uso de `graphify query`, `path`, `explain` e `update .`.

---

## Memória

```bash
python scripts/optmem_memo.py init                 # inicializa
python scripts/optmem_memo.py wake                 # lê o estado na abertura da sessão
python scripts/optmem_memo.py note "Fato ou decisão relevante."
python scripts/optmem_memo.py recall "palavra"     # busca por regex
```

- `MEMORY.md` guarda apenas o estado ativo recente; o histórico vai para `00-meta/memoria/`.
- Memória compartilhada entre agentes via MCP `shared-memory` (`.agents/memory/shared_memory.jsonl`).

---

## Servidor MCP

```bash
python scripts/knowledge_os_mcp.py
```

| Ferramenta                   | Descrição                             |
| :--------------------------- | :------------------------------------ |
| `generate_pdf`               | Compila `.html` ou `.md` em PDF A4    |
| `validate_document`          | Linter de qualidade, links e layout   |
| `search_knowledge`           | Busca indexada no acervo              |
| `optmem_record`              | Grava um fato (máx. 280 bytes)        |
| `optmem_wake`                | Lê o estado consolidado               |
| `optmem_recall`              | Busca exata por regex no histórico    |
| `pesquisar_video_multimodal` | Pesquisa em vídeo a partir de uma URL |
| `wa_ingest_status`           | Estado da ingestão por WhatsApp       |

---

## Skills de Agente

Em `.agents/skills/` (espelho parcial em `.claude/skills/`):

`anti-rationalization` · `anti-slop` · `clickup-task-flow` · `dbx-mcp` · `designsys-audit` · `document-architect` · `hyperframes` · `meeting-to-knowledge` · `optmem-pattern` · `pdf-generator` · `playwright-cli` · `ponytail` · `second-brain-doctor` · `skill-inspector` · `weekly-report-generator`

Antes de instalar ou atualizar qualquer skill, MCP ou plugin: `skillspector scan "<alvo>" --no-llm`.

---

## Automações

| Automação                                                        | Script                         |
| :--------------------------------------------------------------- | :----------------------------- |
| Harness autônomo Hermes (tarefas em `00-meta/hermes_tasks.json`) | `hermes_agent.py`              |
| Pesquisa noturna: dossiê, PDF e síntese no OptMem                | `pesquisa_autonoma_noturna.py` |
| Ingestão de links, notas e tarefas via WhatsApp                  | `wa_ingest_listener.py`        |
| Comando remoto via Telegram, com aprovação por botões            | `telegram_remote_bot.py`       |
| Webhook ClickUp                                                  | `clickup_webhook_listener.py`  |
| Supervisor das automações                                        | `iniciar_automacoes.py`        |
| API de validação e compilação (Docker)                           | `server.py`, `Dockerfile`      |

Credenciais ficam fora do Git. Use os arquivos `*.example.json` como modelo.

---

## Economia de Tokens

- Leia HTML, PDF e DOCX pelo cache Markdown: `python scripts/converter_para_md.py "<arquivo>"` grava em `.md-cache/` (redução de cerca de 68% em HTML). O cache é somente leitura; edite sempre o original ou o spec.
- Use busca seletiva (`search_knowledge`, `git grep`) e leia por faixa de linhas.
- Nunca leia `ORGANIZATION.md` inteiro nem `00-meta/memoria/`.
- `.ignore` exclui binários, logs e JSONs volumosos da indexação.

---

## Portões de Qualidade

```bash
python scripts/verificar_repo.py
```

1. Testes automatizados (`pytest`)
2. Validação de links (`validar_links.py`)
3. Frontmatter e seções (`validar_frontmatter.py`)
4. Sincronização do catálogo (`gerar_organization.py --check`)
5. Formatação (Prettier)

Validador adicional: `validar_anti_slop.py`. O CI equivalente está em `.github/workflows/validate.yml`.

---

## Estrutura

```text
├── .agents/        # Skills, regras, workflows e memória compartilhada
├── 00-meta/        # Templates, guias e histórico de memória
├── components/     # Componentes JSX reutilizáveis
├── graphify-out/   # Grafo de assuntos gerado
├── scripts/        # Compilador, MCP, OptMem, grafo, automações e validadores
├── templates/      # Design System v3 (tokens, estilos, engine, exemplos)
├── tests/          # Suíte pytest
├── AGENTS.md       # Diretrizes operacionais para agentes
├── MEMORY.md       # Estado ativo da memória
└── ORGANIZATION.md # Catálogo gerado automaticamente
```

---

## Convenções

- Linha do tempo única: não crie arquivo para assunto existente; acrescente registro em `## Linha do Tempo`.
- Links relativos entre assuntos relacionados.
- Tom técnico e formal, sem emojis. Quebras de linha LF.
- Não apague análises anteriores; acrescente em fases cronológicas.

---

## Licença e Créditos

Licença MIT. Inspirado na memória OptMem de Victor Taelin, no harness autônomo Hermes (Nous Research) e nas especificações abertas do Model Context Protocol.
