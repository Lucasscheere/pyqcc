from __future__ import annotations

import math
from dataclasses import dataclass

import plotly.graph_objects as go


# --------------------------------------------------------------------------- #
# Cores (tokens semânticos)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Palette:
    background: str      # color.background  : fundo do gráfico
    surface: str         # color.surface     : contorno dos pontos
    text_primary: str    # color.text.primary
    text_secondary: str  # color.text.secondary : rótulos de eixos
    border: str          # color.border.default : grade e divisores
    series: str          # color.chart.series   : dados do processo
    center: str          # color.chart.center   : linha central (LC)
    limits: str          # color.chart.limits   : LSC / LIC
    alert: str           # color.feedback.alert : fora de controle / LIE, LSE


LIGHT = Palette(
    background="#F8FAFC",
    surface="#FFFFFF",
    text_primary="#0F2942",
    text_secondary="#475569",
    border="#E2E8F0",
    series="#008080",
    center="#0F2942",
    limits="#64748B",
    alert="#E85D04",
)

DARK = Palette(
    background="#091522",
    surface="#112236",
    text_primary="#F8FAFC",
    text_secondary="#94A3B8",
    border="#1E3A5F",
    series="#2DD4BF",
    center="#93C5FD",
    limits="#94A3B8",
    alert="#FB923C",
)


def get_palette(dark: bool = False) -> Palette:
    return DARK if dark else LIGHT


def with_alpha(hex_color: str, alpha: float) -> str:
    """Converte ``#RRGGBB`` em ``rgba(r, g, b, alpha)``."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r}, {g}, {b}, {alpha})"


# --------------------------------------------------------------------------- #
# Tipografia
# As famílias seguem o design; as fontes só aparecem se estiverem instaladas
# (ou carregadas pela página que incorpora o gráfico). Sem elas, vale a
# próxima da lista.
# --------------------------------------------------------------------------- #
FONT_HEADLINE = "'Space Grotesk', Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
FONT_BODY = "Inter, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

SIZE_HEADLINE_SM = 18   # headline-sm (títulos)
SIZE_LABEL_MD = 14      # label-md / label-lg
SIZE_LABEL_SM = 12      # label-sm (legenda, títulos de eixo)
SIZE_MONO_SM = 12       # mono-sm (resumos numéricos)
SIZE_MONO_AXIS = 11     # rótulos de eixo e das linhas (os gráficos do design)


def font(family: str, size: int, color: str) -> dict:
    return {"family": family, "size": size, "color": color}


# --------------------------------------------------------------------------- #
# Medidas dos gráficos (px), conforme as telas do design
# --------------------------------------------------------------------------- #
LINE_SERIES = 2.0        # polilinha dos dados
LINE_CENTER = 1.75       # linha central
LINE_LIMITS = 1.5        # LSC / LIC
LINE_SPEC = 2.0          # LIE / LSE
LINE_CURVE_WITHIN = 2.5  # curva normal (σ dentro)
LINE_CURVE_OVERALL = 2.0 # curva normal (σ global)
LINE_TARGET = 1.25       # linha da média

DASH_LIMITS = "5px,4px"
DASH_SPEC = "5px,4px"
DASH_OVERALL = "6px,4px"
DASH_TARGET = "2px,3px"

MARKER_SIZE = 8          # raio 4
MARKER_SIZE_ALERT = 11   # raio 5,5
MARKER_OUTLINE = 1.5
BAR_OPACITY = 0.9
BAR_GAP = 3              # 1,5 px de cada lado
HISTOGRAM_BINS = 14
GRID_WIDTH = 1


# --------------------------------------------------------------------------- #
# Números
# --------------------------------------------------------------------------- #
def decimals_for(step: float) -> int:
    """Casas decimais (2 a 6) que distinguem valores separados por ``step``."""
    if not math.isfinite(step) or step <= 0:
        return 2
    return int(min(6, max(2, -math.floor(math.log10(step)))))


def format_number(value: float, decimals: int = 2) -> str:
    text = f"{value:.{decimals}f}"
    # Evita "-0.00".
    return text[1:] if text.startswith("-") and float(text) == 0 else text


def natural_decimals(value: float) -> int:
    """Menor número de casas (2 a 4) que representa ``value`` sem perda."""
    for d in (2, 3, 4):
        if abs(round(value, d) - value) < 1e-9:
            return d
    return 4


def padded_range(values: list[float], fraction: float = 0.15) -> list[float]:
    """Intervalo que contém todos os valores, com folga de 15 % (design)."""
    low, high = min(values), max(values)
    pad = (high - low) * fraction or 0.1
    return [low - pad, high + pad]


def linear_ticks(low: float, high: float, count: int) -> tuple[list[float], list[str]]:
    """``count`` marcas igualmente espaçadas, de ``low`` a ``high``."""
    step = (high - low) / (count - 1)
    values = [low + i * step for i in range(count)]
    decimals = decimals_for(step)
    return values, [format_number(v, decimals) for v in values]


# --------------------------------------------------------------------------- #
# Aplicação ao Plotly
# --------------------------------------------------------------------------- #
def apply_base_layout(
    fig: go.Figure, palette: Palette, *, height: int, margin: dict
) -> None:
    fig.update_layout(
        template="none",
        height=height,
        margin=margin,
        paper_bgcolor=palette.background,
        plot_bgcolor=palette.background,
        font=font(FONT_BODY, SIZE_LABEL_SM, palette.text_secondary),
        hoverlabel={
            "bgcolor": palette.surface,
            "bordercolor": palette.border,
            "font": font(FONT_BODY, SIZE_LABEL_SM, palette.text_primary),
        },
        legend={
            "orientation": "h",
            "itemsizing": "constant",
            "bgcolor": "rgba(0,0,0,0)",
            "font": font(FONT_BODY, SIZE_LABEL_SM, palette.text_secondary),
        },
    )


def style_axes(fig: go.Figure, palette: Palette) -> None:
    """Sem linhas de eixo e sem grade vertical; só grade horizontal de 1 px."""
    tick_font = font(FONT_MONO, SIZE_MONO_AXIS, palette.text_secondary)
    common = {
        "showline": False,
        "zeroline": False,
        "ticks": "outside",
        "ticklen": 8,                    # afasta o rótulo do plano (8 px)
        "tickcolor": "rgba(0,0,0,0)",    # sem marcas visíveis
        "tickfont": tick_font,
        "title_font": font(FONT_BODY, SIZE_LABEL_SM, palette.text_secondary),
    }
    fig.update_xaxes(showgrid=False, **common)
    fig.update_yaxes(
        showgrid=True, gridcolor=palette.border, gridwidth=GRID_WIDTH, **common
    )


def annotation(
    text: str,
    *,
    x: float,
    y: float = 1.0,
    xref: str = "paper",
    xanchor: str = "left",
    yshift: float = 0,
    text_font: dict,
) -> dict:
    """Texto ancorado acima da área de plotagem (``yshift`` em px)."""
    return {
        "text": text,
        "x": x,
        "y": y,
        "xref": xref,
        "yref": "paper",
        "xanchor": xanchor,
        "yanchor": "bottom",
        "yshift": yshift,
        "align": {"left": "left", "right": "right", "center": "center"}[xanchor],
        "showarrow": False,
        "font": text_font,
    }
