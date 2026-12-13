import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pytest

import pyqcc
from pyqcc import _theme as theme


def trace(fig, name):
    return next(t for t in fig.data if t.name == name)


@pytest.fixture
def df_processo() -> pd.DataFrame:
    rng = np.random.default_rng(1)
    return pd.DataFrame(rng.normal(100, 1, size=(20, 5)))


@pytest.fixture
def df_fora_de_controle() -> pd.DataFrame:
    rng = np.random.default_rng(1)
    df = pd.DataFrame(rng.normal(100, 1, size=(20, 5)))
    df.iloc[10] += 30  # subgrupo muito deslocado
    return df


@pytest.fixture(autouse=True)
def proibir_show(monkeypatch):
    def _falha(*args, **kwargs):
        raise AssertionError("a biblioteca não deve chamar fig.show()")

    monkeypatch.setattr(go.Figure, "show", _falha)


# --- cartas X-barra e R (figuras independentes) ------------------------------
def test_cada_carta_e_uma_figura_propria(df_processo):
    fx, fr = pyqcc.xbar_chart(df_processo), pyqcc.r_chart(df_processo)
    assert isinstance(fx, go.Figure) and isinstance(fr, go.Figure)
    assert fx is not fr

    nomes_x = {t.name for t in fx.data}
    nomes_r = {t.name for t in fr.data}
    assert "Média" in nomes_x and "Amplitude" not in nomes_x
    assert "Amplitude" in nomes_r and "Média" not in nomes_r
    assert "Carta X-barra" in fx.layout.annotations[0].text
    assert "Carta R" in fr.layout.annotations[0].text


def test_as_cartas_exibem_os_valores_de_cada_uma(df_processo):
    lim = pyqcc.control_limits(df_processo)
    resumo_x = pyqcc.xbar_chart(df_processo).layout.annotations[1].text
    resumo_r = pyqcc.r_chart(df_processo).layout.annotations[1].text
    assert f"{lim['xbar']['ucl']:.2f}" in resumo_x
    assert f"{lim['r']['ucl']:.2f}" in resumo_r
    assert resumo_x != resumo_r


@pytest.mark.parametrize("funcao, nome", [(pyqcc.xbar_chart, "Média"), (pyqcc.r_chart, "Amplitude")])
def test_serie_e_legenda_de_cada_carta(df_processo, funcao, nome):
    fig = funcao(df_processo)
    assert len(trace(fig, nome).y) == 20
    legenda = [t.name for t in fig.data if t.showlegend]
    assert legenda == ["Série", "LC", "LSC / LIC", "Fora de controle"]


@pytest.mark.parametrize("funcao, chave", [(pyqcc.xbar_chart, "xbar"), (pyqcc.r_chart, "r")])
def test_limites_e_linha_central_de_ponta_a_ponta(df_processo, funcao, chave):
    fig = funcao(df_processo)
    lim = pyqcc.control_limits(df_processo)[chave]
    horizontais = [t.y[0] for t in fig.data if t.y is not None and len(t.y) == 2 and t.y[0] == t.y[1]]
    for valor in (lim["ucl"], lim["lcl"], lim["center"]):
        assert any(abs(y - valor) < 1e-9 for y in horizontais)


def test_eixo_y_nao_corta_ponto_fora_de_controle(df_fora_de_controle):
    fig = pyqcc.xbar_chart(df_fora_de_controle)
    assert fig.layout.yaxis.range[1] > trace(fig, "Média").y.max()


def test_ponto_fora_dos_limites_recebe_cor_e_tamanho_de_alerta(df_fora_de_controle):
    marcadores = trace(pyqcc.xbar_chart(df_fora_de_controle), "Média").marker
    assert theme.LIGHT.alert in marcadores.color
    assert theme.LIGHT.series in marcadores.color
    assert theme.MARKER_SIZE_ALERT in marcadores.size
    assert theme.MARKER_SIZE in marcadores.size


