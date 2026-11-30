#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/compilar_relatorio.py — Compilador Single-File & Motor PDF Blindado (v3)
Agentic Knowledge OS

Lê uma especificação YAML ou JSON, renderiza componentes atômicos via
ds_components.py, embute os CSS Tokens do Design System v3 em um HTML5
portátil e exporta PDF A4 via Playwright com proteção ativa de quebra de página.
"""

import argparse
import json
import re
import sys
from html import escape
from pathlib import Path
from typing import Any, Dict, List

import yaml
from playwright.sync_api import sync_playwright

# Garantir UTF-8 no Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
DS_DIR = ROOT_DIR / "templates" / "ds"

# Garantir import local de scripts/ds_components.py
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from ds_components import render_block, render_header, render_tags  # noqa: E402

CSS_PARTS = [
    DS_DIR / "tokens" / "base.css",
    DS_DIR / "tokens" / "themes.css",
    DS_DIR / "styles" / "layout.css",
    DS_DIR / "styles" / "components.css",
    DS_DIR / "styles" / "print.css",
]

EXTRA_PRINT_PROTECTION_CSS = """
/* Proteção ativa injetada pelo motor PDF v3 */
@media print {
  .ds-keep-with-next {
    break-inside: avoid;
    page-break-inside: avoid;
  }
  .ds-allow-break {
    break-inside: auto !important;
    page-break-inside: auto !important;
  }
  .ds-diagram-canvas svg {
    max-width: 100% !important;
    height: auto !important;
  }
}
"""


def carregar_css_bundle() -> str:
    partes: List[str] = []
    for path in CSS_PARTS:
        if not path.exists():
            raise FileNotFoundError(f"Arquivo CSS do Design System ausente: {path}")
        partes.append(path.read_text(encoding="utf-8").replace("\r\n", "\n"))
    partes.append(EXTRA_PRINT_PROTECTION_CSS)
    return "\n".join(partes)


def carregar_spec(input_path: Path) -> Dict[str, Any]:
    raw = input_path.read_text(encoding="utf-8")
    if input_path.suffix.lower() == ".json":
        return json.loads(raw)
    return yaml.safe_load(raw)


def compilar_html(spec: Dict[str, Any], theme_override: str = "", density_override: str = "") -> str:
    meta = spec.get("meta", {})
    theme = theme_override or meta.get("theme", "knowledge-os")
    density = density_override or meta.get("density", "default")
    header_style = meta.get("header_style", "editorial")
    title = meta.get("title", "Relatório Técnico")
    footer_left = meta.get("footer_left", "Agentic Knowledge OS • Design System v3")
    footer_right = meta.get("footer_right", meta.get("category", "Documento Técnico"))

    tags_html = render_tags(meta.get("tags", []))
    header_html = render_header(meta, style=header_style)

    sections_html: List[str] = []
    for sec in spec.get("sections", []):
        sec_title = sec.get("title", "")
        blocks_html = "\n".join(render_block(b) for b in sec.get("blocks", []))
        title_html = f"<h2>{escape(sec_title)}</h2>" if sec_title else ""
        sections_html.append(f'<section class="ds-section">{title_html}\n{blocks_html}</section>')

    css_bundle = carregar_css_bundle()

    return f"""<!DOCTYPE html>
<html lang="pt-BR" data-theme="{escape(theme)}" data-density="{escape(density)}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Patrick+Hand&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap">
  <style>
{css_bundle}
  </style>
</head>
<body>
  <main class="ds-page">
    {header_html}
    {tags_html}
    {"".join(sections_html)}
    <footer class="ds-footer">
      <span>{escape(footer_left)}</span>
      <span>{escape(footer_right)}</span>
    </footer>
  </main>
