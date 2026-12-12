"""Núcleo de cálculo: recebe dados e devolve números. Sem Plotly."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ._constants import A2, D2, D3, D4
from ._validation import validate_spec_limits, validate_subgroups
from .exceptions import ZeroVariationError


@dataclass(frozen=True)
class SubgroupSummary:
    """Estatísticas por subgrupo e limites de controle (uso interno)."""

    means: pd.Series
    ranges: pd.Series
    subgroup_size: int
    xbar_center: float
    xbar_lcl: float
    xbar_ucl: float
    r_center: float
    r_lcl: float
    r_ucl: float


def summarize_subgroups(data: pd.DataFrame) -> SubgroupSummary:
    """Calcula médias, amplitudes e limites das cartas X-barra e R."""
    values = validate_subgroups(data)
    n = values.shape[1]

    means = values.mean(axis=1)
    ranges = values.max(axis=1) - values.min(axis=1)
    grand_mean = float(means.mean())
    r_bar = float(ranges.mean())

    return SubgroupSummary(
        means=means,
        ranges=ranges,
        subgroup_size=n,
        xbar_center=grand_mean,
        xbar_lcl=grand_mean - A2[n] * r_bar,
        xbar_ucl=grand_mean + A2[n] * r_bar,
        r_center=r_bar,
        r_lcl=D3[n] * r_bar,
        r_ucl=D4[n] * r_bar,
    )


def control_limits(data: pd.DataFrame) -> dict:
    """Limites de controle e linhas centrais das cartas X-barra e R.

    Retorna um dicionário::

        {
            "subgroup_size": 5,
            "n_subgroups": 25,
            "xbar": {"lcl": ..., "center": ..., "ucl": ...},
            "r":    {"lcl": ..., "center": ..., "ucl": ...},
        }

    Se todas as amplitudes forem nulas, os limites coincidem com a linha
    central. Isso é matematicamente válido e não gera erro.
    """
    summary = summarize_subgroups(data)
    return {
        "subgroup_size": summary.subgroup_size,
        "n_subgroups": int(len(summary.means)),
        "xbar": {
            "lcl": summary.xbar_lcl,
            "center": summary.xbar_center,
            "ucl": summary.xbar_ucl,
        },
        "r": {
            "lcl": summary.r_lcl,
            "center": summary.r_center,
            "ucl": summary.r_ucl,
        },
    }


def capability_indices(data: pd.DataFrame, lsl: float, usl: float) -> dict:
    """Índices de capacidade do processo.

    - Cp e Cpk usam o desvio dentro dos subgrupos, ``σ_dentro = R̄ / d2``.
    - Pp e Ppk usam o desvio global (amostral, divisor ``N − 1``).

    Raises:
        InvalidDataError: dados fora do formato esperado.
        InvalidSpecificationError: ``lsl``/``usl`` inválidos (``lsl`` = 0 é válido).
        ZeroVariationError: não há variação (divisão por zero).
    """
    values = validate_subgroups(data)
    lower, upper = validate_spec_limits(lsl, usl)

    n = values.shape[1]
    array = values.to_numpy()
    flat = array.ravel()

    # As verificações usam max − min exatos, e não o desvio padrão, porque
    # o ruído de ponto flutuante pode deixar o desvio em 1e-17 (e não em 0)
    # para valores idênticos, o que geraria índices absurdos em vez de erro.
    if np.ptp(flat) == 0.0:
        raise ZeroVariationError(
            "Todas as medições são idênticas; o desvio padrão é zero e os "
            "índices de capacidade não podem ser calculados."
        )

    r_bar = float((array.max(axis=1) - array.min(axis=1)).mean())
    if r_bar == 0.0:
        raise ZeroVariationError(
            "A amplitude média dentro dos subgrupos é zero (cada subgrupo tem "
            "valores idênticos); Cp e Cpk não podem ser calculados. Verifique "
            "a resolução do instrumento de medição ou o arredondamento dos dados."
        )

    mean = float(flat.mean())
    sigma_within = r_bar / D2[n]
    sigma_overall = float(flat.std(ddof=1))

    def _indices(sigma: float) -> tuple[float, float, float, float]:
        potential = (upper - lower) / (6 * sigma)
        upper_side = (upper - mean) / (3 * sigma)
        lower_side = (mean - lower) / (3 * sigma)
        return potential, min(upper_side, lower_side), upper_side, lower_side

    cp, cpk, cpu, cpl = _indices(sigma_within)
    pp, ppk, ppu, ppl = _indices(sigma_overall)

    return {
        "cp": cp,
        "cpk": cpk,
        "cpu": cpu,
        "cpl": cpl,
        "pp": pp,
        "ppk": ppk,
        "ppu": ppu,
        "ppl": ppl,
        "mean": mean,
        "sigma_within": sigma_within,
        "sigma_overall": sigma_overall,
    }
