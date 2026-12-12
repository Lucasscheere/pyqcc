<img width="1376" height="768" alt="screen" src="https://github.com/user-attachments/assets/d2110893-2baf-4db7-84e7-0427510e2ddb" />

Controle Estatístico de Processo (CEP) em Python, com gráficos interativos prontos para serem incorporados em relatórios e páginas web.

> **Status: em desenvolvimento (pré-1.0).** A API descrita abaixo é o contrato-alvo e pode mudar até a primeira versão estável. Consulte a seção [Status](#status).

## Motivação

Pacotes consagrados de CEP, como o `qcc` do R, entregam bons resultados numéricos, mas produzem gráficos estáticos difíceis de integrar a relatórios modernos. Este projeto busca oferecer:

- poucas funções de alto nível, com parâmetros mínimos;
- gráficos [Plotly](https://plotly.com/python/) interativos, com aparência limpa por padrão;
- saída fácil de embutir em notebooks, relatórios e páginas HTML.

Este projeto é independente e não tem relação com o pacote `qcc` do R (Scrucca, 2004), que serve apenas de referência metodológica.

## Funcionalidades

| Função | O que faz |
| --- | --- |
| `xbar_r_chart(df)` | Cartas X-barra e R, lado a lado, com limites de controle |
| `capability_chart(df, lsl, usl)` | Histograma com curva normal e limites de especificação |
| `capability_indices(df, lsl, usl)` | Índices Cp, Cpk, Pp e Ppk (e CPU, CPL, PPU, PPL, média e desvios) |
| `control_limits(df)` | Limites de controle e linhas centrais, em valores numéricos |

## Instalação

Diretamente do GitHub:

```bash
pip install git+https://github.com/Lucasscheere/pyqcc.git
```

Requisitos: Python 3.10 ou superior; dependências: `numpy`, `pandas` e `plotly`.

## Formato dos dados

Um `DataFrame` do pandas em que **cada linha é um subgrupo** e **cada coluna é uma medição** dentro do subgrupo. Todas as colunas devem ser numéricas e todos os subgrupos devem ter o mesmo tamanho (entre 2 e 10 medições).

| m1 | m2 | m3 | m4 | m5 |
| --- | --- | --- | --- | --- |
| 99.8 | 100.4 | 100.1 | 99.6 | 100.2 |
| 100.3 | 99.9 | 100.7 | 100.0 | 99.5 |
| ... | ... | ... | ... | ... |

Um arquivo de exemplo acompanha o repositório em `exemplos/`.

## Uso

```python
import pandas as pd
import pyqcc

df = pd.read_csv("exemplos/dados_exemplo.csv")

# Cartas de controle
fig = pyqcc.xbar_r_chart(df)
fig.show()

# Capacidade do processo (LIE = 95, LSE = 105)
fig = pyqcc.capability_chart(df, lsl=95, usl=105)
indices = pyqcc.capability_indices(df, lsl=95, usl=105)
print(indices["cpk"])

# Valores numéricos dos limites de controle
limites = pyqcc.control_limits(df)
```

Todas as funções de gráfico **retornam uma figura Plotly** e não a exibem automaticamente. Isso permite personalizá-la, salvá-la ou incorporá-la como se desejar.

## Erros e exceções

Todas as exceções da biblioteca herdam de `pyqcc.PyqccError`.

| Exceção | Quando ocorre |
| --- | --- |
| `InvalidDataError` | Não é um `DataFrame`; menos de 2 subgrupos; subgrupo com menos de 2 ou mais de 10 medições; colunas não numéricas; valores ausentes (`NaN`) ou infinitos |
| `InvalidSpecificationError` | `lsl`/`usl` ausentes, não numéricos ou não finitos; `lsl >= usl` |
| `ZeroVariationError` | Todas as medições são idênticas, ou a amplitude média dentro dos subgrupos é zero: Cp, Cpk, Pp e Ppk dividiriam por zero |

O valor `0` é um limite de especificação válido (`lsl=0` funciona). `ZeroVariationError` também é um `ZeroDivisionError`, e as demais herdam de `ValueError`, então tratadores genéricos continuam funcionando:

```python
try:
    indices = pyqcc.capability_indices(df, lsl=0, usl=10)
except pyqcc.ZeroVariationError:
    print("Processo sem variação: verifique a resolução da medição.")
except pyqcc.PyqccError as erro:
    print(f"Entrada inválida: {erro}")
```

`control_limits` e `xbar_r_chart` não falham quando não há variação: os limites coincidem com a linha central.

## Incorporando em relatórios e páginas web

**Notebooks, Quarto e Streamlit:** basta exibir a figura retornada, pois esses ambientes renderizam figuras Plotly nativamente.

**Página HTML:**

```python
html = fig.to_html(full_html=False, include_plotlyjs="cdn")
```

O trecho resultante pode ser inserido em qualquer página ou modelo de relatório.

**Imagem estática (para PDF ou Word):**

```python
fig.write_image("grafico.png")
```

A exportação de imagens exige o pacote adicional [`kaleido`](https://pypi.org/project/kaleido/).

## Metodologia

Sejam `n` o tamanho do subgrupo, `X̄` a média de cada subgrupo, `R` a amplitude de cada subgrupo, `X̿` a média geral e `R̄` a média das amplitudes.

- **Carta X-barra:** LC = `X̿`; LSC/LIC = `X̿ ± A2 · R̄`
- **Carta R:** LC = `R̄`; LSC = `D4 · R̄`; LIC = `D3 · R̄`
- **Desvio dentro dos subgrupos:** `σ_dentro = R̄ / d2`
- **Desvio global:** desvio padrão amostral (divisor `N − 1`) de todas as medições
- **Cp** = `(LSE − LIE) / (6 · σ_dentro)`; **Cpk** = `min(CPU, CPL)`, com `CPU = (LSE − μ) / (3 · σ_dentro)` e `CPL = (μ − LIE) / (3 · σ_dentro)`
- **Pp** e **Ppk:** as mesmas fórmulas, usando o desvio global

As constantes `A2`, `D3`, `D4` e `d2` seguem as tabelas padrão de cartas de controle para subgrupos de 2 a 10 observações.

Os **limites de controle** descrevem o comportamento natural do processo; os **limites de especificação** (LIE e LSE) descrevem o que o cliente exige. Não devem ser confundidos.

## Limitações

- Somente dados variáveis em subgrupos de tamanho constante (2 a 10).
- Os índices de capacidade pressupõem processo estável e dados aproximadamente normais; verifique a estabilidade nas cartas antes de interpretar Cp e Cpk.
- Das regras de sensibilidade, apenas a de pontos fora dos limites de controle é sinalizada (em cor de alerta no gráfico). Não há, por ora, as regras de Nelson ou da Western Electric.
- Os limites de especificação são bilaterais: `lsl` e `usl` são obrigatórios.

## Status

| Item | Situação |
| --- | --- |
| Cálculo das cartas X-barra e R | Implementado |
| Histograma de capacidade | Implementado |
| Cp/Cpk com desvio dentro dos subgrupos | Implementado |
| API pública conforme este documento | Implementado |
| Instalação via `pip` a partir do GitHub | Implementado |
| Testes automatizados (conferência manual e fórmulas) | Implementado |
| Testes contra valores de referência (R `qcc`, JASP) | Planejado |
| Publicação no PyPI | Planejado |

## Referências

- Montgomery, D. C. *Introdução ao Controle Estatístico da Qualidade*. LTC.
- Scrucca, L. (2004). qcc: an R package for quality control charting and statistical process control. *R News*, 4/1, 11–17.

## Licença

Distribuído sob a licença MIT. Consulte o arquivo `LICENSE`.
