"""Filtro em memória. Use a mesma instância para carregar e consultar."""

from collections.abc import Iterable, Iterator

from .funcoes import (
    consultar,
    dimensionar,
    gerar_posicoes,
    inserir,
    localizar,
    marcar_posicao,
    verificar_posicao,
)

DEFINITIVAMENTE_DESCONHECIDO = "DEFINITIVAMENTE_DESCONHECIDO"
POSSIVELMENTE_CONHECIDO = "POSSIVELMENTE_CONHECIDO"

__all__ = [
    "BloomFilter",
    "DEFINITIVAMENTE_DESCONHECIDO",
    "POSSIVELMENTE_CONHECIDO",
    "consultar",
    "dimensionar",
    "gerar_posicoes",
    "inserir",
    "localizar",
    "marcar_posicao",
    "verificar_posicao",
]


class BloomFilter:
    def __init__(self, registros_esperados: int, taxa: float):
        self.total_bits, self.quantidade_hashes = dimensionar(registros_esperados, taxa)
        self.vetor = bytearray((self.total_bits + 7) // 8)

    def gerar_posicoes(self, identificador: str) -> Iterator[int]:
        return iter(gerar_posicoes(identificador, self.total_bits, self.quantidade_hashes))

    def inserir(self, identificador: str) -> None:
        inserir(self.vetor, identificador, self.total_bits, self.quantidade_hashes)

    def consultar(self, identificador: str) -> str:
        return consultar(self.vetor, identificador, self.total_bits, self.quantidade_hashes)

    def inserir_lote(self, identificadores: Iterable[str]) -> None:
        for identificador in identificadores:
            self.inserir(identificador)

    def consultar_lote(self, identificadores: Iterable[str]) -> Iterator[tuple[str, str]]:
        for identificador in identificadores:
            yield identificador, self.consultar(identificador)
