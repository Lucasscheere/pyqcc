from __future__ import annotations

import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from . import _theme as theme
from ._validation import validate_spec_limits, validate_subgroups
from .calculations import capability_indices, summarize_subgroups

# Geometria das cartas de controle (px): área de plotagem de 188 px de altura,
# como no design (SVG de 240 px com margens de 20 e 32).
_CTRL_PLOT_H = 188
_CTRL_MARGIN = {"l": 52, "r": 20, "t": 84, "b": 56}
_CTRL_HEIGHT = _CTRL_MARGIN["t"] + _CTRL_PLOT_H + _CTRL_MARGIN["b"]

# Geometria do histograma: área de plotagem de 220 px (SVG de 280 px).
_CAP_PLOT_H = 220
_CAP_MARGIN = {"l": 48, "r": 24, "t": 96, "b": 56}
_CAP_HEIGHT = _CAP_MARGIN["t"] + _CAP_PLOT_H + _CAP_MARGIN["b"]


# --------------------------------------------------------------------------- #
# Cartas de controle (X-barra e R): duas figuras independentes
# --------------------------------------------------------------------------- #
def _subgroup_ticks(count: int) -> list[int]:
    """Subgrupos rotulados no eixo X: de 2 em 2, sempre incluindo o último."""
    step = 2 if count <= 30 else math.ceil(count / 15)
    ticks = list(range(1, count + 1, step))
    if ticks[-1] != count:
        ticks.append(count)
    return ticks


def _control_chart(
    p: theme.Palette,
    *,
    title: str,
    quantity: str,
    values: pd.Series,
    lcl: float,
    center: float,
    ucl: float,
    floor: float | None = None,
) -> go.Figure:
    """Uma carta de controle: série, LC, LSC / LIC e pontos fora de controle."""
    fig = go.Figure()
    n_points = len(values)
    x = list(range(1, n_points + 1))
    out = ((values > ucl) | (values < lcl)).to_numpy()

    # Limites e linha central, de ponta a ponta da área de plotagem. São
    # traços (e não shapes) para ficarem sempre atrás dos pontos da série.
    for y, color, width, dash in (
        (ucl, p.limits, theme.LINE_LIMITS, theme.DASH_LIMITS),
        (lcl, p.limits, theme.LINE_LIMITS, theme.DASH_LIMITS),
        (center, p.center, theme.LINE_CENTER, "solid"),
    ):
        fig.add_trace(
            go.Scatter(
                x=[1, n_points],
                y=[y, y],
                mode="lines",
                showlegend=False,
                hoverinfo="skip",
                cliponaxis=False,
                line={"color": color, "width": width, "dash": dash},
            )
        )

    fig.add_trace(
        go.Scatter(
            x=x,
            y=values.to_numpy(),
            mode="lines+markers",
            name=quantity,
            showlegend=False,
            cliponaxis=False,  # pontos nas pontas não são cortados
            line={"color": p.series, "width": theme.LINE_SERIES},
            marker={
                # Tamanho por ponto faz o Plotly tratar o gráfico como de bolhas
                # e aplicar opacidade 0,7; a opacidade explícita evita isso.
                "opacity": 1,
                "size": [theme.MARKER_SIZE_ALERT if f else theme.MARKER_SIZE for f in out],
                "color": [p.alert if f else p.series for f in out],
                "line": {"color": p.surface, "width": theme.MARKER_OUTLINE},
            },
            customdata=[["Fora de controle" if f else "Sob controle"] for f in out],
            hovertemplate=(
                "Subgrupo #%{x}<br>" + quantity + ": %{y:.3f}<br>"
                "%{customdata[0]}<extra></extra>"
            ),
        )
    )

    # Legenda técnica do design: Série, LC, LSC / LIC e Fora de controle.
    for name, mode, line, marker in (
        ("Série", "lines", {"color": p.series, "width": theme.LINE_SERIES}, None),
        ("LC", "lines", {"color": p.center, "width": theme.LINE_CENTER}, None),
        (
            "LSC / LIC",
            "lines",
            {"color": p.limits, "width": theme.LINE_LIMITS, "dash": theme.DASH_LIMITS},
            None,
        ),
        ("Fora de controle", "markers", None, {"size": 10, "color": p.alert}),
    ):
        fig.add_trace(
            go.Scatter(
                x=[None],
                y=[None],
                mode=mode,
                name=name,
                line=line,
                marker=marker,
                hoverinfo="skip",
                showlegend=True,
            )
        )

    theme.apply_base_layout(fig, p, height=_CTRL_HEIGHT, margin=_CTRL_MARGIN)
    theme.style_axes(fig, p)

    # Eixo Y: 5 marcas igualmente espaçadas sobre o intervalo com folga.
    y_low, y_high = theme.padded_range([*values.tolist(), lcl, center, ucl])
    if floor is not None:
        y_low = max(y_low, floor)
    tick_values, tick_text = theme.linear_ticks(y_low, y_high, 5)
    decimals = max(len(t.split(".")[1]) if "." in t else 0 for t in tick_text)
    fig.update_yaxes(
        range=[y_low, y_high], tickvals=tick_values, ticktext=tick_text, automargin=True
    )
    fig.update_xaxes(
        range=[1, n_points],
        tickvals=_subgroup_ticks(n_points),
        title_text="Subgrupo",
        title_standoff=8,
    )

    # Título e resumo numérico (LSC / LC / LIC) acima do gráfico.
    summary = "\u00a0\u00a0\u00a0".join(
        f"{label}: {theme.format_number(v, decimals)}"
        for label, v in (("LSC", ucl), ("LC", center), ("LIC", lcl))
    )
    fig.add_annotation(
        theme.annotation(
            f"<b>{title}</b>",
            x=0,
            yshift=30,
            text_font=theme.font(theme.FONT_BODY, theme.SIZE_LABEL_MD, p.text_primary),
        )
    )
    fig.add_annotation(
        theme.annotation(
            summary,
            x=0,
            yshift=12,
            text_font=theme.font(theme.FONT_MONO, theme.SIZE_MONO_SM, p.text_secondary),
        )
    )
    fig.update_layout(
        legend={
            "x": 0,
            "xanchor": "left",
            "y": 1 + 58 / _CTRL_PLOT_H,
            "yanchor": "bottom",
        }
    )
    return fig


