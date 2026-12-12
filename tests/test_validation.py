import numpy as np
import pandas as pd
import pytest

import pyqcc
from pyqcc._validation import validate_spec_limits, validate_subgroups


def df_ok(rows=3, cols=2):
    return pd.DataFrame(np.arange(rows * cols, dtype=float).reshape(rows, cols))


# --- dados -----------------------------------------------------------------
@pytest.mark.parametrize("entrada", [None, [[1, 2], [3, 4]], np.zeros((3, 2)), "texto"])
def test_rejeita_o_que_nao_e_dataframe(entrada):
    with pytest.raises(pyqcc.InvalidDataError, match="DataFrame"):
        validate_subgroups(entrada)


def test_rejeita_dataframe_sem_linhas():
    with pytest.raises(pyqcc.InvalidDataError, match="subgrupos"):
        validate_subgroups(pd.DataFrame({"a": [], "b": []}))


def test_rejeita_dataframe_sem_colunas():
    with pytest.raises(pyqcc.InvalidDataError, match="não possui colunas"):
        validate_subgroups(pd.DataFrame(index=range(5)))


def test_rejeita_um_unico_subgrupo():
    with pytest.raises(pyqcc.InvalidDataError, match="ao menos 2"):
        validate_subgroups(df_ok(rows=1))


@pytest.mark.parametrize("cols", [1, 11])
def test_rejeita_tamanho_de_subgrupo_fora_de_2_a_10(cols):
    with pytest.raises(pyqcc.InvalidDataError, match="entre 2 e 10"):
        validate_subgroups(df_ok(cols=cols))


@pytest.mark.parametrize("cols", [2, 10])
def test_aceita_limites_do_intervalo(cols):
    assert validate_subgroups(df_ok(cols=cols)).shape[1] == cols


def test_rejeita_coluna_de_texto():
    df = df_ok()
    df["rotulo"] = ["a", "b", "c"]
    with pytest.raises(pyqcc.InvalidDataError, match="rotulo"):
        validate_subgroups(df.iloc[:, [0, 1, 2]])


def test_rejeita_coluna_booleana():
    df = pd.DataFrame({"a": [1.0, 2.0], "b": [True, False]})
    with pytest.raises(pyqcc.InvalidDataError, match="b"):
        validate_subgroups(df)


def test_rejeita_nan_e_infinito():
    df = df_ok()
    df.iloc[0, 0] = np.nan
    with pytest.raises(pyqcc.InvalidDataError, match="ausente"):
        validate_subgroups(df)
    df.iloc[0, 0] = np.inf
    with pytest.raises(pyqcc.InvalidDataError, match="infinitos"):
        validate_subgroups(df)


def test_nao_altera_o_dataframe_do_usuario():
    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})  # inteiros
    validate_subgroups(df)
    assert (df.dtypes == "int64").all()


# --- limites de especificação ------------------------------------------------
def test_lsl_zero_e_valido():
    assert validate_spec_limits(0, 6) == (0.0, 6.0)


def test_lsl_negativo_e_valido():
    assert validate_spec_limits(-5, 0) == (-5.0, 0.0)


@pytest.mark.parametrize("lsl, usl", [(None, 10), (0, None), (None, None)])
def test_rejeita_limite_ausente(lsl, usl):
    with pytest.raises(pyqcc.InvalidSpecificationError, match="não foi informado"):
        validate_spec_limits(lsl, usl)


@pytest.mark.parametrize("lsl, usl", [(5, 5), (0, 0), (10, 5)])
def test_rejeita_lsl_maior_ou_igual_a_usl(lsl, usl):
    with pytest.raises(pyqcc.InvalidSpecificationError, match="menor que"):
        validate_spec_limits(lsl, usl)


@pytest.mark.parametrize("lsl", ["95", True, [1]])
def test_rejeita_limite_nao_numerico(lsl):
    with pytest.raises(pyqcc.InvalidSpecificationError, match="número"):
        validate_spec_limits(lsl, 100)


@pytest.mark.parametrize("valor", [float("nan"), float("inf"), float("-inf")])
def test_rejeita_limite_nao_finito(valor):
    with pytest.raises(pyqcc.InvalidSpecificationError, match="finito"):
        validate_spec_limits(valor, 100)


def test_aceita_tipos_numericos_do_numpy():
    assert validate_spec_limits(np.int64(0), np.float32(6)) == (0.0, 6.0)


# --- hierarquia de exceções --------------------------------------------------
def test_hierarquia_das_excecoes():
    assert issubclass(pyqcc.InvalidDataError, (pyqcc.PyqccError, ValueError))
    assert issubclass(pyqcc.InvalidSpecificationError, (pyqcc.PyqccError, ValueError))
    assert issubclass(pyqcc.ZeroVariationError, (pyqcc.PyqccError, ZeroDivisionError))
