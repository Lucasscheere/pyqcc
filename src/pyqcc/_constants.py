"""Constantes tabeladas para cartas de controle de variáveis (X-barra e R).

Fonte: tabelas padrão de fatores para cartas de controle (por exemplo,
Montgomery, *Introdução ao Controle Estatístico da Qualidade*), para
subgrupos de tamanho n = 2 a 10.
"""

MIN_SUBGROUP_SIZE = 2
MAX_SUBGROUP_SIZE = 10

# Mínimo de subgrupos exigido. Com menos de dois, não há carta a analisar.
MIN_SUBGROUPS = 2

# Fator para os limites da carta X-barra: X̿ ± A2 · R̄
A2 = {
    2: 1.880, 3: 1.023, 4: 0.729, 5: 0.577, 6: 0.483,
    7: 0.419, 8: 0.373, 9: 0.337, 10: 0.308,
}

# Fator do limite inferior da carta R: LIC = D3 · R̄
D3 = {
    2: 0.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0,
    7: 0.076, 8: 0.136, 9: 0.184, 10: 0.223,
}

# Fator do limite superior da carta R: LSC = D4 · R̄
D4 = {
    2: 3.267, 3: 2.574, 4: 2.282, 5: 2.114, 6: 2.004,
    7: 1.924, 8: 1.864, 9: 1.816, 10: 1.777,
}

# Fator para estimar o desvio padrão dentro dos subgrupos: σ = R̄ / d2
D2 = {
    2: 1.128, 3: 1.693, 4: 2.059, 5: 2.326, 6: 2.534,
    7: 2.704, 8: 2.847, 9: 2.970, 10: 3.078,
}
