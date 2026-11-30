#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
VALIDADOR UNIFICADO DO REPOSITÓRIO (PRE-COMMIT & CI LOCAL)
Knowledge OS / Repositório de Anotações
=============================================================================
Executa todos os 5 portões de qualidade exigidos pelo repositório:
1. Testes Automatizados (pytest tests/ -v)
2. Validação de Links Markdown (scripts/validar_links.py)
3. Validação de Frontmatter e Seções MDX (scripts/validar_frontmatter.py)
4. Sincronização do Catálogo (scripts/gerar_organization.py --check)
5. Conformidade de Formatação (npx prettier --check)

Uso:
    python scripts/verificar_repo.py
    npm run check:all
=============================================================================
"""

import os
import sys
import subprocess
from pathlib import Path

# Configuração de encoding para Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

REPO_ROOT = Path(__file__).resolve().parent.parent


def log(msg: str, status: str = "INFO"):
    cores = {
        "INFO": "\033[94m",
        "OK": "\033[92m",
        "WARN": "\033[93m",
        "ERROR": "\033[91m",
        "RESET": "\033[0m",
    }
    prefix = {
        "INFO": "[i]",
        "OK": "[✓]",
        "WARN": "[!]",
        "ERROR": "[✗]",
    }.get(status, "[*]")
    cor = cores.get(status, "")
    reset = cores["RESET"]
    print(f"{cor}{prefix} {msg}{reset}")


def run_step(nome: str, cmd: list[str]) -> bool:
    print("\n" + "=" * 70)
    log(f"Iniciando: {nome}...", "INFO")
    print(f"Comando: {' '.join(cmd)}")
    print("-" * 70)

    try:
        use_shell = sys.platform == "win32"
        result = subprocess.run(cmd, cwd=REPO_ROOT, text=True, encoding="utf-8", shell=use_shell)
        if result.returncode == 0:
            log(f"{nome}: APROVADO com sucesso!", "OK")
            return True
        else:
            log(f"{nome}: FALHOU com código {result.returncode}", "ERROR")
            return False
    except FileNotFoundError as err:
        log(f"Comando não encontrado para {nome}: {err}", "ERROR")
        return False
    except Exception as err:
        log(f"Erro inesperado em {nome}: {err}", "ERROR")
        return False


def main():
    print("=" * 70)
    print("🔍 VERIFICAÇÃO INTEGRAL DE QUALIDADE PRÉ-COMMIT — KNOWLEDGE OS")
    print("=" * 70)

    etapas = [
        ("1. Testes Automatizados (pytest)", [sys.executable, "-m", "pytest", "tests/", "-v"]),
        ("2. Validação de Links Markdown", [sys.executable, "scripts/validar_links.py"]),
        ("3. Validação de Frontmatter e Seções MDX", [sys.executable, "scripts/validar_frontmatter.py"]),
        ("4. Sincronização do Catálogo ORGANIZATION.md", [sys.executable, "scripts/gerar_organization.py", "--check"]),
        ("5. Formatação de Código (Prettier)", ["npx", "prettier", "--check", "**/*.{md,mdx,js,jsx,json}"]),
    ]

    falhas = []

    for nome, cmd in etapas:
        sucesso = run_step(nome, cmd)
        if not sucesso:
            falhas.append(nome)

    print("\n" + "=" * 70)
    if falhas:
        log("FALHA NA VERIFICAÇÃO! Corrija os seguintes portões antes de commitar:", "ERROR")
        for f in falhas:
            print(f"  • {f}")
        print("=" * 70)
        sys.exit(1)
    else:
        log("TODOS OS 5 PORTÕES DE QUALIDADE FORAM APROVADOS COM SUCESSO!", "OK")
        print("=" * 70)
        sys.exit(0)


if __name__ == "__main__":
    main()
