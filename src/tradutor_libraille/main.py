
from pathlib import Path
import json
import logging

from .normalizador import normalizar_texto
from .motor import (carregar_tabela, traduzir_palavra, identificar_desconhecidos)
from .codificador import converter_para_unicode, gerar_bytes_binario, converter_para_binario
from .readers.seletor import seletor
from .logging_config import configurar_logging

logger = logging.getLogger(__name__)


def traduzir_arquivo(caminho_livro, tabela="ptbr"):
    if not Path(caminho_livro).is_file():
        logger.warning("Arquivo não encontrado ou caminho inválido: %s", caminho_livro)
        return None

    try:
        regras = carregar_tabela(tabela)
    except FileNotFoundError:
        logger.warning("Tabela Braille não encontrada: %s", tabela)
        return None
    except json.JSONDecodeError:
        logger.warning("Arquivo JSON da tabela está inválido: %s", tabela)
        return None

    try:
        blocos = seletor(caminho_livro)
    except FileNotFoundError:
        logger.warning("Não foi possível localizar o arquivo: %s", caminho_livro)
        return None

    numeros_totais = []
    blocos_traduzidos = []
    caracteres_desconhecidos = {}
    ultimo_texto = ""
    ultimo_bloco = []

    for bloco in blocos:
        texto_original = bloco["texto"]
        tipo_bloco = bloco["tipo"]

        if not texto_original.strip():
            continue

        ultimo_texto = texto_original
        palavras_limpas = normalizar_texto(texto_original)

        bloco_atual = []

        for palavra in palavras_limpas:
            for caractere in identificar_desconhecidos(palavra, regras):
                caracteres_desconhecidos[caractere] = caracteres_desconhecidos.get(caractere, 0) + 1

            numeros = traduzir_palavra(palavra, regras)
            bloco_atual.extend(numeros)
            bloco_atual.append(0)

        numeros_totais.extend(bloco_atual)
        numeros_totais.append(0)

        blocos_traduzidos.append({
            "tipo": tipo_bloco,
            "celulas": bloco_atual
        })

        ultimo_bloco = bloco_atual

    if not blocos_traduzidos:
        logger.warning("O arquivo não possui conteúdo válido para tradução.")
        return None

    resultado_ultimo_bloco = converter_para_unicode(ultimo_bloco)
    ver_resultado = converter_para_unicode(numeros_totais)
    bytes_binario = gerar_bytes_binario(numeros_totais)

    return {
        "bytes_binario": bytes_binario,
        "texto_braille": ver_resultado,
        "ultimo_bloco_braille": resultado_ultimo_bloco,
        "ultimo_texto_original": ultimo_texto,
        "total_blocos": len(blocos_traduzidos),
        "total_caracteres_braille": len(ver_resultado),
        "blocos_traduzidos": blocos_traduzidos,
        "caracteres_desconhecidos": caracteres_desconhecidos,
    }


def executar(caminho_livro, tabela="ptbr", caminho_saida="libraille_livro"):
    configurar_logging()
    logger.info("Tradutor Libraille iniciado!")

    resultado = traduzir_arquivo(caminho_livro=caminho_livro, tabela=tabela)

    if resultado is None:
        return

    if resultado["caracteres_desconhecidos"]:
        logger.warning("Caracteres não suportados encontrados:")
        for caractere, quantidade in resultado["caracteres_desconhecidos"].items():
            logger.warning("Caractere %r: %d ocorrência(s)", caractere, quantidade)

    logger.info(f"Total de blocos processados: {resultado['total_blocos']}\n")
    logger.info(f"Texto Original (Último bloco): {resultado['ultimo_texto_original']}\n")
    logger.info(f"Tradução do último bloco em Braille: {resultado['ultimo_bloco_braille']}\n")
    logger.info(f"Contagem total caracteres Braille do livro: {resultado['total_caracteres_braille']}\n")
    logger.info(f"Tradução completa do livro: {resultado['texto_braille']}\n")

    arquivo_gerado = converter_para_binario(resultado["blocos_traduzidos"], caminho_saida)
    logger.info(f"Ficheiro {arquivo_gerado} criado com sucesso!\n")
