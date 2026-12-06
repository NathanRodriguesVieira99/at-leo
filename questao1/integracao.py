"""Interface para um repositório definitivo, inclusive Cassandra."""

from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from .bloom_filter import BloomFilter, DEFINITIVAMENTE_DESCONHECIDO


def ler_ids(caminho: Path) -> Iterator[str]:
    with caminho.open(encoding="utf-8-sig") as arquivo:
        for linha in arquivo:
            identificador = linha.rstrip("\r\n")
            if identificador:
                yield identificador


@dataclass
class Metricas:
    consultas: int = 0
    dispensadas: int = 0
    verificacoes: int = 0
    falsos_positivos: int = 0

    @property
    def taxa_observada(self) -> float | None:
        desconhecidos = self.dispensadas + self.falsos_positivos
        return self.falsos_positivos / desconhecidos if desconhecidos else None


def processar_consultas(
    filtro: BloomFilter,
    identificadores: Iterable[str],
    existe_no_banco: Callable[[str], bool],
    metricas: Metricas,
) -> Iterator[tuple[str, str, str]]:
    for identificador, classe in filtro.consultar_lote(identificadores):
        if classe == DEFINITIVAMENTE_DESCONHECIDO:
            definitivo = "DISPENSADA"
            metricas.dispensadas += 1
        else:
            encontrado = existe_no_banco(identificador)
            if not isinstance(encontrado, bool):
                raise TypeError("O repositório deve retornar True/False ou lançar uma exceção.")
            metricas.verificacoes += 1
            if encontrado:
                definitivo = "ENCONTRADO"
            else:
                definitivo = "NÃO_ENCONTRADO"
                metricas.falsos_positivos += 1
        metricas.consultas += 1
        yield identificador, classe, definitivo
