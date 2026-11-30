#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera um grafo de assuntos e documentacao v2 em graphify-out/ (graph.json,
labels.json e GRAPH_REPORT.md) a partir dos documentos .html, .md e .mdx,
com filtro de indices e camada de entidades/tecnologias transversais.
"""

from __future__ import annotations

import html as html_lib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPTS_DIR.parent
OUT_DIR = ROOT_DIR / "graphify-out"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from gerar_organization import parse_frontmatter, parse_html_document  # noqa: E402

IGNORE_DIRS = {
    ".git", "node_modules", ".agents", ".gemini", "scratch", "__pycache__",
    ".venv", "venv", "dist", "build", ".next", "tests", "templates",
    "starter-kit", "scripts", "graphify-out", "pdf", "exemplos",
    "wa-akg-gateway", "obsidian-prism", "google-maps-scraper",
    "analisador-instagram-telegram", "slides-lead-hunter", "radar-ofertas-bot",
    "historico_memoria", "memoria",
}

INDEX_FILES = {"ORGANIZATION.md", "README.md", "README.html", "MEMORY.md"}

DOMAINS: list[tuple[int, str, tuple[str, ...]]] = [
    (0, "Trabalho — Produto & Engenharia", ("trabalho/produto",)),
    (1, "Trabalho — Clientes", ("trabalho/clientes",)),
    (2, "Consultoria & Projetos", ("trabalho/consultoria",)),
    (3, "Websites & Design Systems", ("trabalho/sites",)),
    (4, "Produtos Internos", ("studio-kustom",)),
    (5, "Conhecimento — Sistemas", ("rpg/sistemas",)),
    (6, "Conhecimento — Campanhas", ("rpg/mesas",)),
    (7, "Projetos — Radar Tech", ("projetos/hermes",)),
    (8, "Projetos Pessoais & Pesquisas", ("projetos",)),
    (9, "Estudos & Especialização", ("pos-ia",)),
    (10, "Meta & Governança", ("00-meta",)),
]
ENTITY_COMMUNITY = (11, "Tecnologias & Entidades Transversais")

ENTITY_PATTERNS: list[tuple[str, str]] = [
    ("MCP", r"\b(?:mcp|model context protocol|fastmcp)\b"),
    ("Kubernetes", r"\b(?:kubernetes|k8s|gke)\b"),
    ("PostgreSQL", r"\b(?:postgresql|postgres|pgvector)\b"),
    ("Playwright", r"\bplaywright\b"),
    ("Docker", r"\bdocker\b"),
    ("FastAPI", r"\bfastapi\b"),
    ("WhatsApp", r"\bwhatsapp\b"),
    ("ClickUp", r"\bclickup\b"),
    ("DevSecOps", r"\b(?:devsecops|aikido|skillspector|dependency-track|kics|infisical|keyorix)\b"),
    ("RAG & Memória", r"\b(?:rag|optmem|memgraph|mengram|headroom|knowledge graph)\b"),
    ("Design System", r"\b(?:design system|designsys|wcag|tokens w3c)\b"),
    ("Three.js", r"\bthree\.?js\b"),
    ("Neon", r"\b(?:neon postgres|lakebase|neon-auth|neon-realtime)\b"),
    ("n8n", r"\bn8n\b"),
    ("ETL", r"\b(?:etl|etl-piloto|lecom)\b"),
    ("AgenteIA", r"\bluxia\b"),
    ("Clientes", r"\b(?:atlantica|atlântica)\b"),
    ("Framework", r"\b(?:ordem 2|ordem paranormal)\b"),
    ("Redis", r"\bredis\b"),
    ("Apify", r"\bapify\b"),
    ("Next.js", r"\bnext\.?js\b"),
    ("Keycloak", r"\bkeycloak\b"),
    ("SQLite", r"\bsqlite\b"),
    ("Ollama", r"\bollama\b"),
    ("Hyperframes", r"\bhyperframes\b"),
    ("Graphify", r"\bgraphify\b"),
    ("Claude Code", r"\b(?:claude code|claude\.md)\b"),
    ("Remotion", r"\bremotion\b"),
]
COMPILED_ENTITIES = [(name, re.compile(pat, re.I)) for name, pat in ENTITY_PATTERNS]

TAG_STOPWORDS = {
    "ativo", "concluido", "concluida", "rascunho", "arquivado", "documentacao",
    "doc", "html", "html5", "md", "mdx", "nota", "notas", "geral", "oficial",
    "empresa", "consultoria", "projeto", "projetos", "rpg", "sites", "meta",
}


def norm_id(text: str) -> str:
    ascii_txt = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "_", ascii_txt.lower()).strip("_") or "item"


def short_label(text: str, limit: int = 55) -> str:
    clean = re.sub(r"\s+", " ", text or "").strip()
    return clean if len(clean) <= limit else clean[: limit - 3].rstrip() + "..."


def classify_domain(rel_posix: str) -> tuple[int, str, str]:
    for cid, cname, prefixes in DOMAINS:
        for pref in prefixes:
            if rel_posix == pref or rel_posix.startswith(pref + "/"):
                return cid, cname, rel_posix[len(pref):].lstrip("/")
    if rel_posix.startswith("trabalho/"):
        return 0, DOMAINS[0][1], rel_posix[len("trabalho/"):]
    if "/" not in rel_posix:
        return 10, DOMAINS[10][1], ""
    if rel_posix.startswith("rpg/"):
        return 5, DOMAINS[5][1], rel_posix[len("rpg/"):]
    return 8, DOMAINS[8][1], rel_posix


def extract_clean_body(raw: str, is_html: bool) -> str:
    if not is_html:
        return re.sub(r"^---\s*\n.*?\n---\s*\n", "", raw, count=1, flags=re.DOTALL)
    m_main = re.search(r"<main[^>]*>([\s\S]*?)</main>", raw, re.I)
    body = m_main.group(1) if m_main else raw
    body = re.sub(r"<(?:script|style|svg)[^>]*>[\s\S]*?</(?:script|style|svg)>", " ", body, flags=re.I)
    body = html_lib.unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


def extract_md_meta(file_path: Path) -> tuple[str, list[str], str]:
    raw = file_path.read_text(encoding="utf-8", errors="replace")
    fm = parse_frontmatter(raw)
    title = str(fm.get("title") or "").strip()
    if not title:
        m = re.search(r"^#\s+(.+)$", raw, re.MULTILINE)
        title = m.group(1).strip() if m else file_path.stem.replace("-", " ").title()
    tags_raw = fm.get("tags") or []
    if isinstance(tags_raw, str):
        tags_raw = [t.strip() for t in tags_raw.split(",") if t.strip()]
    return title, [str(t).strip() for t in tags_raw if str(t).strip()], raw


def extract_relative_targets(raw: str, file_path: Path, is_html: bool) -> list[Path]:
    pattern = r'href=["\']([^"\']+)["\']' if is_html else r'\[[^\]]+\]\(([^)\s]+)\)'
    targets: list[Path] = []
    for ref in re.findall(pattern, raw):
        ref = ref.split("#", 1)[0].split("?", 1)[0].strip()
        if not ref or re.match(r"^(?:https?:|mailto:|tel:|javascript:|data:|file:)", ref, re.I):
            continue
        try:
            targets.append((file_path.parent / unquote(ref)).resolve())
        except Exception:
            continue
    return targets


def should_skip(path: Path) -> bool:
    return any(part in IGNORE_DIRS for part in path.relative_to(ROOT_DIR).parts[:-1])


def build_graph() -> tuple[dict, dict[str, str], str]:
    docs: list[dict] = []
    path_to_id: dict[Path, str] = {}

    for ext in ("*.html", "*.md", "*.mdx"):
        for fp in sorted(ROOT_DIR.rglob(ext)):
            if should_skip(fp):
                continue
            rel = fp.relative_to(ROOT_DIR).as_posix()
            cid, cname, rest = classify_domain(rel)
            parts = [p for p in Path(rest).parts[:-1] if p not in (".", "")]
            topic_rel = "/".join(parts[:2]) if parts else ""

            if fp.suffix == ".html":
                meta = parse_html_document(fp, ROOT_DIR)
                raw = fp.read_text(encoding="utf-8", errors="replace")
                title, tags, is_html = meta["title"], meta["tags"], True
            else:
                title, tags, raw = extract_md_meta(fp)
                is_html = False

            doc_id = f"doc_{norm_id(rel)}"
            resolved = fp.resolve()
            path_to_id[resolved] = doc_id
            docs.append({
                "id": doc_id,
                "path": resolved,
                "name": fp.name,
                "rel": rel,
                "title": title,
                "tags": tags,
                "raw": raw,
                "clean_text": f"{title} {extract_clean_body(raw, is_html)}",
                "is_html": is_html,
                "cid": cid,
                "cname": cname,
                "topic_rel": topic_rel,
            })

    nodes: list[dict] = []
    links: list[dict] = []
    seen_edges: set[tuple[str, str, str]] = set()

    def add_link(src: str, tgt: str, rel_type: str, weight: float, src_file: str) -> None:
        if src == tgt or (src, tgt, rel_type) in seen_edges:
            return
        seen_edges.add((src, tgt, rel_type))
        links.append({
            "source": src,
            "target": tgt,
            "relation": rel_type,
            "confidence": "EXTRACTED",
            "confidence_score": 1.0,
            "source_file": src_file,
            "weight": weight,
        })

    # 1. Nos Hub de Dominio
    domain_counts = Counter(d["cid"] for d in docs)
    for cid, cname, _ in DOMAINS:
        if domain_counts[cid] == 0:
            continue
        nodes.append({
            "id": f"dom_{cid}",
            "label": cname,
            "community": cid,
            "community_name": cname,
            "file_type": "domain",
            "source_file": cname,
        })

    # 2. Nos de Sub-assunto / Projeto + Documentos
    topic_nodes: dict[tuple[int, str], str] = {}
    for d in docs:
        parent_id = f"dom_{d['cid']}"
        if d["topic_rel"]:
            tkey = (d["cid"], d["topic_rel"])
            if tkey not in topic_nodes:
                tid = f"top_{d['cid']}_{norm_id(d['topic_rel'])}"
                topic_nodes[tkey] = tid
                tlabel = d["topic_rel"].replace("-", " ").replace("/", " / ").title()
                nodes.append({
                    "id": tid,
                    "label": short_label(tlabel, 42),
                    "community": d["cid"],
                    "community_name": d["cname"],
                    "file_type": "topic",
                    "source_file": d["topic_rel"],
                })
                add_link(tid, parent_id, "pertence_a", 2.0, d["rel"])
            parent_id = topic_nodes[tkey]

        nodes.append({
            "id": d["id"],
            "label": short_label(d["title"]),
            "community": d["cid"],
            "community_name": d["cname"],
            "file_type": "document",
            "source_file": d["rel"],
        })
        add_link(d["id"], parent_id, "pertence_a", 1.5, d["rel"])

    # 3. Hiperlinks cruzados reais entre documentos (ignorando catalogos/indices)
    cross_links = 0
    for d in docs:
        if d["name"] in INDEX_FILES:
            continue
        for target_path in extract_relative_targets(d["raw"], d["path"], d["is_html"]):
            tgt_id = path_to_id.get(target_path)
            if tgt_id and tgt_id != d["id"]:
                add_link(d["id"], tgt_id, "referencia", 2.0, d["rel"])
                cross_links += 1

    # 4. Pontes de temas transversais (tags em 3..10 docs, >= 2 escopos)
    tag_docs: dict[str, list[dict]] = defaultdict(list)
    tag_display: dict[str, str] = {}
    for d in docs:
        seen_tags = set()
        for raw_tag in d["tags"]:
            tkey = norm_id(raw_tag)
            if not tkey or len(tkey) < 3 or tkey in TAG_STOPWORDS or tkey in seen_tags:
                continue
            seen_tags.add(tkey)
            tag_docs[tkey].append(d)
            tag_display.setdefault(tkey, raw_tag.strip())

    candidates = [
        (len({(x["cid"], x["topic_rel"]) for x in tdocs}), len(tdocs), tkey, tdocs)
        for tkey, tdocs in tag_docs.items()
        if 3 <= len(tdocs) <= 10 and len({(x["cid"], x["topic_rel"]) for x in tdocs}) >= 2
    ]
    candidates.sort(key=lambda x: (-x[0], -x[1], x[2]))

    theme_count = 0
    dom_map = dict((c[0], c[1]) for c in DOMAINS)
    for _, _, tkey, tdocs in candidates[:15]:
        main_cid = Counter(x["cid"] for x in tdocs).most_common(1)[0][0]
        theme_id = f"tema_{tkey}"
        nodes.append({
            "id": theme_id,
            "label": f"Tema: {short_label(tag_display[tkey], 35)}",
            "community": main_cid,
            "community_name": dom_map[main_cid],
            "file_type": "theme",
            "source_file": f"tag:{tag_display[tkey]}",
        })
        for x in tdocs:
            add_link(x["id"], theme_id, "aborda_tema", 0.8, x["rel"])
        theme_count += 1

    # 5. Camada de Entidades / Tecnologias Transversais (community = 11)
    entity_matches: dict[str, list[dict]] = defaultdict(list)
    for d in docs:
        if d["name"] in INDEX_FILES:
            continue
        txt = d["clean_text"]
        for ename, rx in COMPILED_ENTITIES:
            if rx.search(txt):
                entity_matches[ename].append(d)

    active_entities: list[tuple[str, list[dict]]] = []
    hermes_bridges: list[tuple[str, list[dict], list[dict]]] = []
    hermes_only: list[tuple[str, list[dict]]] = []

    for ename, mdocs in sorted(entity_matches.items(), key=lambda kv: -len(kv[1])):
        doms = {x["cid"] for x in mdocs}
        h_docs = [x for x in mdocs if x["cid"] == 7]
        p_docs = [x for x in mdocs if x["cid"] != 7]
        if h_docs and not p_docs:
            hermes_only.append((ename, h_docs))
        if len(mdocs) < 2 or len(doms) < 2:
            continue
        active_entities.append((ename, mdocs))
        if h_docs and p_docs:
            hermes_bridges.append((ename, h_docs, p_docs))

        ent_id = f"ent_{norm_id(ename)}"
        nodes.append({
            "id": ent_id,
            "label": ename,
            "community": ENTITY_COMMUNITY[0],
            "community_name": ENTITY_COMMUNITY[1],
            "file_type": "entity",
            "source_file": f"entity:{ename}",
        })
        for x in mdocs:
            rel_type = "pesquisa_tecnologia" if x["cid"] == 7 else "aplica_tecnologia"
            add_link(x["id"], ent_id, rel_type, 1.4, x["rel"])

    labels = {str(cid): cname for cid, cname, _ in DOMAINS if domain_counts[cid] > 0}
    if active_entities:
        labels[str(ENTITY_COMMUNITY[0])] = ENTITY_COMMUNITY[1]

    graph_data = {
        "directed": True,
        "multigraph": False,
        "graph": {},
        "nodes": nodes,
        "links": links,
        "hyperedges": [],
    }

    in_deg = Counter(lk["target"] for lk in links if lk["relation"] == "referencia")
    id_to_doc = {d["id"]: d for d in docs}
    lines = [
        "# Relatório do Grafo de Assuntos v2 — Knowledge OS",
        "",
        "## Resumo",
        f"- Documentos indexados: **{len(docs)}**",
        f"- Domínios ativos: **{len([c for c in domain_counts if domain_counts[c]])}** (+1 comunidade de Entidades Transversais)",
        f"- Sub-assuntos / Projetos: **{len(topic_nodes)}**",
        f"- Entidades / Tecnologias transversais: **{len(active_entities)}**",
        f"- Temas transversais (tags): **{theme_count}**",
        f"- Total no grafo: **{len(nodes)} nós** · **{len(links)} arestas** ({cross_links} links cruzados diretos, sem ruído de índices)",
        "",
        "## Pontes: Estudos do Hermes -> Projetos Ativos",
    ]
    if hermes_bridges:
        for ename, h_docs, p_docs in hermes_bridges:
            p_doms = ", ".join(sorted({x["cname"] for x in p_docs}))
            ex_h = h_docs[0]["title"]
            ex_p = p_docs[0]["title"]
            lines.append(
                f"- **{ename}**: {len(h_docs)} no Hermes <-> {len(p_docs)} em [{p_doms}] "
                f"(ex: `{ex_h}` -> `{ex_p}`)"
            )
    else:
        lines.append("- Nenhuma ponte direta detectada.")

    if hermes_only:
        lines.extend(["", "## Estudos do Hermes ainda sem aplicação direta"])
        for ename, h_docs in hermes_only:
            lines.append(f"- **{ename}**: {len(h_docs)} documento(s) exclusivo(s) no Hermes")

    lines.extend(["", "## Distribuição por Domínio"])
    for cid, cname, _ in DOMAINS:
        if domain_counts[cid]:
            lines.append(f"- **{cname}**: {domain_counts[cid]} documentos")

    if in_deg:
        lines.extend(["", "## Documentos Mais Referenciados (sem índices)"])
        for did, cnt in in_deg.most_common(10):
            doc = id_to_doc.get(did)
            if doc:
                lines.append(f"- `{doc['rel']}` ({doc['title']}) — {cnt} referências")

    return graph_data, labels, "\n".join(lines) + "\n"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    graph_data, labels, report_md = build_graph()

    assert len(graph_data["nodes"]) > 50, f"Poucos nos gerados: {len(graph_data['nodes'])}"
    assert len(graph_data["links"]) > 50, f"Poucas arestas geradas: {len(graph_data['links'])}"
    assert any(lk["relation"] == "pesquisa_tecnologia" for lk in graph_data["links"]), "Sem arestas pesquisa_tecnologia"
    assert any(lk["relation"] == "aplica_tecnologia" for lk in graph_data["links"]), "Sem arestas aplica_tecnologia"

    (OUT_DIR / "graph.json").write_text(json.dumps(graph_data, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "labels.json").write_text(json.dumps(labels, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "GRAPH_REPORT.md").write_text(report_md, encoding="utf-8")

    print(
        f"OK v2: {len(graph_data['nodes'])} nodes, {len(graph_data['links'])} links, "
        f"{len(labels)} communities -> {OUT_DIR}"
    )


if __name__ == "__main__":
    main()