@pytest.mark.parametrize("funcao, nome", [(pyqcc.xbar_chart, "Média"), (pyqcc.r_chart, "Amplitude")])
def test_pontos_sao_opacos(df_fora_de_controle, funcao, nome):
    # Regressão: com marker.size em lista o Plotly aplica opacidade 0,7.
    assert trace(funcao(df_fora_de_controle), nome).marker.opacity == 1


def test_carta_r_nao_tem_eixo_negativo(df_processo):
    assert pyqcc.r_chart(df_processo).layout.yaxis.range[0] >= 0


@pytest.mark.parametrize("funcao", [pyqcc.xbar_chart, pyqcc.r_chart])
def test_cartas_com_zero_variacao_nao_falham(funcao):
    df = pd.DataFrame({"a": [5.0, 5.0, 5.0], "b": [5.0, 5.0, 5.0]})
    assert isinstance(funcao(df), go.Figure)


@pytest.mark.parametrize("funcao, nome", [(pyqcc.xbar_chart, "Média"), (pyqcc.r_chart, "Amplitude")])
def test_modo_escuro_usa_a_paleta_escura(df_processo, funcao, nome):
    claro, escuro = funcao(df_processo), funcao(df_processo, dark=True)
    assert claro.layout.paper_bgcolor == theme.LIGHT.background
    assert escuro.layout.paper_bgcolor == theme.DARK.background
    assert trace(escuro, nome).line.color == theme.DARK.series


# --- capacidade --------------------------------------------------------------
def test_capability_chart_tem_histograma_e_duas_curvas(df_processo):
    fig = pyqcc.capability_chart(df_processo, lsl=95, usl=105)
    assert isinstance(fig, go.Figure)
    assert trace(fig, "Histograma") is not None
    assert trace(fig, "Normal (σ dentro)") is not None
    assert trace(fig, "Normal (σ global)") is not None


def test_histograma_e_uma_densidade_que_integra_a_um(df_processo):
    barras = trace(pyqcc.capability_chart(df_processo, 95, 105), "Histograma")
    assert (np.asarray(barras.y) * barras.width).sum() == pytest.approx(1.0)
    assert len(barras.y) == theme.HISTOGRAM_BINS


def test_histograma_contem_todos_os_dados():
    # Valor extremo: o eixo X precisa acomodá-lo.
    rng = np.random.default_rng(3)
    df = pd.DataFrame(rng.normal(100, 1, size=(30, 5)))
    df.iloc[0, 0] = 130.0
    fig = pyqcc.capability_chart(df, lsl=95, usl=105)
    barras = trace(fig, "Histograma")
    assert sum(c[2] for c in barras.customdata) == df.size


def test_capability_chart_aceita_lsl_zero():
    rng = np.random.default_rng(2)
    df = pd.DataFrame(rng.normal(5, 0.5, size=(15, 4)))
    assert isinstance(pyqcc.capability_chart(df, lsl=0, usl=10), go.Figure)


def test_capability_chart_sem_variacao_levanta_zero_variation():
    df = pd.DataFrame({"a": [5.0, 5.0, 5.0], "b": [5.0, 5.0, 5.0]})
    with pytest.raises(pyqcc.ZeroVariationError):
        pyqcc.capability_chart(df, lsl=0, usl=10)


def test_charts_validam_entrada(df_processo):
    for funcao in (pyqcc.xbar_chart, pyqcc.r_chart):
        with pytest.raises(pyqcc.InvalidDataError):
            funcao([[1, 2], [3, 4]])
    with pytest.raises(pyqcc.InvalidSpecificationError):
        pyqcc.capability_chart(df_processo, lsl=105, usl=95)


def test_figura_exporta_para_html(df_processo):
    html = pyqcc.r_chart(df_processo).to_html(full_html=False, include_plotlyjs="cdn")
    assert "plotly" in html


def test_charts_nao_escrevem_cores_diretamente():
    # Cores e medidas só podem vir de _theme (regra do design system).
    import re
    from pathlib import Path

    import pyqcc.charts as charts

    fonte = Path(charts.__file__).read_text(encoding="utf-8")
    assert not re.search(r"#[0-9A-Fa-f]{6}\b", fonte)
