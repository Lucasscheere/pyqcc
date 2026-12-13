"""pyqcc: Controle Estatístico de Processo com gráficos Plotly interativos."""

from importlib.metadata import PackageNotFoundError, version

from .calculations import capability_indices, control_limits
from .charts import capability_chart, r_chart, xbar_chart
from .exceptions import (
    InvalidDataError,
    InvalidSpecificationError,
    PyqccError,
    ZeroVariationError,
)

try:
    # A versão é definida apenas no pyproject.toml.
    __version__ = version("pyqcc")
except PackageNotFoundError:  # executado sem instalar o pacote
    __version__ = "0+desconhecida"

__all__ = [
    "xbar_chart",
    "r_chart",
    "capability_chart",
    "capability_indices",
    "control_limits",
    "PyqccError",
    "InvalidDataError",
    "InvalidSpecificationError",
    "ZeroVariationError",
    "__version__",
]
