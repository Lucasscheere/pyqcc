import math

import pandas as pd
import pytest

import pyqcc

D2_N2 = 1.128


def test_limites_de_controle_conferidos_a_mao(df_manual):
    lim = pyqcc.control_limits(df_manual)

    assert lim["subgroup_size"] == 2
    assert lim["n_subgroups"] == 3
    # X-barra: 3 ± 1,88 · 2
    assert lim["xbar"] == pytest.approx({"lcl": -0.76, "center": 3.0, "ucl": 6.76})
    # R: LC = 2; LSC = 3,267 · 2; LIC = 0 · 2
    assert lim["r"] == pytest.approx({"lcl": 0.0, "center": 2.0, "ucl": 6.534})


def test_indices_conferidos_a_mao_com_lsl_zero(df_manual):
    # lsl = 0 (valor falsy, mas legítimo), usl = 6; processo centrado em 3.
    r = pyqcc.capability_indices(df_manual, lsl=0, usl=6)

    assert r["mean"] == pytest.approx(3.0)
    assert r["sigma_within"] == pytest.approx(2 / D2_N2)
    assert r["sigma_overall"] == pytest.approx(math.sqrt(2))  # divisor N − 1

    assert r["cp"] == pytest.approx(D2_N2 / 2)           # 0,564
    assert r["cpk"] == pytest.approx(D2_N2 / 2)
    assert r["pp"] == pytest.approx(6 / (6 * math.sqrt(2)))  # 0,7071
    assert r["ppk"] == pytest.approx(1 / math.sqrt(2))


def test_processo_descentrado_usa_o_lado_mais_proximo(df_manual):
    r = pyqcc.capability_indices(df_manual, lsl=0, usl=10)

    assert r["cp"] == pytest.approx(10 * D2_N2 / 12)
    assert r["cpu"] == pytest.approx(7 * D2_N2 / 6)
    assert r["cpl"] == pytest.approx(3 * D2_N2 / 6)
    assert r["cpk"] == pytest.approx(r["cpl"])
    assert r["ppk"] == pytest.approx(3 / (3 * math.sqrt(2)))
    assert r["ppk"] < r["pp"]


def test_desvio_global_e_amostral_nao_populacional(df_manual):
    # Regressão: a versão anterior usava ddof=0 (populacional).
    r = pyqcc.capability_indices(df_manual, lsl=0, usl=6)
    assert r["sigma_overall"] != pytest.approx(math.sqrt(10 / 6))


def test_nao_modifica_o_dataframe_original(df_manual):
    copia = df_manual.copy()
    pyqcc.control_limits(df_manual)
    pyqcc.capability_indices(df_manual, 0, 6)
    pd.testing.assert_frame_equal(df_manual, copia)


# --- divisão por zero --------------------------------------------------------
def test_todas_as_medicoes_identicas_levanta_zero_variation():
    df = pd.DataFrame({"a": [5.0, 5.0, 5.0], "b": [5.0, 5.0, 5.0]})
    with pytest.raises(pyqcc.ZeroVariationError, match="idênticas"):
        pyqcc.capability_indices(df, lsl=0, usl=10)


def test_valores_identicos_com_ruido_de_ponto_flutuante():
    # 0,1 repetido: a média calculada pode diferir de 0,1 em ~1e-17.
    df = pd.DataFrame({"a": [0.1] * 4, "b": [0.1] * 4, "c": [0.1] * 4})
    with pytest.raises(pyqcc.ZeroVariationError):
        pyqcc.capability_indices(df, lsl=0, usl=1)


def test_amplitude_media_zero_mas_subgrupos_diferentes():
    # Dentro de cada subgrupo não há variação, mas entre eles há:
    # Pp existiria, Cp não. A biblioteca recusa em vez de devolver meia resposta.
    df = pd.DataFrame({"a": [1.0, 2.0, 3.0], "b": [1.0, 2.0, 3.0]})
    with pytest.raises(pyqcc.ZeroVariationError, match="dentro dos subgrupos"):
        pyqcc.capability_indices(df, lsl=0, usl=10)


def test_zero_variation_e_capturavel_como_zero_division_error():
    df = pd.DataFrame({"a": [5.0, 5.0], "b": [5.0, 5.0]})
    with pytest.raises(ZeroDivisionError):
        pyqcc.capability_indices(df, lsl=0, usl=10)


def test_limites_de_controle_sem_variacao_nao_levantam_erro():
    df = pd.DataFrame({"a": [5.0, 5.0, 5.0], "b": [5.0, 5.0, 5.0]})
    lim = pyqcc.control_limits(df)
    assert lim["xbar"] == {"lcl": 5.0, "center": 5.0, "ucl": 5.0}
    assert lim["r"] == {"lcl": 0.0, "center": 0.0, "ucl": 0.0}


def test_limites_invalidos_sao_checados_antes_do_calculo(df_manual):
    with pytest.raises(pyqcc.InvalidSpecificationError):
        pyqcc.capability_indices(df_manual, lsl=6, usl=0)
