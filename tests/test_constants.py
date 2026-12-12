"""Verifica as tabelas contra a definição matemática dos fatores.

Os fatores d2 e d3 são a base; A2, D3 e D4 devem decorrer deles:
    A2 = 3 / (d2 · √n);  D3 = max(0, 1 − 3·d3/d2);  D4 = 1 + 3·d3/d2
Esse teste teria detectado o deslocamento de D3 da versão anterior.
"""

import math

import pytest

from pyqcc._constants import A2, D2, D3, D4

D3_FATOR = {  # fator d3 (desvio padrão da amplitude relativa)
    2: 0.853, 3: 0.888, 4: 0.880, 5: 0.864, 6: 0.848,
    7: 0.833, 8: 0.820, 9: 0.808, 10: 0.797,
}


def test_tabelas_cobrem_2_a_10():
    for tabela in (A2, D2, D3, D4):
        assert sorted(tabela) == list(range(2, 11))


@pytest.mark.parametrize("n", range(2, 11))
def test_a2_consistente_com_d2(n):
    assert A2[n] == pytest.approx(3 / (D2[n] * math.sqrt(n)), abs=2e-3)


@pytest.mark.parametrize("n", range(2, 11))
def test_d3_d4_consistentes_com_d2_d3(n):
    razao = 3 * D3_FATOR[n] / D2[n]
    assert D4[n] == pytest.approx(1 + razao, abs=2e-3)
    assert D3[n] == pytest.approx(max(0.0, 1 - razao), abs=2e-3)
