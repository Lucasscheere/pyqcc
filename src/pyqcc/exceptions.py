"""Exceções públicas do pyqcc.

Todas herdam de :class:`PyqccError`, de modo que o usuário pode capturar
qualquer falha da biblioteca com um único ``except PyqccError``. Cada uma
também herda de uma exceção padrão do Python, para que tratadores genéricos
(``except ValueError``, por exemplo) continuem funcionando.
"""


class PyqccError(Exception):
    """Classe base de todas as exceções do pyqcc."""


class InvalidDataError(PyqccError, ValueError):
    """Os dados de entrada não respeitam o formato esperado.

    Exemplos: não é um DataFrame, não há subgrupos, o tamanho do subgrupo
    está fora de 2 a 10, há colunas não numéricas ou valores ausentes.
    """


class InvalidSpecificationError(PyqccError, ValueError):
    """Os limites de especificação (LIE/LSE) são inválidos.

    Exemplos: valor ausente, não numérico, não finito, ou LIE >= LSE.
    """


class ZeroVariationError(PyqccError, ZeroDivisionError):
    """O processo não apresenta variação, e o índice pedido é indefinido.

    Cp, Cpk, Pp e Ppk dividem pelo desvio padrão. Se todas as medições
    forem idênticas (ou todas as amplitudes forem nulas), a divisão é por
    zero. Em geral isso indica resolução de medição insuficiente ou dados
    repetidos por engano.
    """
