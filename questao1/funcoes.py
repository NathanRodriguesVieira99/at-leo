"""As funções usadas nas células do caderno e pelo filtro do trio."""

import hashlib
import math


def localizar(posicao):
    indice_do_byte = posicao // 8
    casa_no_byte = posicao % 8
    return indice_do_byte, casa_no_byte


def marcar_posicao(vetor, posicao):
    indice_do_byte, casa_no_byte = localizar(posicao)
    mascara = 1 << casa_no_byte
    vetor[indice_do_byte] |= mascara


def verificar_posicao(vetor, posicao):
    indice_do_byte, casa_no_byte = localizar(posicao)
    mascara = 1 << casa_no_byte
    return (vetor[indice_do_byte] & mascara) != 0


def calcular_posicao(identificador, indice, total_bits):
    entrada = f"{indice}:{identificador}"
    resumo = hashlib.sha256(entrada.encode("utf-8")).digest()
    numero = int.from_bytes(resumo, "big")
    posicao = numero % total_bits
    return posicao


def gerar_posicoes(identificador, total_bits, quantidade_hashes):
    posicoes = []
    for indice in range(quantidade_hashes):
        posicao = calcular_posicao(identificador, indice, total_bits)
        posicoes.append(posicao)
    return posicoes


def inserir(vetor, identificador, total_bits, quantidade_hashes):
    posicoes = gerar_posicoes(identificador, total_bits, quantidade_hashes)
    for posicao in posicoes:
        marcar_posicao(vetor, posicao)


def consultar(vetor, identificador, total_bits, quantidade_hashes):
    for indice in range(quantidade_hashes):
        posicao = calcular_posicao(identificador, indice, total_bits)
        if not verificar_posicao(vetor, posicao):
            return "DEFINITIVAMENTE_DESCONHECIDO" #Bit zerado 
    return "POSSIVELMENTE_CONHECIDO"


def dimensionar(registros, taxa):
    if registros <= 0 or not 0 < taxa < 1:
        raise ValueError("Use registros > 0 e uma taxa entre 0 e 1.")
    log_de_dois = math.log(2)
    bits_ideais = -registros * math.log(taxa) / log_de_dois ** 2
    quantidade_hashes = max(1, round(bits_ideais / registros * log_de_dois))

    # Ajusta o número de bits depois de arredondar a quantidade de hashes.
    raiz_da_taxa = taxa ** (1 / quantidade_hashes)
    total_bits = math.ceil(-quantidade_hashes * registros / math.log1p(-raiz_da_taxa))
    return total_bits, quantidade_hashes
