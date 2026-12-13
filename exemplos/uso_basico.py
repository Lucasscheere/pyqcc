"""Demonstração da API pública do pyqcc.

Execute a partir da raiz do repositório, com o pacote instalado
(``pip install -e .``)::

    python exemplos/uso_basico.py
"""

from pathlib import Path

import pandas as pd

import pyqcc

caminho = Path(__file__).parent / "dados_exemplo.csv"
df = pd.read_csv(caminho)

try:
    # Cartas de controle (duas figuras independentes)
    pyqcc.xbar_chart(df).show()
    pyqcc.r_chart(df).show()

    # Capacidade do processo (LIE = 95, LSE = 105)
    pyqcc.capability_chart(df, lsl=95, usl=105).show()
    indices = pyqcc.capability_indices(df, lsl=95, usl=105)
    print(f"Cp = {indices['cp']:.2f} | Cpk = {indices['cpk']:.2f}")
    print(f"Pp = {indices['pp']:.2f} | Ppk = {indices['ppk']:.2f}")

    # Limites de controle em valores numéricos
    print(pyqcc.control_limits(df))

except pyqcc.ZeroVariationError as erro:
    print(f"Processo sem variação: {erro}")
except pyqcc.PyqccError as erro:  # qualquer outra falha da biblioteca
    print(f"Entrada inválida: {erro}")