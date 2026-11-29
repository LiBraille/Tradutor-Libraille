import logging
import sys


def configurar_logging(nivel=logging.INFO):
    logger_raiz = logging.getLogger()

    for handler in logger_raiz.handlers[:]:
        logger_raiz.removeHandler(handler)
        handler.close()

    handler_terminal = logging.StreamHandler(sys.stderr)
    handler_terminal.setFormatter(
        logging.Formatter("%(levelname)s: %(message)s")
    )

    logger_raiz.addHandler(handler_terminal)
    logger_raiz.setLevel(nivel)

