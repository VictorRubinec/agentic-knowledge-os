#!/usr/bin/env python3
"""Converte HTML/PDF/DOCX para Markdown (MarkItDown) em um cache de leitura para agentes.

Objetivo: reduzir tokens. O agente le `.md-cache/<mesmo caminho>.md` (HTML ~-68%,
PDF vira texto) em vez do original. O original continua sendo a fonte da verdade
e NUNCA e alterado; o cache e descartavel (ignorado pelo git).

Uso:
    python scripts/converter_para_md.py <arquivo>            # converte um arquivo e imprime o caminho do cache
    python scripts/converter_para_md.py <pasta> [<pasta>...]  # converte recursivamente (incremental)
    python scripts/converter_para_md.py --force <alvo>        # reconverte mesmo se o cache estiver atual

Requer: pip install "markitdown[pdf]"
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CACHE = RAIZ / ".md-cache"
EXTENSOES = {".html", ".htm", ".pdf", ".docx", ".pptx", ".xlsx"}
EXCLUIR = {
    ".git", "node_modules", ".next", ".md-cache", ".venv", "data", "output",
    "scratch", "starter-kit", "graphify-out", "wa-akg-gateway", "obsidian-prism",
    "google-maps-scraper", "darkcraft-studio", "00-meta/pdf", "00-meta/schemas/pdf",
}
MIN_CARACTERES = 200  # abaixo disso (ex.: PDF escaneado) nao grava cache


def _excluido(caminho: Path) -> bool:
    rel = caminho.relative_to(RAIZ).as_posix()
    partes = set(rel.split("/"))
    return any(e in partes or rel.startswith(e + "/") for e in EXCLUIR)


def _destino(origem: Path) -> Path:
    return CACHE / (origem.relative_to(RAIZ).as_posix() + ".md")


def converter(origem: Path, conversor, force: bool = False) -> tuple[str, Path | None]:
    destino = _destino(origem)
    if not force and destino.exists() and destino.stat().st_mtime >= origem.stat().st_mtime:
        return "atual", destino
    try:
        texto = conversor.convert(str(origem)).text_content
    except Exception as exc:  # noqa: BLE001 - relatamos e seguimos
        return f"erro ({type(exc).__name__})", None
    if len(texto.strip()) < MIN_CARACTERES:
        return "sem texto (escaneado?)", None
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8", newline="\n")
    return "ok", destino


def coletar(alvo: Path) -> list[Path]:
    if alvo.is_file():
        return [alvo]
    return [p for p in alvo.rglob("*") if p.is_file() and p.suffix.lower() in EXTENSOES and not _excluido(p)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("alvos", nargs="+", help="arquivo(s) ou pasta(s)")
    ap.add_argument("--force", action="store_true", help="reconverte mesmo se o cache estiver atual")
    args = ap.parse_args()

    try:
        from markitdown import MarkItDown
    except ImportError:
        print('MarkItDown ausente. Instale: pip install "markitdown[pdf]"', file=sys.stderr)
        return 2

    for nome in ("pdfminer", "pdfplumber", "PIL"):
        logging.getLogger(nome).setLevel(logging.ERROR)
    conversor = MarkItDown()

    contagem: dict[str, int] = {}
    unico = len(args.alvos) == 1 and Path(args.alvos[0]).is_file()
    for alvo in args.alvos:
        caminho = Path(alvo).resolve()
        if not caminho.exists() or RAIZ not in (caminho, *caminho.parents):
            print(f"ignorado (fora do repositorio ou inexistente): {alvo}", file=sys.stderr)
            continue
        for origem in coletar(caminho):
            status, destino = converter(origem, conversor, args.force)
            contagem[status] = contagem.get(status, 0) + 1
            if unico:
                print(destino.relative_to(RAIZ).as_posix() if destino else f"{status}: {origem.name}")
            elif status != "ok" and status != "atual":
                print(f"{status}: {origem.relative_to(RAIZ).as_posix()}", file=sys.stderr)
    if not unico:
        print("Resumo:", ", ".join(f"{k}={v}" for k, v in sorted(contagem.items())) or "nada a converter")
    return 0


if __name__ == "__main__":
    sys.exit(main())
