import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from gerar_grafo_assuntos import INDEX_FILES, build_graph, extract_clean_body


def test_extract_clean_body_ignores_head_and_scripts():
    html = """
    <html>
      <head>
        <script src="https://cdn.tailwindcss.com"></script>
        <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
      </head>
      <body>
        <main>
          <h1>Projeto Piloto</h1>
          <p>Usa FastAPI e PostgreSQL com MCP.</p>
          <script>const ignored = "tailwindcss";</script>
        </main>
      </body>
    </html>
    """
    body = extract_clean_body(html, is_html=True)
    assert "Projeto Piloto" in body
    assert "FastAPI" in body
    assert "tailwindcss" not in body
    assert "mermaid" not in body


def test_build_graph_v2_integrity_and_hermes_bridges():
    graph_data, labels, report_md = build_graph()
    nodes = graph_data["nodes"]
    links = graph_data["links"]

    assert len(nodes) > 0
    assert len(links) > 0
    if any(n.get("file_type") == "entity" for n in nodes):
        assert "11" in labels

    node_ids = {n["id"] for n in nodes}
    for lk in links:
        assert lk["source"] in node_ids
        assert lk["target"] in node_ids

    index_ids = {
        n["id"]
        for n in nodes
        if n.get("file_type") == "document" and Path(n["source_file"]).name in INDEX_FILES
    }
    for lk in links:
        if lk["relation"] == "referencia":
            assert lk["source"] not in index_ids

    relations = {lk["relation"] for lk in links}
    has_hermes = any(n.get("community") == 7 for n in nodes)
    if has_hermes:
        assert "pesquisa_tecnologia" in relations
    if len(nodes) > 30:
        assert "aplica_tecnologia" in relations
    assert "Pontes: Estudos do Hermes -> Projetos Ativos" in report_md