</body>
</html>
"""


BLINDAGEM_DOM_JS = """
() => {
  const stats = {
    orphansProtected: 0,
    giantBlocksUnlocked: 0,
    svgsScaled: 0,
  };

  // 1. Proteção anti-órfão: agrupa h2/h3/.ds-subsection-label com próximo bloco curto
  const headings = Array.from(document.querySelectorAll('main h2, main h3, main .ds-subsection-label'));
  for (const h of headings) {
    if (h.parentElement && h.parentElement.classList.contains('ds-keep-with-next')) continue;
    const next = h.nextElementSibling;
    if (!next) continue;
    if (next.classList.contains('ds-table-wrap') && next.getBoundingClientRect().height > 240) continue;
    const combinedH = h.getBoundingClientRect().height + next.getBoundingClientRect().height;
    if (combinedH < 260) {
      const wrapper = document.createElement('div');
      wrapper.className = 'ds-keep-with-next';
      h.parentNode.insertBefore(wrapper, h);
      wrapper.appendChild(h);
      wrapper.appendChild(next);
      stats.orphansProtected += 1;
    }
  }

  // 2. Desbloqueio anti-buraco branco: blocos maiores que 680px (~65% A4) não travam quebra
  const avoidTargets = Array.from(document.querySelectorAll(
    '.ds-card, .ds-chart-card, .ds-decision, .ds-comparison-col, .ds-keep-with-next'
  ));
  for (const el of avoidTargets) {
    const h = el.getBoundingClientRect().height;
    if (h > 680) {
      el.classList.add('ds-allow-break');
      stats.giantBlocksUnlocked += 1;
    }
  }

  // 3. Auto-escala de SVGs em diagramas
  for (const svg of document.querySelectorAll('.ds-diagram-canvas svg')) {
    svg.style.maxWidth = '100%';
    svg.style.height = 'auto';
    stats.svgsScaled += 1;
  }

  return stats;
}
"""


AUDITORIA_DOM_JS = """
() => {
  const docOverflow = document.documentElement.scrollWidth > window.innerWidth;
  const bodyRight = document.documentElement.clientWidth;
  const overflowingElements = [];

  for (const el of document.querySelectorAll('table, pre, .ds-diagram-figure, .ds-chart-card')) {
    const rect = el.getBoundingClientRect();
    if (rect.right > bodyRight + 2) {
      overflowingElements.push(el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ')[0] : ''));
    }
  }

  let emptySvgs = 0;
  for (const svg of document.querySelectorAll('svg')) {
    const r = svg.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) emptySvgs += 1;
  }

  let brokenImages = 0;
  for (const img of document.querySelectorAll('img')) {
    if (!img.complete || img.naturalWidth === 0) brokenImages += 1;
  }

  return {
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
    docOverflow,
    overflowingElements,
    emptySvgs,
    brokenImages,
  };
}
"""


def prebake_elk_diagrams(html_path: Path) -> int:
    """Renderiza mounts .ds-elk-mount no Playwright e congela os SVGs no HTML single-file."""
    raw = html_path.read_text(encoding="utf-8")
    if "ds-elk-mount" not in raw:
        return 0

    elk_js = DS_DIR / "vendor" / "elk.bundled.js"
    rough_js = DS_DIR / "vendor" / "rough.js"
    engine_js = DS_DIR / "engine" / "arch_engine.js"
    for dep in (elk_js, rough_js, engine_js):
        if not dep.exists():
            raise FileNotFoundError(f"Dependência do motor ELK/Rough ausente: {dep}")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.goto(html_path.resolve().as_uri(), wait_until="load")
        page.add_script_tag(path=str(elk_js))
        page.add_script_tag(path=str(rough_js))
        page.add_script_tag(path=str(engine_js))
        count = page.evaluate("window.renderAllArchV2()")
        # Remover scripts temporários injetados antes de congelar o HTML
        page.evaluate("""() => {
            for (const s of document.querySelectorAll('script')) {
                if (!s.textContent || s.src) s.remove();
            }
        }""")
        baked_html = page.content()
        browser.close()

    html_path.write_text(baked_html, encoding="utf-8", newline="\n")
    return int(count or 0)


def exportar_pdf_blindado(
    html_path: Path,
    pdf_path: Path,
    meta: Dict[str, Any],
    check_only: bool = False,
) -> Dict[str, Any]:
    title = escape(meta.get("title", "Relatório"))
    category = escape(meta.get("category", "Knowledge OS"))
    footer_left = escape(meta.get("footer_left", "Agentic Knowledge OS • Confidencial"))

    header_tpl = (
        '<div style="width:100%; font-family:Inter,sans-serif; font-size:8px; color:#71717a; '
        'padding:0 14mm 4px 14mm; border-bottom:1px solid #e4e4e7; '
        'display:flex; justify-content:space-between; align-items:center;">'
        f'<span>{title}</span><span>{category}</span>'
        '</div>'
    )
    footer_tpl = (
        '<div style="width:100%; font-family:Inter,sans-serif; font-size:8px; color:#71717a; '
        'padding:4px 14mm 0 14mm; border-top:1px solid #e4e4e7; '
        'display:flex; justify-content:space-between; align-items:center;">'
        f'<span>{footer_left}</span>'
        '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span>'
        '</div>'
    )

    console_errors: List[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 794, "height": 1123})
        page.on("pageerror", lambda e: console_errors.append(str(e)))
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)

        page.goto(html_path.resolve().as_uri(), wait_until="load")
        page.emulate_media(media="print")

        blind_stats = page.evaluate(BLINDAGEM_DOM_JS)
        audit = page.evaluate(AUDITORIA_DOM_JS)

        page_count = 0
        if not check_only:
            pdf_path.parent.mkdir(parents=True, exist_ok=True)
            pdf_bytes = page.pdf(
                path=str(pdf_path),
                format="A4",
                print_background=True,
                display_header_footer=True,
                margin={"top": "18mm", "right": "14mm", "bottom": "18mm", "left": "14mm"},
                header_template=header_tpl,
                footer_template=footer_tpl,
            )
            page_count = len(re.findall(rb"/Type\s*/Page\b", pdf_bytes))

        browser.close()

    return {
        "console_errors": console_errors,
        "blindagem": blind_stats,
        "audit": audit,
        "page_count": page_count,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compilador Single-File & PDF Blindado v3")
    parser.add_argument("input", help="Arquivo YAML ou JSON de entrada")
    parser.add_argument("--output-html", help="Caminho de saída do HTML single-file")
    parser.add_argument("--output-pdf", help="Caminho de saída do PDF")
    parser.add_argument("--no-pdf", action="store_true", help="Gera apenas o HTML single-file")
    parser.add_argument("--check-only", action="store_true", help="Executa blindagem e auditoria sem gravar PDF")
    parser.add_argument("--theme", default="", help="Sobrescreve o tema definido no arquivo")
    parser.add_argument("--density", default="", help="Sobrescreve a densidade (default|compact|executive)")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.is_absolute():
        in_path = ROOT_DIR / in_path
    if not in_path.exists():
        print(f"[ERRO] Arquivo de entrada não encontrado: {in_path}")
        sys.exit(1)

    spec = carregar_spec(in_path)
    html_out = Path(args.output_html) if args.output_html else in_path.with_suffix(".html")
    if not html_out.is_absolute():
        html_out = ROOT_DIR / html_out

    pdf_out = Path(args.output_pdf) if args.output_pdf else in_path.parent / "pdf" / in_path.with_suffix(".pdf").name
    if not pdf_out.is_absolute():
        pdf_out = ROOT_DIR / pdf_out

    html_content = compilar_html(spec, theme_override=args.theme, density_override=args.density)
    html_out.parent.mkdir(parents=True, exist_ok=True)
    html_out.write_text(html_content, encoding="utf-8", newline="\n")
    baked = prebake_elk_diagrams(html_out)
    if baked:
        print(f"[OK] {baked} diagrama(s) ELK+Rough congelado(s) em SVG: {html_out}")
    else:
        print(f"[OK] HTML single-file gerado: {html_out}")

    if args.no_pdf:
        return

    res = exportar_pdf_blindado(html_out, pdf_out, spec.get("meta", {}), check_only=args.check_only)
    audit = res["audit"]
    blind = res["blindagem"]

    print(
        f"[AUDITORIA] Páginas={res['page_count']} | Overflow={audit['docOverflow']} "
        f"({audit['scrollWidth']}/{audit['innerWidth']}) | "
        f"ÓrfãosProtegidos={blind['orphansProtected']} | "
        f"BlocosDesbloqueados={blind['giantBlocksUnlocked']} | "
        f"SVGsVazios={audit['emptySvgs']} | Erros={len(res['console_errors'])}"
    )

    if audit["docOverflow"] or audit["overflowingElements"] or audit["emptySvgs"] or res["console_errors"]:
        print("[FALHA AUDITORIA]", audit, res["console_errors"])
        sys.exit(1)

    if not args.check_only:
        print(f"[OK] PDF A4 blindado gerado: {pdf_out}")


if __name__ == "__main__":
    main()
