"""Identidade visual. Único lugar com cores e estilo de eixos.

ATENÇÃO: os valores hexadecimais abaixo são PROVISÓRIOS. Substitua-os pelos
tokens reais do design system do Stitch (azul-marinho, verde-água e laranja
de alerta); o restante do código lê apenas estas constantes.
"""

from __future__ import annotations

import plotly.graph_objects as go

NAVY = "#0B2545"      # série principal, linhas de dados
TEAL = "#13A89E"      # linha central, curva normal
ALERT = "#F28C28"     # limites de controle/especificação e pontos fora
GRID = "#E3E8EE"
BACKGROUND = "#FFFFFF"


def style_axes(fig: go.Figure) -> go.Figure:
    """Aplica fundo, grade e linhas de eixo padronizados."""
    fig.update_layout(
        plot_bgcolor=BACKGROUND,
        paper_bgcolor=BACKGROUND,
        font={"color": NAVY},
        margin={"l": 60, "r": 90, "t": 70, "b": 50},
        showlegend=False,
    )
    fig.update_xaxes(showgrid=True, gridcolor=GRID, showline=True, linecolor=NAVY)
    fig.update_yaxes(showgrid=True, gridcolor=GRID, showline=True, linecolor=NAVY)
    return fig


def padded_range(values: list[float], fraction: float = 0.08) -> list[float]:
    """Intervalo que contém todos os valores, com folga nas pontas."""
    low, high = min(values), max(values)
    pad = (high - low) * fraction or abs(high) * fraction or 1.0
    return [low - pad, high + pad]
