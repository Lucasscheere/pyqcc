import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pytest

import pyqcc


@pytest.fixture
def df_processo() -> pd.DataFrame:
    rng = np.random.default_rng(1)
    return pd.DataFrame(rng.normal(100, 1, size=(20, 5)))


@pytest.fixture(autouse=True)
def proibir_show(monkeypatch):
    def _falha(*args, **kwargs):
        raise AssertionError("a biblioteca não deve chamar fig.show()")

    monkeypatch.setattr(go.Figure, "show", _falha)


def test_xbar_r_chart_retorna_figura_com_dois_paineis(df_processo):
    fig = pyqcc.xbar_r_chart(df_processo)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 2


def test_eixo_y_nao_corta_ponto_fora_de_controle():
    rng = np.random.default_rng(1)
    df = pd.DataFrame(rng.normal(100, 1, size=(20, 5)))
    df.iloc[10] += 30  # subgrupo muito deslocado

    fig = pyqcc.xbar_r_chart(df)
    ponto_maximo = fig.data[0].y.max()
    limite_superior_visivel = fig.layout.yaxis.range[1]

    assert limite_superior_visivel > ponto_maximo


def test_ponto_fora_dos_limites_recebe_cor_de_alerta():
    rng = np.random.default_rng(1)
    df = pd.DataFrame(rng.normal(100, 1, size=(20, 5)))
    df.iloc[10] += 30

    cores = pyqcc.xbar_r_chart(df).data[0].marker.color
    assert len(set(cores)) == 2


def test_xbar_r_chart_com_zero_variacao_nao_falha():
    df = pd.DataFrame({"a": [5.0, 5.0, 5.0], "b": [5.0, 5.0, 5.0]})
    assert isinstance(pyqcc.xbar_r_chart(df), go.Figure)


def test_capability_chart_retorna_figura(df_processo):
    fig = pyqcc.capability_chart(df_processo, lsl=95, usl=105)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 2


def test_capability_chart_aceita_lsl_zero():
    rng = np.random.default_rng(2)
    df = pd.DataFrame(rng.normal(5, 0.5, size=(15, 4)))
    assert isinstance(pyqcc.capability_chart(df, lsl=0, usl=10), go.Figure)


def test_capability_chart_sem_variacao_levanta_zero_variation():
    df = pd.DataFrame({"a": [5.0, 5.0, 5.0], "b": [5.0, 5.0, 5.0]})
    with pytest.raises(pyqcc.ZeroVariationError):
        pyqcc.capability_chart(df, lsl=0, usl=10)


def test_charts_validam_entrada(df_processo):
    with pytest.raises(pyqcc.InvalidDataError):
        pyqcc.xbar_r_chart([[1, 2], [3, 4]])
    with pytest.raises(pyqcc.InvalidSpecificationError):
        pyqcc.capability_chart(df_processo, lsl=105, usl=95)


def test_figura_exporta_para_html(df_processo):
    html = pyqcc.xbar_r_chart(df_processo).to_html(full_html=False, include_plotlyjs="cdn")
    assert "plotly" in html
