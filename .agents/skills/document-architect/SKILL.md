---
name: document-architect
description: Arquiteto da Informação e Designer de Documentos HTML5 corporativos do Knowledge OS. Use sempre que for criar, redigir, diagramar, reestruturar ou validar novos artefatos HTML5 de documentação técnica, planos de ação, manuais ou relatórios executivos.
---

# Skill: Document Architect (Design System v3 — Editorial Swiss-Tech)

Esta skill orienta os agentes de IA a conceberem, estruturarem e diagramarem documentos técnicos e relatórios executivos no **Design System v3** do **Agentic Knowledge OS** (HTML5 Single-File + PDF A4 Blindado).

---

## 1. Regra de Ouro Inegociável (Proibição de Scaffolding Manual)

- **REGRA SUPREMA**: É estritamente **PROIBIDO escrever a casca externa do HTML do zero** (`<html>`, `<head>`, CSS ou scripts CDN) via comandos diretos ou `write_file`.
- Todo **novo documento** deve ser descrito em YAML/JSON declarativo e compilado pela CLI oficial v3:
  ```bash
  python scripts/compilar_relatorio.py "caminho/do/spec.yaml" \
    --output-html "caminho/do/documento.html" \
    --output-pdf "caminho/do/pdf/documento.pdf"
  ```
- **Fluxo de Trabalho Obrigatório**:
  1. Redigir o arquivo `.yaml` utilizando os blocos semânticos oficiais (`scripts/ds_components.py`).
  2. Compilar o HTML5 single-file (CSS Tokens embutidos, zero CDN de layout, SVGs congelados) e o PDF A4 blindado com `python scripts/compilar_relatorio.py`.
  3. Confirmar no output `[AUDITORIA]` que `Overflow=False`, `SVGsVazios=0` e `Erros=0`.
  4. *(Legado v2)* Para manutenção pontual de documentos v2 já existentes, permanecem disponíveis `scripts/novo_documento.py` e `scripts/gerar_pdf.py`.

---

## 2. Tokens, Temas e Densidades (SSOT em `templates/ds/`)

- **Temas (`meta.theme`)**: `knowledge-os` (padrão), `join4`, `triade`, `atlantica`, `studio-kustom`, `rpg`.
- **Densidades (`meta.density`)**: `default` (padrão), `compact` (alta densidade para planos/checklists), `executive` (respiro editorial amplo para diretoria).
- **Cabeçalhos (`meta.header_style`)**: `editorial` (técnico limpo) ou `executive` (faixa superior 4px na cor do tema para clientes/diretoria).
- **Showroom de Referência**: `templates/ds/showroom.html`.

---

## 3. Catálogo Oficial de Blocos Declarativos (`scripts/ds_components.py`)

| Bloco (`type`) | Finalidade | Observações |
| :--- | :--- | :--- |
| `paragraph`, `subheading`, `list` | Texto editorial, subtítulos H3 e listas | Sem emojis em títulos ou corpo. |
| `kpi_grid` | 2 a 4 cartões de KPI com `sparkline` e `delta` | Usa `tabular-nums` automaticamente. |
| `callout` | Alertas (`info`, `success`, `warning`, `danger`) | Ícone Lucide SVG inline. |
| `decision` | Caixa de decisão arquitetural / ADR | Inclui justificativa, responsável e data. |
| `kv_grid`, `stat_bar` | Pares chave-valor e faixa de 4 métricas inline | Ideais para fichas técnicas. |
| `code_block` | Snippets cirúrgicos (`filename`, `language`, `code`) | Manter < 15 linhas. |
| `table` | Tabelas corporativas com quebra A4 segura | Suporta células `title+sub`, `badge`, `owner`, `progress`, `link`, `code` e `align: right`. |
| `comparison` | Comparativo 2 colunas (`left` vs `right`) | Ideal para Antes/Depois ou Legado/Proposto. |
| `bar_chart`, `stacked_bar` | Gráficos vetoriais em SVG puro | Zero JS em runtime, nitidez 100% em PDF. |
| `feature_grid` | Grade de 2 ou 3 cartões de pilares com ícone | Substitui antigos cards `border-l-4`. |
| `timeline` | Linha do tempo cronológica em 2 colunas | Ordem decrescente (mais recente no topo). |
| `checklist` | Checklist vetorial (`text`, `done: true/false`) | Alinhamento flexbox sem hacks CSS. |
| `links_list`, `signoff` | Lista de referências cruzadas e rodapé de aprovação | Preservar links relativos válidos. |
| `architecture_v2` | **Diagrama estrutural ELK.js + Rough.js (Excalidraw)** | Aninhamento recursivo `children`, paleta 60-30-10 (`actor`, `core`, `data`, `event`, `security`), pré-congelado em SVG. |
| `diagram_cascade`, `diagram_flow` | Fluxogramas em grade 3×N com Gates ou fluxo linear | Renderização 100% SVG vetorial. |
| `grid_2`, `page_break` | Composição lado a lado e quebra manual A4 | Usar `page_break` apenas quando estritamente necessário. |

---

## 4. Diretrizes para Diagramas `architecture_v2` (ELK + Rough.js)

1. Use `role` semântico da paleta **60-30-10**: `actor` (neutro), `core` (azul), `data` (verde, `shape: "cylinder"`), `event` (âmbar), `security` (vermelho).
2. Agrupe componentes relacionados dentro de contêineres usando `children` (máximo 2 níveis de aninhamento por figura).
3. Para fluxos com muitas etapas em série, defina `direction: "DOWN"` e `hierarchy: "separate"` com sub-contêineres `direction: "RIGHT"` para manter o diagrama legível na largura A4 (`<= 860px`).
4. Para fluxos síncronos use aresta padrão; para eventos/assíncrono use `style: "dashed"`.

---

## 5. Tabela Anti-Racionalização para Agentes de IA

| Desculpa / Racionalização | Realidade / Diretriz Rígida |
| :--- | :--- |
| *"Vou escrever um HTML rápido na mão com `write_file`."* | **PROIBIDO.** Crie o YAML e compile com `scripts/compilar_relatorio.py`. |
| *"Vou usar Mermaid para este diagrama de arquitetura."* | **EVITE em novos docs.** Use `architecture_v2` (`ELK.js + Rough.js`) ou `diagram_cascade`. |
| *"O PDF gerou, então não preciso olhar a auditoria."* | **FALSO.** Verifique `[AUDITORIA]` (`Overflow=False`, `SVGsVazios=0`, `Erros=0`). |
