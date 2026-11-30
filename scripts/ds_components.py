#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/ds_components.py — Biblioteca de Componentes Atômicos do Design System v3
Knowledge OS (Editorial Swiss-Tech)

Renderiza átomos, moléculas e organismos em HTML5 semântico com escape seguro,
sem dependências de CDN de layout e compatível com impressão A4.
"""

import json
from html import escape
from typing import Any, Dict, List, Optional


# =============================================================================
# ÍCONES SVG INLINE (ESTILO LUCIDE)
# =============================================================================
ICONS: Dict[str, str] = {
    "check": '<polyline points="20 6 9 17 4 12"></polyline>',
    "info": '<circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line>',
    "alert": '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line>',
    "danger": '<circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line>',
    "success": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"></polygon><polyline points="2 17 12 22 22 17"></polyline><polyline points="2 12 12 17 22 12"></polyline>',
    "clock": '<circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline>',
    "code": '<polyline points="16 18 22 12 16 6"></polyline><polyline points="8 6 2 12 8 18"></polyline>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline>',
    "up": '<polyline points="18 15 12 9 6 15"></polyline>',
    "down": '<polyline points="6 9 12 15 18 9"></polyline>',
    "x": '<line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line>',
}


def render_icon(name: str, css_class: str = "ds-icon", style: str = "") -> str:
    """Renderiza um ícone SVG inline a partir do mapa ICONS."""
    inner = ICONS.get(name, ICONS["info"])
    style_attr = f' style="{escape(style)}"' if style else ""
    return f'<svg class="{escape(css_class)}"{style_attr} viewBox="0 0 24 24" aria-hidden="true">{inner}</svg>'


def _esc(val: Any) -> str:
    return escape("" if val is None else str(val))


# =============================================================================
# ÁTOMOS
# =============================================================================
def render_badge(label: str, variant: str = "neutral", dot: bool = True) -> str:
    valid = {"neutral", "accent", "info", "success", "warning", "danger"}
    v = variant if variant in valid else "neutral"
    dot_html = '<span class="ds-badge-dot"></span>' if dot else ""
    return f'<span class="ds-badge ds-badge--{v}">{dot_html}<span>{_esc(label)}</span></span>'


def render_tags(tags: List[str]) -> str:
    if not tags:
        return ""
    items = "".join(f'<span class="ds-tag">{_esc(t)}</span>' for t in tags if str(t).strip())
    return f'<div class="ds-cluster" style="margin-bottom: 0.75rem;">{items}</div>'


def render_delta(value: str, direction: str = "up") -> str:
    d = direction if direction in {"up", "down", "flat"} else "flat"
    icon_html = ""
    if d == "up":
        icon_html = render_icon("up")
    elif d == "down":
        icon_html = render_icon("down")
    return f'<span class="ds-delta ds-delta--{d}">{icon_html}<span>{_esc(value)}</span></span>'


def render_progress(percent: int, variant: str = "accent") -> str:
    pct = max(0, min(100, int(percent)))
    fill_cls = "ds-progress-fill"
    if variant in {"success", "warning", "danger"}:
        fill_cls += f" ds-progress-fill--{variant}"
    return (
        '<div class="ds-progress">'
        f'<div class="ds-progress-track"><div class="{fill_cls}" style="width: {pct}%;"></div></div>'
        f'<span class="ds-progress-label">{pct}%</span>'
        '</div>'
    )


def _compute_initials(name: str) -> str:
    parts = [p for p in str(name).strip().split() if p]
    if not parts:
        return "--"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def render_owner(name: str, initials: Optional[str] = None) -> str:
    ini = initials.strip().upper()[:2] if initials else _compute_initials(name)
    return f'<span class="ds-owner"><span class="ds-avatar">{_esc(ini)}</span><span>{_esc(name)}</span></span>'


def render_checklist(items: List[Dict[str, Any]]) -> str:
    lis = []
    for item in items:
        done = bool(item.get("done", False))
        text = _esc(item.get("text", ""))
        cls = "ds-check ds-check--done" if done else "ds-check"
        if done:
            box = (
                '<span class="ds-check-box ds-check-box--done">'
                '<svg class="ds-icon" style="width: 11px; height: 11px;" viewBox="0 0 24 24" aria-hidden="true">'
                '<polyline points="20 6 9 17 4 12"></polyline></svg></span>'
            )
        else:
            box = '<span class="ds-check-box ds-check-box--todo"></span>'
        lis.append(f'<li class="{cls}">{box}<span class="ds-check-text">{text}</span></li>')
    return f'<ul class="ds-checklist">{"".join(lis)}</ul>'


# =============================================================================
# MOLÉCULAS
# =============================================================================
def _build_sparkline_svg(values: List[float], stroke: str = "var(--brand-accent)") -> str:
    if not values or len(values) < 2:
        return ""
    vmin = min(values)
    vmax = max(values)
    span = (vmax - vmin) if vmax != vmin else 1.0
    w, h, pad = 64.0, 24.0, 3.0
    step = (w - 2 * pad) / (len(values) - 1)
    pts = []
    for idx, val in enumerate(values):
        x = pad + idx * step
        y = (h - pad) - ((val - vmin) / span) * (h - 2 * pad)
        pts.append(f"{x:.1f},{y:.1f}")
    return (
        f'<svg class="ds-kpi-spark" viewBox="0 0 64 24" aria-hidden="true">'
        f'<polyline fill="none" stroke="{_esc(stroke)}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" points="{" ".join(pts)}"></polyline>'
        '</svg>'
    )


def render_kpi_grid(items: List[Dict[str, Any]]) -> str:
    cols = min(4, max(2, len(items)))
    cards = []
    for item in items:
        label = _esc(item.get("label", ""))
        value = _esc(item.get("value", ""))
        delta = item.get("delta")
        delta_dir = item.get("delta_dir", "up")
        target = _esc(item.get("target", ""))
        spark = item.get("sparkline")
        spark_color = item.get("spark_color", "var(--brand-accent)")
        spark_html = _build_sparkline_svg(spark, spark_color) if isinstance(spark, list) else ""
        delta_html = render_delta(str(delta), delta_dir) if delta is not None else "<span></span>"

        cards.append(
            '<div class="ds-kpi">'
            f'<div class="ds-kpi-top"><span class="ds-kpi-label">{label}</span></div>'
            f'<div class="ds-kpi-main"><span class="ds-kpi-value">{value}</span>{spark_html}</div>'
            f'<div class="ds-kpi-foot">{delta_html}<span>{target}</span></div>'
            '</div>'
        )
    return f'<div class="ds-grid-{cols}">{"".join(cards)}</div>'


def render_callout(variant: str, title: str, body: str) -> str:
    valid = {"info", "success", "warning", "danger"}
    v = variant if variant in valid else "info"
    icon_name = {"info": "info", "success": "success", "warning": "alert", "danger": "danger"}[v]
    return (
        f'<div class="ds-callout ds-callout--{v}">'
        f'{render_icon(icon_name, "ds-icon ds-callout-icon")}'
        '<div class="ds-callout-body">'
        f'<span class="ds-callout-title">{_esc(title)}</span>'
        f'<span>{_esc(body)}</span>'
        '</div></div>'
    )


def render_meta_strip(items: List[Dict[str, str]]) -> str:
    if not items:
        return ""
    cells = []
    for item in items:
        cells.append(
            '<div class="ds-meta-item">'
            f'<span class="ds-meta-label">{_esc(item.get("label", ""))}</span>'
            f'<span class="ds-meta-value">{_esc(item.get("value", ""))}</span>'
            '</div>'
        )
    return f'<div class="ds-meta-strip">{"".join(cells)}</div>'


def render_decision(
    title: str,
    status: str,
    decision: str,
    rationale: str = "",
    owner: str = "",
    date: str = "",
    status_variant: str = "accent",
) -> str:
    rat_html = f'<div class="ds-decision-rationale">Justificativa: {_esc(rationale)}</div>' if rationale else ""
    foot_html = ""
    if owner or date:
        foot_html = (
            '<div class="ds-decision-foot">'
            f'<span>Responsável: {_esc(owner or "-")}</span>'
            f'<span>{_esc(date)}</span>'
            '</div>'
        )
    return (
        '<div class="ds-decision">'
        '<div class="ds-decision-head">'
        f'<span class="ds-decision-title">{_esc(title)}</span>'
        f'{render_badge(status, status_variant)}'
        '</div>'
        f'<div class="ds-decision-body"><div>{_esc(decision)}</div>{rat_html}</div>'
        f'{foot_html}'
        '</div>'
    )


def render_kv_grid(items: List[Dict[str, str]]) -> str:
    cells = []
    for item in items:
        cells.append(
            '<div class="ds-kv-item">'
            f'<span class="ds-kv-key">{_esc(item.get("key", ""))}</span>'
            f'<span class="ds-kv-val">{_esc(item.get("value", ""))}</span>'
            '</div>'
        )
    return f'<div class="ds-kv-grid">{"".join(cells)}</div>'


def render_stat_bar(items: List[Dict[str, str]]) -> str:
    cells = []
    for item in items:
        cells.append(
            '<div class="ds-stat-item">'
            f'<span class="ds-stat-val">{_esc(item.get("value", ""))}</span>'
            f'<span class="ds-stat-lbl">{_esc(item.get("label", ""))}</span>'
            '</div>'
        )
    return f'<div class="ds-stat-bar">{"".join(cells)}</div>'


def render_code_block(code: str, filename: str = "", language: str = "") -> str:
    head_html = ""
    if filename or language:
        head_html = (
            '<div class="ds-code-head">'
            f'<span>{_esc(filename or "snippet")}</span>'
            f'<span>{_esc(language)}</span>'
            '</div>'
        )
    return (
        '<div class="ds-code-block">'
        f'{head_html}'
        f'<pre class="ds-code-pre"><code>{_esc(code.rstrip())}</code></pre>'
        '</div>'
    )


# =============================================================================
# ORGANISMOS
# =============================================================================
def render_header(meta: Dict[str, Any], style: str = "editorial") -> str:
    cls = "ds-header-executive" if style == "executive" else "ds-header-editorial"
    category = _esc(meta.get("category", "Knowledge OS"))
    status = meta.get("status", "ATIVO")
    status_variant = meta.get("status_variant", "success")
    title = _esc(meta.get("title", "Relatório Técnico"))
    subtitle = meta.get("subtitle", "")
    lead_html = f'<p class="ds-lead">{_esc(subtitle)}</p>' if subtitle else ""

    meta_items = meta.get("meta_items") or [
        {"label": "Data", "value": meta.get("date", "-")},
        {"label": "Autor", "value": meta.get("author", "-")},
        {"label": "Contexto", "value": meta.get("context", "-")},
        {"label": "Versão", "value": meta.get("version", "v1.0")},
    ]

    return (
        f'<header class="{cls}">'
        '<div class="ds-header-top">'
        f'<span class="ds-kicker"><span class="ds-kicker-dot"></span><span>{category}</span></span>'
        f'{render_badge(status, status_variant)}'
        '</div>'
        f'<h1>{title}</h1>'
        f'{lead_html}'
        f'{render_meta_strip(meta_items)}'
        '</header>'
    )


def _render_cell(cell: Any, align: str = "left") -> str:
    cls_attr = ' class="ds-num"' if align == "right" else ""
    if isinstance(cell, dict):
        if "link" in cell:
            text = _esc(cell.get("text", cell["link"]))
            sub = f'<span class="ds-table-sub">{_esc(cell["sub"])}</span>' if cell.get("sub") else ""
            return f'<td{cls_attr}><a href="{_esc(cell["link"])}">{text}</a>{sub}</td>'
        if "code" in cell:
            sub = f'<span class="ds-table-sub">{_esc(cell["sub"])}</span>' if cell.get("sub") else ""
            return f'<td{cls_attr}><code class="ds-code-inline">{_esc(cell["code"])}</code>{sub}</td>'
        if "title" in cell:
            sub = f'<span class="ds-table-sub">{_esc(cell["sub"])}</span>' if cell.get("sub") else ""
            return f'<td{cls_attr}><span class="ds-table-title">{_esc(cell["title"])}</span>{sub}</td>'
        if "badge" in cell:
            return f'<td{cls_attr}>{render_badge(cell["badge"], cell.get("variant", "neutral"))}</td>'
        if "owner" in cell:
            return f'<td{cls_attr}>{render_owner(cell["owner"], cell.get("initials"))}</td>'
        if "progress" in cell:
            return f'<td{cls_attr}>{render_progress(cell["progress"], cell.get("variant", "accent"))}</td>'
    if align == "right":
        return f'<td class="ds-num" style="font-weight: 600;">{_esc(cell)}</td>'
    return f'<td>{_esc(cell)}</td>'


def render_table(columns: List[Dict[str, Any]], rows: List[List[Any]]) -> str:
    ths = []
    aligns = []
    for col in columns:
        align = col.get("align", "left")
        aligns.append(align)
        th_cls = ' class="ds-num"' if align == "right" else ""
        ths.append(f'<th{th_cls}>{_esc(col.get("label", ""))}</th>')

    trs = []
    for row in rows:
        tds = [_render_cell(cell, aligns[idx] if idx < len(aligns) else "left") for idx, cell in enumerate(row)]
        trs.append(f'<tr>{"".join(tds)}</tr>')

    return (
        '<div class="ds-table-wrap">'
        '<table class="ds-table">'
        f'<thead><tr>{"".join(ths)}</tr></thead>'
        f'<tbody>{"".join(trs)}</tbody>'
        '</table></div>'
    )


def render_comparison(left: Dict[str, Any], right: Dict[str, Any]) -> str:
    def _col(cfg: Dict[str, Any]) -> str:
        highlight = " ds-comparison-col--highlight" if cfg.get("highlight") else ""
        badge = render_badge(cfg.get("badge", ""), cfg.get("badge_variant", "neutral")) if cfg.get("badge") else ""
        icon_name = cfg.get("icon_type", "check")
        icon_color = "var(--success-dot)" if icon_name == "check" else "var(--danger-dot)"
        lis = []
        for item in cfg.get("items", []):
            lis.append(
                '<li>'
                f'{render_icon(icon_name, "ds-icon", f"color: {icon_color}; margin-top: 2px;")}'
                f'<span>{_esc(item)}</span>'
                '</li>'
            )
        return (
            f'<div class="ds-comparison-col{highlight}">'
            f'<div class="ds-comparison-head"><span>{_esc(cfg.get("title", ""))}</span>{badge}</div>'
            f'<ul class="ds-comparison-list">{"".join(lis)}</ul>'
            '</div>'
        )

    return f'<div class="ds-comparison">{_col(left)}{_col(right)}</div>'


def render_bar_chart(title: str, subtitle: str, items: List[Dict[str, Any]]) -> str:
    max_val = max([float(i.get("value", 0)) for i in items] or [1.0])
    if max_val <= 0:
        max_val = 1.0
    rows_html = []
    for item in items:
        val = float(item.get("value", 0))
        width = max(2.0, min(200.0, (val / max_val) * 200.0))
        color = item.get("color", "var(--brand-accent)")
        display = item.get("display", str(val))
        rows_html.append(
            '<div class="ds-bar-row">'
            f'<span class="ds-bar-label">{_esc(item.get("label", ""))}</span>'
            '<svg class="ds-bar-svg" viewBox="0 0 200 10" preserveAspectRatio="none" aria-hidden="true">'
            '<rect x="0" y="0" width="200" height="10" rx="5" fill="var(--surface-muted)"></rect>'
            f'<rect x="0" y="0" width="{width:.1f}" height="10" rx="5" fill="{_esc(color)}"></rect>'
            '</svg>'
            f'<span class="ds-bar-value">{_esc(display)}</span>'
            '</div>'
        )
    return (
        '<div class="ds-chart-card">'
        '<div class="ds-chart-head">'
        f'<span class="ds-chart-title">{_esc(title)}</span>'
        f'<span class="ds-chart-sub">{_esc(subtitle)}</span>'
        '</div>'
        f'<div class="ds-bar-list">{"".join(rows_html)}</div>'
        '</div>'
    )


def render_stacked_bar(title: str, subtitle: str, segments: List[Dict[str, Any]], note: str = "") -> str:
    total = sum(float(s.get("value", 0)) for s in segments) or 1.0
    segs_html = []
    legend_html = []
    for seg in segments:
        pct = (float(seg.get("value", 0)) / total) * 100.0
        color = _esc(seg.get("color", "var(--brand-accent)"))
        segs_html.append(f'<div class="ds-stacked-seg" style="width: {pct:.1f}%; background-color: {color};"></div>')
        legend_html.append(
            '<span class="ds-legend-item">'
            f'<span class="ds-legend-swatch" style="background: {color};"></span>'
            f'<span>{_esc(seg.get("label", ""))} ({pct:.0f}%)</span>'
            '</span>'
        )
    note_html = (
        f'<p style="font-size: 12px; color: var(--ink-muted); margin-top: 0.875rem; margin-bottom: 0;">{_esc(note)}</p>'
        if note
        else ""
    )
    return (
        '<div class="ds-chart-card">'
        '<div class="ds-chart-head">'
        f'<span class="ds-chart-title">{_esc(title)}</span>'
        f'<span class="ds-chart-sub">{_esc(subtitle)}</span>'
        '</div>'
        f'<div class="ds-stacked-bar">{"".join(segs_html)}</div>'
        f'<div class="ds-legend">{"".join(legend_html)}</div>'
        f'{note_html}'
        '</div>'
    )


def render_timeline(events: List[Dict[str, Any]]) -> str:
    items_html = []
    for ev in events:
        badge = (
            render_badge(ev["badge"], ev.get("badge_variant", "neutral"), dot=False)
            if ev.get("badge")
            else ""
        )
        items_html.append(
            '<div class="ds-timeline-item">'
            f'<span class="ds-timeline-date">{_esc(ev.get("date", ""))}</span>'
            '<div class="ds-timeline-content">'
            '<div class="ds-timeline-dot"></div>'
            '<div class="ds-timeline-head">'
            f'<span class="ds-timeline-title">{_esc(ev.get("title", ""))}</span>'
            f'{badge}'
            '</div>'
            f'<p class="ds-timeline-desc">{_esc(ev.get("description", ""))}</p>'
            '</div></div>'
        )
    return f'<div class="ds-card"><div class="ds-timeline">{"".join(items_html)}</div></div>'


def render_diagram_flow(nodes: List[Dict[str, Any]], caption: str, tag: str = "SVG Nativo") -> str:
    if not nodes:
        return ""
    box_w, box_h, gap, pad_x, y = 148, 68, 42, 10, 18
    total_w = pad_x * 2 + len(nodes) * box_w + (len(nodes) - 1) * gap
    svg_parts = []

    for idx in range(len(nodes) - 1):
        x1 = pad_x + (idx + 1) * box_w + idx * gap
        x2 = x1 + gap - 8
        cy = y + box_h // 2
        svg_parts.append(
            f'<line x1="{x1}" y1="{cy}" x2="{x2}" y2="{cy}" stroke="#a1a1aa" stroke-width="1.75"/>'
            f'<polygon points="{x2},{cy-4} {x2+8},{cy} {x2},{cy+4}" fill="#a1a1aa"/>'
        )

    for idx, node in enumerate(nodes):
        x = pad_x + idx * (box_w + gap)
        cx = x + box_w // 2
        style_kind = node.get("style", "default")
        if style_kind == "accent":
            fill, stroke, title_c, sub_c = "var(--brand-accent-soft)", "var(--brand-accent)", "var(--brand-accent-ink)", "var(--brand-accent-ink)"
        elif style_kind == "dark":
            fill, stroke, title_c, sub_c = "#09090b", "#09090b", "#ffffff", "#a1a1aa"
        else:
            fill, stroke, title_c, sub_c = "#ffffff", "#d4d4d8", "#09090b", "#71717a"

        svg_parts.append(
            f'<rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{cx}" y="{y+27}" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="{title_c}">{_esc(node.get("title", ""))}</text>'
            f'<text x="{cx}" y="{y+46}" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" fill="{sub_c}">{_esc(node.get("subtitle", ""))}</text>'
        )

    svg = (
        f'<svg width="100%" style="max-width: {total_w}px; height: auto;" '
        f'viewBox="0 0 {total_w} 104" xmlns="http://www.w3.org/2000/svg" role="img">'
        f'{"".join(svg_parts)}</svg>'
    )
    return (
        '<figure class="ds-diagram-figure">'
        f'<div class="ds-diagram-canvas">{svg}</div>'
        '<figcaption class="ds-diagram-caption">'
        f'<span>{_esc(caption)}</span>'
        f'<span class="ds-diagram-tag">{_esc(tag)}</span>'
        '</figcaption></figure>'
    )


def render_signoff(columns: List[Dict[str, str]]) -> str:
    cols = []
    for col in columns:
        cols.append(
            '<div class="ds-signoff-col">'
            f'<span class="ds-signoff-role">{_esc(col.get("role", ""))}</span>'
            f'<span class="ds-signoff-name">{_esc(col.get("name", ""))}</span>'
            f'<span class="ds-signoff-meta">{_esc(col.get("meta", ""))}</span>'
            '</div>'
        )
    return f'<div class="ds-signoff">{"".join(cols)}</div>'


def render_feature_grid(items: List[Dict[str, Any]], columns: int = 3) -> str:
    cols = 2 if columns == 2 else 3
    cards = []
    for item in items:
        icon_name = item.get("icon")
        icon_html = (
            f'<div style="color: var(--brand-accent); margin-bottom: 0.5rem;">{render_icon(icon_name, "ds-icon ds-icon-lg")}</div>'
            if icon_name
            else ""
        )
        title = _esc(item.get("title", ""))
        desc = _esc(item.get("description", ""))
        cards.append(
            '<div class="ds-card">'
            f'{icon_html}'
            f'<h4 style="margin-top: 0; margin-bottom: 0.375rem;">{title}</h4>'
            f'<p style="font-size: var(--text-sm); margin: 0;">{desc}</p>'
            '</div>'
        )
    return f'<div class="ds-grid-{cols}">{"".join(cards)}</div>'


def render_links_list(items: List[Dict[str, str]]) -> str:
    lis = []
    for item in items:
        href = _esc(item.get("href", "#"))
        label = _esc(item.get("label", href))
        desc = f' <span class="ds-muted">— {_esc(item["description"])}</span>' if item.get("description") else ""
        lis.append(f'<li><a href="{href}">{label}</a>{desc}</li>')
    return f'<ul>{"".join(lis)}</ul>'


def render_diagram_cascade(steps: List[Dict[str, Any]], caption: str, tag: str = "SVG Nativo") -> str:
    if not steps:
        return ""
    cols = 3
    box_w, box_h = 204, 72
    gap_x, gap_y = 44, 48
    pad_x, pad_y = 14, 16
    rows = (len(steps) + cols - 1) // cols
    total_w = pad_x * 2 + cols * box_w + (cols - 1) * gap_x
    total_h = pad_y * 2 + rows * box_h + (rows - 1) * gap_y

    svg_parts: List[str] = []
    positions: List[tuple] = []

    for idx in range(len(steps)):
        r = idx // cols
        c = idx % cols
        x = pad_x + c * (box_w + gap_x)
        y = pad_y + r * (box_h + gap_y)
        positions.append((x, y, r, c))

    # Conectores entre passos consecutivos
    for idx in range(len(steps) - 1):
        x1, y1, r1, _ = positions[idx]
        x2, y2, r2, _ = positions[idx + 1]
        gate = _esc(steps[idx].get("gate", ""))
        if r1 == r2:
            sx = x1 + box_w
            ex = x2 - 7
            cy = y1 + box_h // 2
            svg_parts.append(
                f'<line x1="{sx}" y1="{cy}" x2="{ex}" y2="{cy}" stroke="#a1a1aa" stroke-width="1.5"/>'
                f'<polygon points="{ex},{cy-3.5} {ex+7},{cy} {ex},{cy+3.5}" fill="#a1a1aa"/>'
            )
            if gate:
                mx = (sx + x2) // 2
                svg_parts.append(
                    f'<text x="{mx}" y="{cy - 8}" text-anchor="middle" font-family="Inter, sans-serif" '
                    f'font-size="8.5" font-weight="600" fill="#71717a">{gate}</text>'
                )
        else:
            # Conector de fim de linha para o início da próxima linha
            sx = x1 + box_w // 2
            sy = y1 + box_h
            ey = y2 - 7
            ex = x2 + box_w // 2
            mid_y = sy + gap_y // 2
            svg_parts.append(
                f'<path d="M {sx} {sy} L {sx} {mid_y} L {ex} {mid_y} L {ex} {ey}" '
                'fill="none" stroke="#a1a1aa" stroke-width="1.5"/>'
                f'<polygon points="{ex-3.5},{ey} {ex},{ey+7} {ex+3.5},{ey}" fill="#a1a1aa"/>'
            )
            if gate:
                mx = (sx + ex) // 2
                svg_parts.append(
                    f'<rect x="{mx - 74}" y="{mid_y - 8}" width="148" height="14" rx="3" fill="#fafafa"/>'
                    f'<text x="{mx}" y="{mid_y + 2}" text-anchor="middle" font-family="Inter, sans-serif" '
                    f'font-size="8.5" font-weight="600" fill="#71717a">{gate}</text>'
                )

    # Caixas das etapas
    for idx, step in enumerate(steps):
        x, y, _, _ = positions[idx]
        cx = x + box_w // 2
        style_kind = step.get("style", "default")
        if style_kind == "accent":
            fill, stroke, title_c, sub_c = "var(--brand-accent-soft)", "var(--brand-accent)", "var(--brand-accent-ink)", "var(--brand-accent-ink)"
        elif style_kind == "dark":
            fill, stroke, title_c, sub_c = "#09090b", "#09090b", "#ffffff", "#a1a1aa"
        else:
            fill, stroke, title_c, sub_c = "#ffffff", "#d4d4d8", "#09090b", "#71717a"

        svg_parts.append(
            f'<rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{cx}" y="{y+29}" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="{title_c}">{_esc(step.get("title", ""))}</text>'
            f'<text x="{cx}" y="{y+48}" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="{sub_c}">{_esc(step.get("subtitle", ""))}</text>'
        )

    svg = (
        f'<svg width="100%" style="max-width: {total_w}px; height: auto;" '
        f'viewBox="0 0 {total_w} {total_h}" xmlns="http://www.w3.org/2000/svg" role="img">'
        f'{"".join(svg_parts)}</svg>'
    )
    return (
        '<figure class="ds-diagram-figure">'
        f'<div class="ds-diagram-canvas">{svg}</div>'
        '<figcaption class="ds-diagram-caption">'
        f'<span>{_esc(caption)}</span>'
        f'<span class="ds-diagram-tag">{_esc(tag)}</span>'
        '</figcaption></figure>'
    )


# =============================================================================
# ORGANISMO: ARCHITECTURE BOARD (GRADE DETERMINÍSTICA ESTILO DRAW.IO EM SVG)
# =============================================================================
ARCH_CATEGORIES: Dict[str, Dict[str, str]] = {
    "client":    {"label": "Cliente / Usuário", "bg": "#f4f4f5", "border": "#d4d4d8", "accent": "#52525b"},
    "edge":      {"label": "Edge & CDN",        "bg": "#f5f3ff", "border": "#ddd6fe", "accent": "#7c3aed"},
    "network":   {"label": "Rede & Balance",    "bg": "#f0f9ff", "border": "#bae6fd", "accent": "#0284c7"},
    "compute":   {"label": "Compute / App",     "bg": "#fff7ed", "border": "#fed7aa", "accent": "#ea580c"},
    "database":  {"label": "Banco de Dados",    "bg": "#eff6ff", "border": "#bfdbfe", "accent": "#2563eb"},
    "cache":     {"label": "Cache em Memória",  "bg": "#fffbeb", "border": "#fde68a", "accent": "#d97706"},
    "storage":   {"label": "Object Storage",    "bg": "#ecfdf5", "border": "#a7f3d0", "accent": "#059669"},
    "messaging": {"label": "Mensageria / Fila", "bg": "#fdf2f8", "border": "#fbcfe8", "accent": "#db2777"},
    "security":  {"label": "Segurança / WAF",   "bg": "#fef2f2", "border": "#fecaca", "accent": "#dc2626"},
}

ARCH_ICONS: Dict[str, str] = {
    "user": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "network": '<rect x="16" y="16" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="9" y="2" width="6" height="6" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3"/><path d="M12 12V8"/>',
    "server": '<rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/><line x1="6" y1="6" x2="6.01" y2="6"/><line x1="6" y1="18" x2="6.01" y2="18"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/>',
    "bolt": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    "bucket": '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
    "queue": '<line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/>',
    "lambda": '<path d="M4 19L10 5l6 14"/><path d="M7 13h6"/>',
}


def _render_arch_fossflow(
    zones: List[Dict[str, Any]],
    nodes: List[Dict[str, Any]],
    edges: List[Dict[str, Any]],
) -> tuple:
    """Renderiza a arquitetura em perspectiva isométrica 3D (2:1) estilo FossFLOW."""
    sx, sy = 104.0, 52.0

    def _iso(c: float, r: float) -> tuple:
        return ((c - r) * sx, (c + r) * sy)

    # Calcular bounding box de todos os elementos para enquadramento automático
    xs: List[float] = []
    ys: List[float] = []
    for z in zones:
        c0, r0 = float(z.get("col", 0)) - 0.38, float(z.get("row", 0)) - 0.38
        c1 = float(z.get("col", 0)) + float(z.get("col_span", 1)) - 0.62
        r1 = float(z.get("row", 0)) + float(z.get("row_span", 1)) - 0.62
        for cc, rr in ((c0, r0), (c1, r0), (c1, r1), (c0, r1)):
            px, py = _iso(cc, rr)
            xs.append(px)
            ys.append(py)
    for n in nodes:
        px, py = _iso(float(n.get("col", 0)), float(n.get("row", 0)))
        xs.extend([px - 75, px + 75])
        ys.extend([py - 55, py + 55])

    min_x, max_x = min(xs or [0]) - 24, max(xs or [400]) + 24
    min_y, max_y = min(ys or [0]) - 24, max(ys or [300]) + 28
    ox, oy = -min_x, -min_y
    total_w = max(400.0, max_x - min_x)
    total_h = max(240.0, max_y - min_y)

    def _p(c: float, r: float) -> tuple:
        px, py = _iso(c, r)
        return (px + ox, py + oy)

    parts: List[str] = [
        '<defs>'
        '<marker id="iso-arrow" viewBox="0 0 10 10" refX="8" refY="5" '
        'markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">'
        '<path d="M 1 1 L 9 5 L 1 9 z" fill="#475569"/>'
        '</marker></defs>'
    ]

    # 1. Zonas isométricas no piso
    for z in zones:
        pad = 0.38 - float(z.get("inset", 0)) * 0.012
        c0 = float(z.get("col", 0)) - pad
        r0 = float(z.get("row", 0)) - pad
        c1 = float(z.get("col", 0)) + float(z.get("col_span", 1)) - 1.0 + pad
        r1 = float(z.get("row", 0)) + float(z.get("row_span", 1)) - 1.0 + pad
        p1, p2, p3, p4 = _p(c0, r0), _p(c1, r0), _p(c1, r1), _p(c0, r1)
        pts = f"{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}"
        zcolor = _esc(z.get("color", "#3b82f6"))
        zfill = _esc(z.get("fill", "#eff6ff"))
        dash = ' stroke-dasharray="5 4"' if z.get("style", "dashed") == "dashed" else ""
        parts.append(
            f'<polygon points="{pts}" fill="{zfill}" fill-opacity="0.55" '
            f'stroke="{zcolor}" stroke-width="1.25"{dash}/>'
        )
        zlabel = _esc(z.get("label", ""))
        if zlabel:
            parts.append(
                f'<text x="{p1[0]:.1f}" y="{p1[1] - 6:.1f}" text-anchor="middle" '
                f'font-family="Inter, sans-serif" font-size="9" font-weight="700" fill="{zcolor}">{zlabel}</text>'
            )

    node_pos: Dict[str, tuple] = {}
    for n in nodes:
        node_pos[str(n.get("id", ""))] = _p(float(n.get("col", 0)), float(n.get("row", 0)))

    # 2. Conexões no plano isométrico
    for e in edges:
        src = node_pos.get(str(e.get("from", "")))
        dst = node_pos.get(str(e.get("to", "")))
        if not src or not dst:
            continue
        x1, y1 = src
        x2, y2 = dst
        dx, dy = x2 - x1, y2 - y1
        dist = max(1.0, (dx * dx + dy * dy) ** 0.5)
        sx1, sy1 = x1 + (dx / dist) * 28, y1 + (dy / dist) * 16
        ex2, ey2 = x2 - (dx / dist) * 32, y2 - (dy / dist) * 18
        dash = ' stroke-dasharray="4 3"' if e.get("style") == "dashed" else ""
        parts.append(
            f'<line x1="{sx1:.1f}" y1="{sy1:.1f}" x2="{ex2:.1f}" y2="{ey2:.1f}" '
            f'stroke="#64748b" stroke-width="1.6" marker-end="url(#iso-arrow)"{dash}/>'
        )
        elabel = _esc(e.get("label", ""))
        if elabel:
            mx, my = (sx1 + ex2) / 2, (sy1 + ey2) / 2
            lw = max(34, len(elabel) * 5.0 + 10)
            parts.append(
                f'<rect x="{mx - lw/2:.1f}" y="{my - 8:.1f}" width="{lw:.1f}" height="15" rx="4" '
                'fill="#ffffff" stroke="#e4e4e7" stroke-width="1"/>'
                f'<text x="{mx:.1f}" y="{my + 3:.1f}" text-anchor="middle" font-family="Inter, sans-serif" '
                f'font-size="8" font-weight="600" fill="#3f3f46">{elabel}</text>'
            )

    # 3. Prismas 3D ordenados por profundidade (col + row)
    sorted_nodes = sorted(nodes, key=lambda n: float(n.get("col", 0)) + float(n.get("row", 0)))
    for n in sorted_nodes:
        cx, cy = node_pos[str(n.get("id", ""))]
        cat = ARCH_CATEGORIES.get(n.get("category", "compute"), ARCH_CATEGORIES["compute"])
        h_prism = 26 if n.get("category") in ("compute", "database") else 18
        w, d = 32, 13
        top_pts = f"{cx:.1f},{cy - d - h_prism:.1f} {cx + w:.1f},{cy - h_prism:.1f} {cx:.1f},{cy + d - h_prism:.1f} {cx - w:.1f},{cy - h_prism:.1f}"
        left_pts = f"{cx - w:.1f},{cy - h_prism:.1f} {cx:.1f},{cy + d - h_prism:.1f} {cx:.1f},{cy + d:.1f} {cx - w:.1f},{cy:.1f}"
        right_pts = f"{cx + w:.1f},{cy - h_prism:.1f} {cx:.1f},{cy + d - h_prism:.1f} {cx:.1f},{cy + d:.1f} {cx + w:.1f},{cy:.1f}"
        title = _esc(n.get("title", ""))
        sub = _esc(n.get("subtitle", ""))
        parts.append(
            f'<polygon points="{top_pts}" fill="{cat["bg"]}" stroke="{cat["accent"]}" stroke-width="1.2"/>'
            f'<polygon points="{left_pts}" fill="{cat["border"]}" stroke="{cat["accent"]}" stroke-width="1.2"/>'
            f'<polygon points="{right_pts}" fill="{cat["accent"]}" fill-opacity="0.72" stroke="{cat["accent"]}" stroke-width="1.2"/>'
            f'<rect x="{cx - 56:.1f}" y="{cy + d + 4:.1f}" width="112" height="26" rx="4" fill="#ffffff" fill-opacity="0.92" stroke="#e4e4e7" stroke-width="0.8"/>'
            f'<text x="{cx:.1f}" y="{cy + d + 15:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" font-weight="700" fill="#09090b">{title}</text>'
            f'<text x="{cx:.1f}" y="{cy + d + 26:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="7.5" fill="#71717a">{sub}</text>'
        )

    return total_w, total_h, "".join(parts), "#f8fafc"


def render_architecture_board(
    cols: int,
    rows: int,
    zones: List[Dict[str, Any]],
    nodes: List[Dict[str, Any]],
    edges: List[Dict[str, Any]],
    caption: str = "",
    tag: str = "Arquitetura • Excalidraw",
    legend: bool = True,
    board_style: str = "excalidraw",
) -> str:
    style_mode = board_style if board_style in {
        "swiss", "d2", "likec4", "fossflow", "reactflow", "excalidraw", "structurizr"
    } else "swiss"

    used_categories: List[str] = []
    for n in nodes:
        cat = n.get("category", "compute")
        if cat in ARCH_CATEGORIES and cat not in used_categories:
            used_categories.append(cat)

    if style_mode == "fossflow":
        total_w, total_h, inner_svg, canvas_bg = _render_arch_fossflow(zones, nodes, edges)
        svg = (
            f'<svg width="100%" style="max-width: {total_w:.0f}px; height: auto;" '
            f'viewBox="0 0 {total_w:.0f} {total_h:.0f}" xmlns="http://www.w3.org/2000/svg" role="img">'
            f'{inner_svg}</svg>'
        )
    else:
        cols = max(1, int(cols))
        rows = max(1, int(rows))
        cell_w, cell_h = 188, 104
        gap_x, gap_y = 56, 48
        pad_x, pad_y = 34, 42
        node_w, node_h = 172, 74

        total_w = pad_x * 2 + cols * cell_w + (cols - 1) * gap_x
        total_h = pad_y * 2 + rows * cell_h + (rows - 1) * gap_y + (26 if style_mode == "reactflow" else 0)

        arrow_color = "#94a3b8" if style_mode == "likec4" else ("#475569" if style_mode == "d2" else ("#3f3f46" if style_mode == "excalidraw" else "#71717a"))
        marker_shape = (
            f'<path d="M 1 1 L 9 5 L 1 9" fill="none" stroke="{arrow_color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
            if style_mode == "excalidraw"
            else f'<path d="M 1 1 L 9 5 L 1 9 z" fill="{arrow_color}"/>'
        )
        svg_parts: List[str] = [
            '<defs>'
            '<marker id="arch-arrow" viewBox="0 0 10 10" refX="8" refY="5" '
            'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
            f'{marker_shape}'
            '</marker>'
            '<filter id="arch-shadow" x="-5%" y="-5%" width="110%" height="115%">'
            '<feDropShadow dx="0" dy="1" stdDeviation="1.5" flood-color="#09090b" flood-opacity="0.06"/>'
            '</filter>'
            '</defs>'
        ]

        # 1. Zonas Lógicas
        for z in zones:
            zc = int(z.get("col", 0))
            zr = int(z.get("row", 0))
            zcs = max(1, int(z.get("col_span", 1)))
            zrs = max(1, int(z.get("row_span", 1)))
            inset = int(z.get("inset", 0))
            zpad = 16 - inset

            zx = pad_x + zc * (cell_w + gap_x) - zpad
            zy = pad_y + zr * (cell_h + gap_y) - zpad
            zw = zcs * cell_w + (zcs - 1) * gap_x + zpad * 2
            zh = zrs * cell_h + (zrs - 1) * gap_y + zpad * 2

            zcolor = _esc(z.get("color", "#64748b"))
            zfill = _esc(z.get("fill", "#f8fafc"))
            zstyle = z.get("style", "dashed")
            dash = ' stroke-dasharray="6 4"' if zstyle == "dashed" else ""
            zlabel = _esc(z.get("label", ""))

            if style_mode == "d2":
                svg_parts.append(
                    f'<rect x="{zx}" y="{zy}" width="{zw}" height="{zh}" rx="4" '
                    f'fill="{zfill}" fill-opacity="0.55" stroke="{zcolor}" stroke-width="1.25"/>'
                    f'<rect x="{zx}" y="{zy}" width="{zw}" height="20" rx="3" '
                    f'fill="{zfill}" stroke="{zcolor}" stroke-width="1.25"/>'
                )
                if zlabel:
                    svg_parts.append(
                        f'<text x="{zx + 10}" y="{zy + 13.5}" font-family="Inter, sans-serif" '
                        f'font-size="9.5" font-weight="700" fill="{zcolor}">{zlabel}</text>'
                    )
            elif style_mode == "likec4":
                svg_parts.append(
                    f'<rect x="{zx}" y="{zy}" width="{zw}" height="{zh}" rx="12" '
                    'fill="#1e293b" fill-opacity="0.45" stroke="#334155" stroke-width="1.25" stroke-dasharray="6 4"/>'
                )
                if zlabel:
                    svg_parts.append(
                        f'<text x="{zx + 12}" y="{zy + 15}" font-family="Inter, sans-serif" '
                        f'font-size="9.5" font-weight="700" fill="#94a3b8">{zlabel}</text>'
                    )
            elif style_mode == "structurizr":
                svg_parts.append(
                    f'<rect x="{zx}" y="{zy}" width="{zw}" height="{zh}" fill="none" '
                    'stroke="#666666" stroke-width="1.25" stroke-dasharray="6 4"/>'
                )
                if zlabel:
                    svg_parts.append(
                        f'<text x="{zx + 10}" y="{zy + zh - 7}" font-family="Inter, sans-serif" '
                        f'font-size="9" font-weight="700" fill="#444444">{zlabel} [Boundary]</text>'
                    )
            elif style_mode == "excalidraw":
                d_zone = (
                    f"M {zx} {zy + 3} Q {zx + zw/2} {zy - 2} {zx + zw} {zy + 2} "
                    f"Q {zx + zw + 2} {zy + zh/2} {zx + zw - 1} {zy + zh} "
                    f"Q {zx + zw/2} {zy + zh + 2} {zx + 1} {zy + zh - 1} "
                    f"Q {zx - 2} {zy + zh/2} {zx} {zy + 3} Z"
                )
                svg_parts.append(
                    f'<path d="{d_zone}" fill="{zfill}" fill-opacity="0.45" '
                    f'stroke="{zcolor}" stroke-width="1.5" stroke-dasharray="8 5"/>'
                )
                if zlabel:
                    svg_parts.append(
                        f'<text x="{zx + 12}" y="{zy + 15}" font-family="\'Patrick Hand\', \'Segoe Print\', \'Comic Sans MS\', cursive" '
                        f'font-size="11.5" font-weight="700" fill="{zcolor}">{zlabel}</text>'
                    )
            else:
                pill_w = max(90, len(zlabel) * 6.2 + 18)
                svg_parts.append(
                    f'<rect x="{zx}" y="{zy}" width="{zw}" height="{zh}" rx="12" '
                    f'fill="{zfill}" fill-opacity="0.55" stroke="{zcolor}" stroke-width="1.25"{dash}/>'
                )
                if zlabel:
                    svg_parts.append(
                        f'<rect x="{zx + 12}" y="{zy - 10}" width="{pill_w:.0f}" height="20" rx="5" '
                        f'fill="#ffffff" stroke="{zcolor}" stroke-width="1"/>'
                        f'<text x="{zx + 21}" y="{zy + 3.5}" font-family="Inter, sans-serif" '
                        f'font-size="9.5" font-weight="700" fill="{zcolor}">{zlabel}</text>'
                    )

        # Mapear geometria de cada nó
        node_geo: Dict[str, Dict[str, float]] = {}
        for n in nodes:
            nid = str(n.get("id", ""))
            nc = int(n.get("col", 0))
            nr = int(n.get("row", 0))
            cx_cell = pad_x + nc * (cell_w + gap_x) + cell_w / 2
            cy_cell = pad_y + nr * (cell_h + gap_y) + cell_h / 2
            node_geo[nid] = {
                "col": nc, "row": nr,
                "x": cx_cell - node_w / 2, "y": cy_cell - node_h / 2,
                "w": node_w, "h": node_h,
                "cx": cx_cell, "cy": cy_cell,
            }

        def _anchor(geo: Dict[str, float], side: str) -> tuple:
            if side == "left":
                return (geo["x"], geo["cy"])
            if side == "right":
                return (geo["x"] + geo["w"], geo["cy"])
            if side == "top":
                return (geo["cx"], geo["y"])
            return (geo["cx"], geo["y"] + geo["h"])

        # 2. Conexões Ortogonais
        used_handles: List[tuple] = []
        for e in edges:
            src = node_geo.get(str(e.get("from", "")))
            dst = node_geo.get(str(e.get("to", "")))
            if not src or not dst:
                continue

            dc = dst["col"] - src["col"]
            dr = dst["row"] - src["row"]
            from_side = e.get("from_side")
            to_side = e.get("to_side")

            if not from_side or not to_side:
                if dr == 0:
                    from_side, to_side = ("right", "left") if dc >= 0 else ("left", "right")
                elif dc == 0:
                    from_side, to_side = ("bottom", "top") if dr >= 0 else ("top", "bottom")
                else:
                    from_side = "right" if dc > 0 else "left"
                    to_side = "top" if dr > 0 else "bottom"

            x1, y1 = _anchor(src, from_side)
            x2, y2 = _anchor(dst, to_side)
            used_handles.append((x1, y1, ARCH_CATEGORIES.get(next((n.get("category", "compute") for n in nodes if str(n.get("id", "")) == str(e.get("from", ""))), "compute"), ARCH_CATEGORIES["compute"])["accent"]))
            used_handles.append((x2, y2, ARCH_CATEGORIES.get(next((n.get("category", "compute") for n in nodes if str(n.get("id", "")) == str(e.get("to", ""))), "compute"), ARCH_CATEGORIES["compute"])["accent"]))

            if from_side in ("right", "left") and to_side in ("left", "right"):
                mx = (x1 + x2) / 2
                d_path = f"M {x1:.1f} {y1:.1f} L {mx:.1f} {y1:.1f} L {mx:.1f} {y2:.1f} L {x2:.1f} {y2:.1f}"
                lx, ly = mx, (y1 + y2) / 2
            elif from_side in ("top", "bottom") and to_side in ("top", "bottom"):
                my = (y1 + y2) / 2
                d_path = f"M {x1:.1f} {y1:.1f} L {x1:.1f} {my:.1f} L {x2:.1f} {my:.1f} L {x2:.1f} {y2:.1f}"
                lx, ly = (x1 + x2) / 2, my
            elif from_side in ("right", "left"):
                d_path = f"M {x1:.1f} {y1:.1f} L {x2:.1f} {y1:.1f} L {x2:.1f} {y2:.1f}"
                lx, ly = (x1 + x2) / 2, y1
            else:
                d_path = f"M {x1:.1f} {y1:.1f} L {x1:.1f} {y2:.1f} L {x2:.1f} {y2:.1f}"
                lx, ly = x1, (y1 + y2) / 2

            is_dashed = (e.get("style") == "dashed") or (style_mode == "structurizr")
            edge_dash = ' stroke-dasharray="4 3"' if is_dashed else ""
            svg_parts.append(
                f'<path d="{d_path}" fill="none" stroke="{arrow_color}" stroke-width="1.5" '
                f'marker-end="url(#arch-arrow)"{edge_dash}/>'
            )

            elabel = _esc(e.get("label", ""))
            if elabel:
                lw = max(36, len(elabel) * 5.2 + 12)
                pill_bg = "#1e293b" if style_mode == "likec4" else "#ffffff"
                pill_bd = "#334155" if style_mode == "likec4" else "#e4e4e7"
                pill_tx = "#e2e8f0" if style_mode == "likec4" else "#3f3f46"
                svg_parts.append(
                    f'<rect x="{lx - lw/2:.1f}" y="{ly - 9:.1f}" width="{lw:.1f}" height="17" rx="4" '
                    f'fill="{pill_bg}" stroke="{pill_bd}" stroke-width="1"/>'
                    f'<text x="{lx:.1f}" y="{ly + 3:.1f}" text-anchor="middle" font-family="Inter, sans-serif" '
                    f'font-size="8.5" font-weight="600" fill="{pill_tx}">{elabel}</text>'
                )

        # 3. Nós / Componentes
        for n in nodes:
            nid = str(n.get("id", ""))
            geo = node_geo[nid]
            nx, ny = geo["x"], geo["y"]
            cat_key = n.get("category", "compute")
            cat = ARCH_CATEGORIES.get(cat_key, ARCH_CATEGORIES["compute"])
            icon_svg = ARCH_ICONS.get(n.get("icon", "server"), ARCH_ICONS["server"])
            title = _esc(n.get("title", ""))
            subtitle = _esc(n.get("subtitle", ""))
            badge_txt = _esc(n.get("badge", ""))

            if style_mode == "d2":
                if cat_key in ("database", "cache", "storage"):
                    rx_c = node_w / 2
                    svg_parts.append(
                        f'<path d="M {nx:.1f} {ny+10:.1f} L {nx:.1f} {ny+node_h-10:.1f} A {rx_c:.1f} 9 0 0 0 {nx+node_w:.1f} {ny+node_h-10:.1f} L {nx+node_w:.1f} {ny+10:.1f} Z" '
                        f'fill="{cat["bg"]}" stroke="{cat["accent"]}" stroke-width="1.5"/>'
                        f'<ellipse cx="{nx+rx_c:.1f}" cy="{ny+10:.1f}" rx="{rx_c:.1f}" ry="9" fill="#ffffff" stroke="{cat["accent"]}" stroke-width="1.5"/>'
                        f'<text x="{nx+rx_c:.1f}" y="{ny+39:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#0f172a">{title}</text>'
                        f'<text x="{nx+rx_c:.1f}" y="{ny+54:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="8.5" fill="#475569">{subtitle}</text>'
                    )
                else:
                    svg_parts.append(
                        f'<rect x="{nx:.1f}" y="{ny:.1f}" width="{node_w}" height="{node_h}" rx="4" '
                        f'fill="{cat["bg"]}" stroke="{cat["accent"]}" stroke-width="1.5"/>'
                        f'<text x="{nx+node_w/2:.1f}" y="{ny+33:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#0f172a">{title}</text>'
                        f'<text x="{nx+node_w/2:.1f}" y="{ny+49:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="8.5" fill="#475569">{subtitle}</text>'
                    )
            elif style_mode == "likec4":
                svg_parts.append(
                    f'<rect x="{nx:.1f}" y="{ny:.1f}" width="{node_w}" height="{node_h}" rx="10" '
                    f'fill="#1e293b" stroke="{cat["accent"]}" stroke-width="1.5"/>'
                    f'<text x="{nx+node_w/2:.1f}" y="{ny+30:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#f8fafc">{title}</text>'
                    f'<text x="{nx+node_w/2:.1f}" y="{ny+46:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="8.5" fill="#94a3b8">{subtitle}</text>'
                    f'<text x="{nx+node_w/2:.1f}" y="{ny+60:.1f}" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="7.5" fill="{cat["accent"]}">[{badge_txt or cat_key}]</text>'
                )
            elif style_mode == "structurizr":
                fill_c4 = "#08427b" if cat_key == "client" else "#438dd5"
                stroke_c4 = "#052e56" if cat_key == "client" else "#2e6295"
                if cat_key in ("database", "cache", "storage"):
                    rx_c = node_w / 2
                    svg_parts.append(
                        f'<path d="M {nx:.1f} {ny+10:.1f} L {nx:.1f} {ny+node_h-10:.1f} A {rx_c:.1f} 9 0 0 0 {nx+node_w:.1f} {ny+node_h-10:.1f} L {nx+node_w:.1f} {ny+10:.1f} Z" '
                        f'fill="{fill_c4}" stroke="{stroke_c4}" stroke-width="1.5"/>'
                        f'<ellipse cx="{nx+rx_c:.1f}" cy="{ny+10:.1f}" rx="{rx_c:.1f}" ry="9" fill="#6aaae8" stroke="{stroke_c4}" stroke-width="1.5"/>'
                    )
                else:
                    svg_parts.append(
                        f'<rect x="{nx:.1f}" y="{ny:.1f}" width="{node_w}" height="{node_h}" rx="4" '
                        f'fill="{fill_c4}" stroke="{stroke_c4}" stroke-width="1.5"/>'
                    )
                c4_type = "[Person]" if cat_key == "client" else f"[Container: {badge_txt or cat_key}]"
                svg_parts.append(
                    f'<text x="{nx+node_w/2:.1f}" y="{ny+31:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#ffffff">{title}</text>'
                    f'<text x="{nx+node_w/2:.1f}" y="{ny+45:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="8" fill="#dbeafe">{c4_type}</text>'
                    f'<text x="{nx+node_w/2:.1f}" y="{ny+59:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="8.5" fill="#ffffff">{subtitle}</text>'
                )
            elif style_mode == "excalidraw":
                d_box = (
                    f"M {nx:.1f} {ny+2:.1f} Q {nx+node_w/2:.1f} {ny-2:.1f} {nx+node_w:.1f} {ny+2:.1f} "
                    f"Q {nx+node_w+2:.1f} {ny+node_h/2:.1f} {nx+node_w-1:.1f} {ny+node_h:.1f} "
                    f"Q {nx+node_w/2:.1f} {ny+node_h+2:.1f} {nx+1:.1f} {ny+node_h-1:.1f} "
                    f"Q {nx-2:.1f} {ny+node_h/2:.1f} {nx:.1f} {ny+2:.1f} Z"
                )
                d_box2 = (
                    f"M {nx+1.2:.1f} {ny+3:.1f} Q {nx+node_w/2:.1f} {ny-0.8:.1f} {nx+node_w-1:.1f} {ny+3:.1f} "
                    f"Q {nx+node_w+1:.1f} {ny+node_h/2:.1f} {nx+node_w-2:.1f} {ny+node_h-1:.1f} "
                    f"Q {nx+node_w/2:.1f} {ny+node_h+1:.1f} {nx+2:.1f} {ny+node_h-2:.1f} "
                    f"Q {nx-1:.1f} {ny+node_h/2:.1f} {nx+1.2:.1f} {ny+3:.1f} Z"
                )
                sketch_font = "'Patrick Hand', 'Segoe Print', 'Comic Sans MS', cursive"
                svg_parts.append(
                    f'<path d="{d_box}" fill="{cat["bg"]}" stroke="{cat["accent"]}" stroke-width="1.65"/>'
                    f'<path d="{d_box2}" fill="none" stroke="{cat["accent"]}" stroke-opacity="0.35" stroke-width="1"/>'
                    f'<g transform="translate({nx + 11:.1f}, {ny + 18:.1f}) scale(0.7)" '
                    f'fill="none" stroke="{cat["accent"]}" stroke-width="2" '
                    f'stroke-linecap="round" stroke-linejoin="round">{icon_svg}</g>'
                    f'<text x="{nx+34:.1f}" y="{ny+31:.1f}" font-family="{sketch_font}" font-size="13" font-weight="700" fill="#18181b">{title}</text>'
                    f'<text x="{nx+34:.1f}" y="{ny+47:.1f}" font-family="{sketch_font}" font-size="10.5" fill="#52525b">{subtitle}</text>'
                )
                if badge_txt:
                    bw = max(32, len(badge_txt) * 5.4 + 10)
                    svg_parts.append(
                        f'<rect x="{nx + node_w - bw - 8:.1f}" y="{ny + node_h - 19:.1f}" width="{bw:.1f}" height="14" rx="4" '
                        f'fill="#ffffff" fill-opacity="0.85" stroke="{cat["accent"]}" stroke-width="0.9" stroke-dasharray="3 2"/>'
                        f'<text x="{nx + node_w - bw/2 - 8:.1f}" y="{ny + node_h - 9:.1f}" text-anchor="middle" '
                        f'font-family="{sketch_font}" font-size="9" font-weight="700" fill="{cat["accent"]}">{badge_txt}</text>'
                    )
            else:
                # Estilo Swiss (padrão) e React Flow
                stroke_w = "1.5" if style_mode == "reactflow" else "1.25"
                stroke_c = cat["accent"] if style_mode == "reactflow" else "#d4d4d8"
                svg_parts.append(
                    f'<rect x="{nx:.1f}" y="{ny:.1f}" width="{node_w}" height="{node_h}" rx="8" '
                    f'fill="#ffffff" stroke="{stroke_c}" stroke-width="{stroke_w}" filter="url(#arch-shadow)"/>'
                )
                if style_mode == "swiss":
                    svg_parts.append(f'<rect x="{nx:.1f}" y="{ny:.1f}" width="{node_w}" height="4" rx="2" fill="{cat["accent"]}"/>')
                ix, iy = nx + 12, ny + 21
                svg_parts.append(
                    f'<rect x="{ix:.1f}" y="{iy:.1f}" width="32" height="32" rx="7" '
                    f'fill="{cat["bg"]}" stroke="{cat["border"]}" stroke-width="1"/>'
                    f'<g transform="translate({ix + 7:.1f}, {iy + 7:.1f}) scale(0.75)" '
                    f'fill="none" stroke="{cat["accent"]}" stroke-width="2" '
                    f'stroke-linecap="round" stroke-linejoin="round">{icon_svg}</g>'
                )
                tx = nx + 52
                svg_parts.append(
                    f'<text x="{tx:.1f}" y="{ny + 34:.1f}" font-family="Inter, sans-serif" '
                    f'font-size="11" font-weight="700" fill="#09090b">{title}</text>'
                    f'<text x="{tx:.1f}" y="{ny + 49:.1f}" font-family="Inter, sans-serif" '
                    f'font-size="9" fill="#71717a">{subtitle}</text>'
                )
                if badge_txt:
                    bw = max(30, len(badge_txt) * 4.8 + 10)
                    svg_parts.append(
                        f'<rect x="{nx + node_w - bw - 8:.1f}" y="{ny + node_h - 19:.1f}" width="{bw:.1f}" height="14" rx="3" '
                        f'fill="{cat["bg"]}" stroke="{cat["border"]}" stroke-width="0.75"/>'
                        f'<text x="{nx + node_w - bw/2 - 8:.1f}" y="{ny + node_h - 9.5:.1f}" text-anchor="middle" '
                        f'font-family="JetBrains Mono, monospace" font-size="7.5" font-weight="600" fill="{cat["accent"]}">{badge_txt}</text>'
                    )

        if style_mode == "reactflow":
            for hx, hy, hc in used_handles:
                svg_parts.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="3.5" fill="{hc}" stroke="#ffffff" stroke-width="1"/>')
            # Controles e MiniMap dinâmico
            svg_parts.append(
                f'<rect x="14" y="{total_h - 32:.1f}" width="76" height="22" rx="4" fill="#ffffff" stroke="#e4e4e7"/>'
                f'<text x="26" y="{total_h - 17:.1f}" font-family="JetBrains Mono, monospace" font-size="10" fill="#52525b">+  -  [ ]</text>'
            )
            mm_w, mm_h = 96.0, 50.0
            mm_x, mm_y = total_w - mm_w - 14, total_h - mm_h - 10
            svg_parts.append(f'<rect x="{mm_x:.1f}" y="{mm_y:.1f}" width="{mm_w}" height="{mm_h}" rx="4" fill="#ffffff" stroke="#d4d4d8"/>')
            for n in nodes:
                geo = node_geo[str(n.get("id", ""))]
                cat = ARCH_CATEGORIES.get(n.get("category", "compute"), ARCH_CATEGORIES["compute"])
                mx = mm_x + 6 + (geo["x"] / total_w) * (mm_w - 12)
                my = mm_y + 6 + (geo["y"] / total_h) * (mm_h - 12)
                svg_parts.append(f'<rect x="{mx:.1f}" y="{my:.1f}" width="12" height="7" rx="1" fill="{cat["accent"]}" fill-opacity="0.75"/>')

        canvas_bg = "#0f172a" if style_mode == "likec4" else ("#fafafa" if style_mode == "reactflow" else "#ffffff")
        svg = (
            f'<svg width="100%" style="max-width: {total_w:.0f}px; height: auto;" '
            f'viewBox="0 0 {total_w:.0f} {total_h:.0f}" xmlns="http://www.w3.org/2000/svg" role="img">'
            f'{"".join(svg_parts)}</svg>'
        )

    legend_html = ""
    if legend and used_categories:
        leg_items = "".join(
            '<div class="ds-diagram-legend-pill">'
            f'<span class="ds-legend-swatch" style="background: {ARCH_CATEGORIES[c]["accent"]};"></span>'
            f'<span>{_esc(ARCH_CATEGORIES[c]["label"])}</span>'
            '</div>'
            for c in used_categories
        )
        legend_html = (
            '<div class="ds-diagram-legend">'
            '<div class="ds-diagram-legend-title">Legenda de Camadas</div>'
            f'<div class="ds-diagram-legend-grid">{leg_items}</div>'
            '</div>'
        )

    canvas_style = f' style="background-color: {canvas_bg};{" background-image: none;" if style_mode in ("d2", "likec4", "excalidraw", "structurizr") else ""}"'
    return (
        '<figure class="ds-diagram-figure">'
        f'<div class="ds-diagram-canvas"{canvas_style}>{svg}</div>'
        f'{legend_html}'
        '<figcaption class="ds-diagram-caption">'
        f'<span>{_esc(caption)}</span>'
        f'<span class="ds-diagram-tag">{_esc(tag)}</span>'
        '</figcaption></figure>'
    )


# =============================================================================
# ORGANISMO: ARCHITECTURE V2 (ELK.JS COMPOUND + ROUGH.JS EXCALIDRAW)
# =============================================================================
ARCH_V2_ROLES: Dict[str, Dict[str, str]] = {
    "actor":    {"label": "Atores / Canais",     "accent": "#3f3f46"},
    "core":     {"label": "Serviços / Core",     "accent": "#2563eb"},
    "data":     {"label": "Dados / Persistência", "accent": "#059669"},
    "event":    {"label": "Eventos / Externos",  "accent": "#d97706"},
    "security": {"label": "Segurança / Gates",   "accent": "#dc2626"},
}


def _collect_v2_roles(nodes: List[Dict[str, Any]], out: List[str]) -> None:
    for n in nodes:
        children = n.get("children")
        if children:
            _collect_v2_roles(children, out)
        else:
            r = n.get("role", "core")
            if r in ARCH_V2_ROLES and r not in out:
                out.append(r)


def render_architecture_v2(block: Dict[str, Any]) -> str:
    spec = {
        "direction": block.get("direction", "AUTO"),
        "hierarchy": block.get("hierarchy", "AUTO"),
        "nodes": block.get("nodes", []),
        "edges": block.get("edges", []),
    }
    spec_json = _esc(json.dumps(spec, ensure_ascii=False))
    caption = block.get("caption", "")
    tag = block.get("tag", "ELK + Rough.js")

    return (
        '<figure class="ds-diagram-figure">'
        f'<div class="ds-diagram-canvas ds-elk-mount" style="background:#ffffff; background-image:none; padding: 0.75rem 0.5rem;" data-arch-spec="{spec_json}"></div>'
        '<figcaption class="ds-diagram-caption">'
        f'<span>{_esc(caption)}</span>'
        f'<span class="ds-diagram-tag">{_esc(tag)}</span>'
        '</figcaption></figure>'
    )


# =============================================================================
# DISPATCHER DECLARATIVO DE BLOCOS
# =============================================================================
def render_block(block: Dict[str, Any]) -> str:
    btype = block.get("type", "paragraph")

    if btype == "paragraph":
        return f'<p>{_esc(block.get("text", ""))}</p>'

    if btype == "subheading":
        return f'<h3>{_esc(block.get("text", ""))}</h3>'

    if btype == "list":
        tag = "ol" if block.get("ordered") else "ul"
        items = "".join(f'<li>{_esc(i)}</li>' for i in block.get("items", []))
        return f'<{tag}>{items}</{tag}>'

    if btype == "kpi_grid":
        return render_kpi_grid(block.get("items", []))

    if btype == "callout":
        return render_callout(block.get("variant", "info"), block.get("title", ""), block.get("body", ""))

    if btype == "decision":
        return render_decision(
            title=block.get("title", ""),
            status=block.get("status", "Aprovado"),
            decision=block.get("decision", ""),
            rationale=block.get("rationale", ""),
            owner=block.get("owner", ""),
            date=block.get("date", ""),
            status_variant=block.get("status_variant", "accent"),
        )

    if btype == "kv_grid":
        return render_kv_grid(block.get("items", []))

    if btype == "stat_bar":
        return render_stat_bar(block.get("items", []))

    if btype == "code_block":
        return render_code_block(block.get("code", ""), block.get("filename", ""), block.get("language", ""))

    if btype == "table":
        return render_table(block.get("columns", []), block.get("rows", []))

    if btype == "comparison":
        return render_comparison(block.get("left", {}), block.get("right", {}))

    if btype == "bar_chart":
        return render_bar_chart(block.get("title", ""), block.get("subtitle", ""), block.get("items", []))

    if btype == "stacked_bar":
        return render_stacked_bar(
            block.get("title", ""),
            block.get("subtitle", ""),
            block.get("segments", []),
            block.get("note", ""),
        )

    if btype == "timeline":
        return render_timeline(block.get("events", []))

    if btype == "diagram_flow":
        return render_diagram_flow(block.get("nodes", []), block.get("caption", ""), block.get("tag", "SVG Nativo"))

    if btype == "diagram_cascade":
        return render_diagram_cascade(block.get("steps", []), block.get("caption", ""), block.get("tag", "SVG Nativo"))

    if btype == "architecture_board":
        return render_architecture_board(
            cols=block.get("cols", 4),
            rows=block.get("rows", 3),
            zones=block.get("zones", []),
            nodes=block.get("nodes", []),
            edges=block.get("edges", []),
            caption=block.get("caption", ""),
            tag=block.get("tag", "Arquitetura • Excalidraw"),
            legend=block.get("legend", True),
            board_style=block.get("board_style", "excalidraw"),
        )

    if btype == "architecture_v2":
        return render_architecture_v2(block)

    if btype == "feature_grid":
        return render_feature_grid(block.get("items", []), block.get("columns", 3))

    if btype == "links_list":
        return render_links_list(block.get("items", []))

    if btype == "checklist":
        return f'<div class="ds-card">{render_checklist(block.get("items", []))}</div>'

    if btype == "signoff":
        return render_signoff(block.get("columns", []))

    if btype == "grid_2":
        children = "".join(render_block(c) for c in block.get("children", []))
        return f'<div class="ds-grid-2">{children}</div>'

    if btype == "page_break":
        return '<div class="page-break"></div>'

    return ""