def xbar_chart(data: pd.DataFrame, *, dark: bool = False) -> go.Figure:
    """Carta X-barra (médias dos subgrupos) com limites de controle.

    Pontos fora dos limites são destacados na cor de alerta, e o eixo Y
    sempre os inclui (nunca é cortado nos limites). Com ``dark=True`` usa a
    paleta do modo escuro do design.
    """
    s = summarize_subgroups(data)
    return _control_chart(
        theme.get_palette(dark),
        title="Carta X-barra (Média)",
        quantity="Média",
        values=s.means,
        lcl=s.xbar_lcl,
        center=s.xbar_center,
        ucl=s.xbar_ucl,
    )


def r_chart(data: pd.DataFrame, *, dark: bool = False) -> go.Figure:
    """Carta R (amplitudes dos subgrupos) com limites de controle.

    Figura independente da carta X-barra. O eixo Y nunca fica abaixo de zero,
    pois a amplitude não é negativa.
    """
    s = summarize_subgroups(data)
    return _control_chart(
        theme.get_palette(dark),
        title="Carta R (Amplitude)",
        quantity="Amplitude",
        values=s.ranges,
        lcl=s.r_lcl,
        center=s.r_center,
        ucl=s.r_ucl,
        floor=0.0,
    )


# --------------------------------------------------------------------------- #
# Capacidade do processo
# --------------------------------------------------------------------------- #
def _normal_pdf(x: np.ndarray, mean: float, sigma: float) -> np.ndarray:
    return np.exp(-0.5 * ((x - mean) / sigma) ** 2) / (sigma * math.sqrt(2 * math.pi))


