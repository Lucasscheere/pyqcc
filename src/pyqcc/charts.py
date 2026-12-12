"""Construção das figuras Plotly. Todas as funções RETORNAM a figura.

Nenhuma delas chama ``fig.show()``: exibir, salvar ou incorporar a figura é
decisão de quem usa a biblioteca.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from . import _theme as theme
from ._validation import validate_spec_limits, validate_subgroups
from .calculations import capability_indices, summarize_subgroups


def _add_limit_lines(
    fig: go.Figure, *, lcl: float, center: float, ucl: float, col: int
) -> None:
    for y, label, color, dash, position in (
        (ucl, "LSC", theme.ALERT, "dash", "top right"),
        (center, "LC", theme.TEAL, "solid", "top right"),
        (lcl, "LIC", theme.ALERT, "dash", "bottom right"),
    ):
        fig.add_hline(
            y=y,
            row=1,
            col=col,
            line_color=color,
            line_dash=dash,
            line_width=1.5,
            annotation_text=f"{label} {y:.3g}",
            annotation_position=position,
            annotation_font_color=color,
        )


def _add_series(
    fig: go.Figure, y: pd.Series, *, lcl: float, ucl: float, name: str, col: int
) -> None:
    x = list(range(1, len(y) + 1))
    out_of_control = (y > ucl) | (y < lcl)
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y.to_numpy(),
            mode="lines+markers",
            name=name,
            line={"color": theme.NAVY, "width": 1.5},
            marker={
                "size": [10 if flag else 7 for flag in out_of_control],
                "color": [theme.ALERT if flag else theme.NAVY for flag in out_of_control],
            },
        ),
        row=1,
        col=col,
    )


def xbar_r_chart(data: pd.DataFrame) -> go.Figure:
    """Cartas X-barra e R, lado a lado, com limites de controle.

    Pontos fora dos limites são destacados na cor de alerta. O eixo Y sempre
    inclui esses pontos (nunca é cortado nos limites).
    """
    s = summarize_subgroups(data)

    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Carta X-barra", "Carta R"),
        horizontal_spacing=0.08,
    )

    _add_series(fig, s.means, lcl=s.xbar_lcl, ucl=s.xbar_ucl, name="Média", col=1)
    _add_limit_lines(fig, lcl=s.xbar_lcl, center=s.xbar_center, ucl=s.xbar_ucl, col=1)

    _add_series(fig, s.ranges, lcl=s.r_lcl, ucl=s.r_ucl, name="Amplitude", col=2)
    _add_limit_lines(fig, lcl=s.r_lcl, center=s.r_center, ucl=s.r_ucl, col=2)

    theme.style_axes(fig)
    fig.update_xaxes(title_text="Subgrupo", dtick=None)
    fig.update_yaxes(
        title_text="Média",
        range=theme.padded_range(
            [*s.means.tolist(), s.xbar_lcl, s.xbar_ucl, s.xbar_center]
        ),
        row=1,
        col=1,
    )
    fig.update_yaxes(
        title_text="Amplitude",
        range=theme.padded_range(
            [*s.ranges.tolist(), s.r_lcl, s.r_ucl, s.r_center, 0.0]
        ),
        row=1,
        col=2,
    )
    return fig


def capability_chart(data: pd.DataFrame, lsl: float, usl: float) -> go.Figure:
    """Histograma com curva normal e limites de especificação.

    Raises:
        InvalidDataError, InvalidSpecificationError, ZeroVariationError:
            as mesmas de :func:`pyqcc.capability_indices`. Sem variação não
            há curva normal a desenhar.
    """
    values = validate_subgroups(data)
    lower, upper = validate_spec_limits(lsl, usl)
    # Também valida a ausência de variação (levanta ZeroVariationError).
    stats = capability_indices(values, lower, upper)

    flat = values.to_numpy().ravel()
    n_bins = max(5, len(np.histogram_bin_edges(flat, bins="auto")) - 1)
    x_range = theme.padded_range([float(flat.min()), float(flat.max()), lower, upper])
    x_curve = np.linspace(x_range[0], x_range[1], 200)
    sigma, mean = stats["sigma_overall"], stats["mean"]
    pdf = np.exp(-((x_curve - mean) ** 2) / (2 * sigma**2)) / (
        sigma * np.sqrt(2 * np.pi)
    )

    fig = go.Figure()
    fig.add_trace(
        go.Histogram(
            x=flat,
            histnorm="probability density",
            nbinsx=n_bins,
            marker={"color": theme.NAVY},
            opacity=0.55,
            name="Medições",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_curve,
            y=pdf,
            mode="lines",
            line={"color": theme.TEAL, "width": 3},
            name="Distribuição normal",
        )
    )

    for x, label, color, dash in (
        (lower, f"LIE {lower:g}", theme.ALERT, "solid"),
        (upper, f"LSE {upper:g}", theme.ALERT, "solid"),
        (mean, f"Média {mean:.3g}", theme.TEAL, "dot"),
    ):
        fig.add_vline(
            x=x,
            line_color=color,
            line_dash=dash,
            line_width=2,
            annotation_text=label,
            annotation_position="top",
            annotation_font_color=color,
        )

    theme.style_axes(fig)
    fig.update_layout(
        title="Capacidade do processo",
        xaxis_title="Valor da medição",
        yaxis_title="Densidade",
        bargap=0.05,
    )
    fig.update_xaxes(range=x_range)
    return fig
