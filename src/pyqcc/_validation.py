"""Validação de entradas. Nenhuma função aqui conhece Plotly."""

from __future__ import annotations

import math
from numbers import Real

import numpy as np
import pandas as pd

from ._constants import MAX_SUBGROUP_SIZE, MIN_SUBGROUP_SIZE, MIN_SUBGROUPS
from .exceptions import InvalidDataError, InvalidSpecificationError


def validate_subgroups(data: object) -> pd.DataFrame:
    """Valida o DataFrame de subgrupos e o devolve como floats.

    Cada linha é um subgrupo e cada coluna é uma medição. A cópia devolvida
    nunca altera o objeto original do usuário.
    """
    if not isinstance(data, pd.DataFrame):
        raise InvalidDataError(
            "Os dados devem ser um DataFrame do pandas, em que cada linha é "
            f"um subgrupo e cada coluna é uma medição (recebido: {type(data).__name__})."
        )

    n_rows, n_cols = data.shape

    if n_cols == 0:
        raise InvalidDataError("O DataFrame não possui colunas de medição.")

    if not MIN_SUBGROUP_SIZE <= n_cols <= MAX_SUBGROUP_SIZE:
        raise InvalidDataError(
            f"O tamanho do subgrupo (número de colunas) deve estar entre "
            f"{MIN_SUBGROUP_SIZE} e {MAX_SUBGROUP_SIZE}; recebido: {n_cols}."
        )

    if n_rows < MIN_SUBGROUPS:
        raise InvalidDataError(
            f"São necessários ao menos {MIN_SUBGROUPS} subgrupos (linhas); "
            f"recebido: {n_rows}."
        )

    invalid = [
        str(col)
        for col in data.columns
        if not pd.api.types.is_numeric_dtype(data[col])
        or pd.api.types.is_bool_dtype(data[col])
    ]
    if invalid:
        raise InvalidDataError(
            "Todas as colunas devem ser numéricas. Colunas inválidas: "
            + ", ".join(invalid)
            + "."
        )

    values = data.astype(float)
    array = values.to_numpy()

    if np.isnan(array).any():
        raise InvalidDataError(
            f"Há {int(np.isnan(array).sum())} valor(es) ausente(s) (NaN) nos "
            "dados. Remova ou preencha antes de continuar."
        )
    if np.isinf(array).any():
        raise InvalidDataError("Há valores infinitos nos dados.")

    return values


def _as_finite_float(value: object, name: str) -> float:
    # ``is None`` e não ``not value``: o valor 0 é um limite legítimo.
    if value is None:
        raise InvalidSpecificationError(f"O limite {name} não foi informado.")
    if isinstance(value, bool) or not isinstance(value, Real):
        raise InvalidSpecificationError(
            f"O limite {name} deve ser um número (recebido: {type(value).__name__})."
        )
    number = float(value)
    if not math.isfinite(number):
        raise InvalidSpecificationError(f"O limite {name} deve ser um número finito.")
    return number


def validate_spec_limits(lsl: object, usl: object) -> tuple[float, float]:
    """Valida os limites de especificação e os devolve como floats."""
    lower = _as_finite_float(lsl, "lsl (LIE)")
    upper = _as_finite_float(usl, "usl (LSE)")

    if lower >= upper:
        raise InvalidSpecificationError(
            f"O limite inferior (lsl={lower:g}) deve ser menor que o superior "
            f"(usl={upper:g})."
        )
    return lower, upper
