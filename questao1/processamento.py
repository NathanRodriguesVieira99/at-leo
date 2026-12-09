import csv
from collections.abc import Callable, Iterable, Iterator
from itertools import islice
from pathlib import Path
from time import perf_counter

from .bloom_filter import BloomFilter, DEFINITIVAMENTE_DESCONHECIDO
from .integracao import Metricas, ler_ids

TAMANHO_LOTE_CONSULTAS = 1_000


def carregar_historico_no_filtro(
    caminho: Path,
    filtro: BloomFilter,
    mostrar_progresso: bool = True,
) -> int:
    processados = 0
    for identificador in ler_ids(caminho):
        filtro.inserir(identificador)
        processados += 1
        if mostrar_progresso and processados % 100_000 == 0:
            print(f"Filtro carregado: {processados:,} registros", flush=True)
    return processados


def _lotes(itens: Iterable[str], tamanho: int) -> Iterator[list[str]]:
    iterador = iter(itens)
    while lote := list(islice(iterador, tamanho)):
        yield lote


def executar_configuracao(
    historico: Path,
    consultas: Path,
    registros_esperados: int,
    taxa: float,
    buscar_em_lote: Callable[[Iterable[str]], Iterable[bool]],
    arquivo_detalhado: Path,
) -> dict[str, int | float | str | None]:
    filtro = BloomFilter(registros_esperados, taxa)
    inicio = perf_counter()
    processados = carregar_historico_no_filtro(
        historico,
        filtro,
        mostrar_progresso=False,
    )
    tempo_historico = perf_counter() - inicio

    if processados != registros_esperados:
        raise ValueError(
            f"O histórico contém {processados:,} registros, mas "
            f"--registros-esperados foi definido como {registros_esperados:,}."
        )

    metricas = Metricas()
    inicio = perf_counter()
    with arquivo_detalhado.open("w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(
            ("identificador", "classificacao", "verificacao_definitiva")
        )

        for lote in _lotes(ler_ids(consultas), TAMANHO_LOTE_CONSULTAS):
            classificacoes = [
                filtro.consultar(identificador) for identificador in lote
            ]
            candidatos = [
                identificador
                for identificador, classificacao in zip(lote, classificacoes)
                if classificacao != DEFINITIVAMENTE_DESCONHECIDO
            ]
            resultados = iter(buscar_em_lote(candidatos))
            linhas = []

            for identificador, classificacao in zip(lote, classificacoes):
                if classificacao == DEFINITIVAMENTE_DESCONHECIDO:
                    definitivo = "DISPENSADA"
                    metricas.dispensadas += 1
                else:
                    encontrado = next(resultados)
                    metricas.verificacoes += 1
                    if encontrado:
                        definitivo = "ENCONTRADO"
                    else:
                        definitivo = "NÃO_ENCONTRADO"
                        metricas.falsos_positivos += 1 #onde há o aumento de falsos positivos após a resposta do banco

                metricas.consultas += 1
                linhas.append((identificador, classificacao, definitivo))

            escritor.writerows(linhas)

            if metricas.consultas % 100_000 == 0:
                print(
                    f"Consultas processadas: {metricas.consultas:,}",
                    flush=True,
                )

    tempo_consultas = perf_counter() - inicio
    return {
        "taxa_desejada": taxa,
        "memoria_filtro_mib": len(filtro.vetor) / (1024 ** 2),
        "tempo_historico_segundos": tempo_historico,
        "tempo_consultas_segundos": tempo_consultas,
        "consultas_processadas": metricas.consultas,
        "consultas_dispensadas": metricas.dispensadas,
        "verificacoes_definitivas": metricas.verificacoes,
        "alarmes_falsos": metricas.falsos_positivos,
        "taxa_observada": metricas.taxa_observada,
        "arquivo_detalhado": str(arquivo_detalhado),
    }