def capability_chart(
    data: pd.DataFrame, lsl: float, usl: float, *, dark: bool = False
) -> go.Figure:
    """Histograma com curvas normais (σ dentro e σ global) e LIE / LSE.

    Raises:
        InvalidDataError, InvalidSpecificationError, ZeroVariationError:
            as mesmas de :func:`pyqcc.capability_indices`. Sem variação não
            há curva normal a desenhar.
    """
    p = theme.get_palette(dark)
    values = validate_subgroups(data)
    lower, upper = validate_spec_limits(lsl, usl)
    # Também valida a ausência de variação (levanta ZeroVariationError).
    stats = capability_indices(values, lower, upper)

    flat = values.to_numpy().ravel()
    mean = stats["mean"]
    sigma_within, sigma_overall = stats["sigma_within"], stats["sigma_overall"]

    # Eixo X: contém as especificações, ±3,6 σ e todos os dados.
    x_min = min(lower, mean - 3.6 * sigma_overall, float(flat.min()))
    x_max = max(upper, mean + 3.6 * sigma_overall, float(flat.max()))

    edges = np.linspace(x_min, x_max, theme.HISTOGRAM_BINS + 1)
    counts, _ = np.histogram(flat, bins=edges)
    bin_width = edges[1] - edges[0]
    density = counts / (flat.size * bin_width)
    centers = (edges[:-1] + edges[1:]) / 2

    x_curve = np.linspace(x_min, x_max, 101)
    pdf_within = _normal_pdf(x_curve, mean, sigma_within)
    pdf_overall = _normal_pdf(x_curve, mean, sigma_overall)
    y_max = max(density.max(), pdf_within.max(), pdf_overall.max(), 0.01) * 1.15

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=centers,
            y=density,
            width=bin_width,
            name="Histograma",
            marker={
                "color": theme.with_alpha(p.series, theme.BAR_OPACITY),
                # A borda na cor do fundo cria o espaço entre as barras.
                "line": {"color": p.background, "width": theme.BAR_GAP},
            },
            customdata=np.column_stack([edges[:-1], edges[1:], counts]),
            hovertemplate=(
                "Faixa: %{customdata[0]:.2f}–%{customdata[1]:.2f}<br>"
                "Amostras: %{customdata[2]:.0f}<extra></extra>"
            ),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_curve,
            y=pdf_within,
            mode="lines",
            name="Normal (σ dentro)",
            line={"color": p.center, "width": theme.LINE_CURVE_WITHIN},
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_curve,
            y=pdf_overall,
            mode="lines",
            name="Normal (σ global)",
            line={
                "color": p.limits,
                "width": theme.LINE_CURVE_OVERALL,
                "dash": theme.DASH_OVERALL,
            },
            hoverinfo="skip",
        )
    )

    mono_label = theme.SIZE_MONO_AXIS
    spec_decimals = max(theme.natural_decimals(lower), theme.natural_decimals(upper))
    for x, label, color, width, dash, bold in (
        (lower, f"LIE ({theme.format_number(lower, spec_decimals)})", p.alert,
         theme.LINE_SPEC, theme.DASH_SPEC, True),
        (upper, f"LSE ({theme.format_number(upper, spec_decimals)})", p.alert,
         theme.LINE_SPEC, theme.DASH_SPEC, True),
        (mean, f"Média ({theme.format_number(mean, spec_decimals)})", p.center,
         theme.LINE_TARGET, theme.DASH_TARGET, False),
    ):
        fig.add_trace(
            go.Scatter(
                x=[x, x],
                y=[0, y_max],
                mode="lines",
                showlegend=False,
                hoverinfo="skip",
                line={"color": color, "width": width, "dash": dash},
            )
        )
        fig.add_annotation(
            theme.annotation(
                f"<b>{label}</b>" if bold else label,
                x=x,
                xref="x",
                xanchor="center",
                yshift=7,
                text_font=theme.font(theme.FONT_MONO, mono_label, color),
            )
        )

    # Título e subtítulo (headline-sm e label-md do design).
    fig.add_annotation(
        theme.annotation(
            "<b>Capacidade do Processo</b>",
            x=0,
            yshift=44,
            text_font=theme.font(
                theme.FONT_HEADLINE, theme.SIZE_HEADLINE_SM, p.text_primary
            ),
        )
    )
    fig.add_annotation(
        theme.annotation(
            "Histograma, curvas normais ajustadas e limites de especificação (LIE / LSE)",
            x=0,
            yshift=24,
            text_font=theme.font(theme.FONT_BODY, theme.SIZE_LABEL_MD, p.text_secondary),
        )
    )

    theme.apply_base_layout(fig, p, height=_CAP_HEIGHT, margin=_CAP_MARGIN)
    theme.style_axes(fig, p)

    x_ticks, x_text = theme.linear_ticks(x_min, x_max, 6)
    fig.update_xaxes(
        range=[x_min, x_max],
        tickvals=x_ticks,
        ticktext=x_text,
        title_text="Valor da medição",
        title_standoff=8,
    )
    # Eixo Y: só a grade (4 linhas), sem rótulos, como no design.
    fig.update_yaxes(
        range=[0, y_max],
        tickvals=[t * y_max for t in (0, 0.33, 0.66, 1)],
        showticklabels=False,
    )
    fig.update_layout(
        bargap=0,
        legend={
            "x": 1,
            "xanchor": "right",
            "y": 1 + 62 / _CAP_PLOT_H,
            "yanchor": "bottom",
        },
    )
    return fig
