from pathlib import Path
from .txt import extrair_txt
from .epub import extrair_epub
import logging

logger = logging.getLogger(__name__)

# Abaixo, a extensão (suffix/sufixo) do arquivo recebe uma função expecifica que é seu reader correspondente.
sufixos = {".txt": extrair_txt, ".epub": extrair_epub}

def seletor(arquivo):
    extensao = Path(arquivo).suffix.lower() # Pega a última extensão do arquivo, coloca para minusculo e retorna como uma string

    try:
        leitor = sufixos[extensao]
    except KeyError:
        raise ValueError(f"Formato não suportado: {extensao}") from None

    blocos = leitor(arquivo)
    logger.info("Blocos extraídos do arquivo %s: %d", arquivo, len(blocos))
    if blocos:
        logger.info("Primeiros blocos: %s", blocos[:3])
    else:
        logger.info("Nenhum bloco extraído.")

    return blocos
