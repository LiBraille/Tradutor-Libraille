
from pathlib import Path
import struct


def converter_para_unicode(lista_de_numeros):
    texto_braille = ""

    for numero in lista_de_numeros:
        texto_pedido = chr(0x2800 + numero)
        texto_braille += texto_pedido

    return texto_braille


def gerar_bytes_binario(lista_numeros):
    return bytes(lista_numeros)


def converter_para_binario(blocos, caminho_saida):
    identificacao = b"LiB"
    versao = 2
    quantidade_blocos = len(blocos)

    cabecalho = struct.pack(
        ">3sBI",
        identificacao,
        versao,
        quantidade_blocos
    )

    caminho_saida = Path(caminho_saida).with_suffix(".bin")

    with open(caminho_saida, "wb") as ficheiro_binario:
        ficheiro_binario.write(cabecalho)

        for bloco in blocos:
            tipo = bloco["tipo"].encode("utf-8")
            celulas = bloco["celulas"]

            bytes_tipo = struct.pack(">H", len(tipo))
            bytes_celulas = gerar_bytes_binario(celulas)
            quantidade_celulas = struct.pack(">I", len(celulas))

            ficheiro_binario.write(bytes_tipo)
            ficheiro_binario.write(tipo)
            ficheiro_binario.write(quantidade_celulas)
            ficheiro_binario.write(bytes_celulas)

    return caminho_saida
