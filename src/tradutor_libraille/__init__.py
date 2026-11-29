from .main import traduzir_arquivo, executar
from .logging_config import configurar_logging

configurar_logging()

__all__ = ["traduzir_arquivo", "executar", "configurar_logging"]