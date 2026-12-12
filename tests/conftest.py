import pandas as pd
import pytest


@pytest.fixture
def df_manual() -> pd.DataFrame:
    """Dados para conferência à mão (n = 2, três subgrupos).

    médias = 2, 3, 4 | amplitudes = 2, 2, 2 | X̿ = 3 | R̄ = 2
    valores: 1, 3, 2, 4, 3, 5 -> soma dos desvios² = 10 -> s = sqrt(10/5) = sqrt(2)
    """
    return pd.DataFrame({"m1": [1, 2, 3], "m2": [3, 4, 5]})
