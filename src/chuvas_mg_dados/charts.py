"""Gráficos SVG puros (sem CDN, sem JS, sem fonte externa).

Identidade própria do projeto: papel de caderno de campo (#F7F3EA),
verde-serra (#166534) para a chuva e vermelho-tijolo (#B91C1C) para a
emergência. Todo texto interpolado passa por escape HTML.
"""
from __future__ import annotations

import html

VERDE = "#166534"
VERDE_CLARO = "#4ADE80"
TIJOLO = "#B91C1C"
TINTA = "#1C1917"
CINZA = "#78716C"
GRADE = "#E7E0D2"


def esc(valor) -> str:
    return html.escape(str(valor), quote=True)


def _fmt(valor: float) -> str:
    return f"{valor:,.0f}".replace(",", ".")


def grafico_barras(itens: list[dict], chave_rotulo: str, chave_valor: str,
                   cor: str = VERDE, largura: int = 880, altura: int = 320,
                   sufixo: str = "") -> str:
    """Barras verticais com rótulo e valor; itens já vêm ordenados."""
    if not itens:
        return "<p>Sem dados.</p>"
    margem_t, margem_b, margem_l = 34, 52, 14
    area_h = altura - margem_t - margem_b
    maximo = max(float(i[chave_valor]) for i in itens) or 1
    passo = (largura - 2 * margem_l) / len(itens)
    largura_barra = min(72, passo * 0.62)
    partes = [f'<svg viewBox="0 0 {largura} {altura}" role="img" '
              f'aria-label="Gráfico de barras" xmlns:xlink="urn:svg">']
    # grade horizontal (4 linhas)
    for fracao in (0.25, 0.5, 0.75, 1.0):
        y = margem_t + area_h * (1 - fracao)
        partes.append(f'<line x1="{margem_l}" y1="{y:.1f}" x2="{largura - margem_l}" '
                      f'y2="{y:.1f}" stroke="{GRADE}" stroke-width="1"/>')
    for idx, item in enumerate(itens):
        valor = float(item[chave_valor])
        h = area_h * valor / maximo
        x = margem_l + passo * idx + (passo - largura_barra) / 2
        y = margem_t + area_h - h
        rotulo = esc(item[chave_rotulo])
        partes.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{largura_barra:.1f}" height="{h:.1f}" '
            f'rx="4" fill="{cor}"><title>{rotulo}: {_fmt(valor)}{esc(sufixo)}</title></rect>')
        partes.append(
            f'<text x="{x + largura_barra / 2:.1f}" y="{y - 8:.1f}" text-anchor="middle" '
            f'font-size="14" font-weight="700" fill="{TINTA}">{_fmt(valor)}{esc(sufixo)}</text>')
        partes.append(
            f'<text x="{x + largura_barra / 2:.1f}" y="{margem_t + area_h + 22:.1f}" '
            f'text-anchor="middle" font-size="12" fill="{CINZA}">{rotulo}</text>')
    partes.append("</svg>")
    return "".join(partes).replace(' xmlns:xlink="urn:svg"', "")


def grafico_barras_horizontais(itens: list[dict], chave_rotulo: str, chave_valor: str,
                               cor: str = TIJOLO, largura: int = 880) -> str:
    """Barras horizontais (ranking por região)."""
    if not itens:
        return "<p>Sem dados.</p>"
    altura_linha, margem_l, margem_r = 34, 210, 70
    altura = altura_linha * len(itens) + 16
    maximo = max(float(i[chave_valor]) for i in itens) or 1
    area_w = largura - margem_l - margem_r
    partes = [f'<svg viewBox="0 0 {largura} {altura}" role="img" aria-label="Ranking">']
    for idx, item in enumerate(itens):
        valor = float(item[chave_valor])
        y = 8 + idx * altura_linha
        w = area_w * valor / maximo
        rotulo = esc(item[chave_rotulo])
        partes.append(
            f'<text x="{margem_l - 10}" y="{y + 19}" text-anchor="end" font-size="13" '
            f'fill="{TINTA}">{rotulo}</text>')
        partes.append(
            f'<rect x="{margem_l}" y="{y + 4}" width="{w:.1f}" height="20" rx="4" '
            f'fill="{cor}"><title>{rotulo}: {_fmt(valor)}</title></rect>')
        partes.append(
            f'<text x="{margem_l + w + 8:.1f}" y="{y + 19}" font-size="13" '
            f'font-weight="700" fill="{TINTA}">{_fmt(valor)}</text>')
    partes.append("</svg>")
    return "".join(partes)
