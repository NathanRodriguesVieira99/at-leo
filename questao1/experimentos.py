import csv
from collections.abc import Iterable
from pathlib import Path

from .database import create_history_batch_lookup
from .processamento import executar_configuracao

TAXAS_EXPERIMENTO = (0.05, 0.01, 0.001)


def executar_configuracoes(
    session,
    historico: Path,
    consultas: Path,
    registros_esperados: int,
    saida: Path,
    concorrencia_consultas: int,
    configuracoes: Iterable[tuple[str, float]],
    nome_relatorio: str,
) -> None:
    saida.mkdir(parents=True, exist_ok=True)
    buscar_em_lote = create_history_batch_lookup(
        session,
        concurrency=concorrencia_consultas,
    )
    resultados = []

    for nome, taxa in configuracoes:
        detalhe = saida / f"detalhes_{nome}.csv"
        print(f"Configuração {nome}: taxa desejada {taxa:.1%}", flush=True)
        resultado = executar_configuracao(
            historico,
            consultas,
            registros_esperados,
            taxa,
            buscar_em_lote,
            detalhe,
        )
        resultados.append(resultado)
        print(
            f"Configuração {nome} concluída: "
            f"{resultado['consultas_processadas']:,} consultas, "
            f"{resultado['verificacoes_definitivas']:,} verificações definitivas",
            flush=True,
        )

    relatorio = saida / nome_relatorio
    with relatorio.open("w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=resultados[0].keys())
        escritor.writeheader()
        escritor.writerows(resultados)
    print(f"Relatório comparativo: {relatorio}")


def executar_experimentos(
    session,
    historico: Path,
    consultas: Path,
    registros_esperados: int,
    saida: Path,
    concorrencia_consultas: int,
) -> None:
    configuracoes = zip(("A", "B", "C"), TAXAS_EXPERIMENTO)
    executar_configuracoes(
        session,
        historico,
        consultas,
        registros_esperados,
        saida,
        concorrencia_consultas,
        configuracoes,
        "metricas_experimentos.csv",
    )


def executar_configuracao_personalizada(
    session,
    historico: Path,
    consultas: Path,
    registros_esperados: int,
    taxa: float,
    saida: Path,
    concorrencia_consultas: int,
) -> None:
    executar_configuracoes(
        session,
        historico,
        consultas,
        registros_esperados,
        saida,
        concorrencia_consultas,
        (("personalizada", taxa),),
        "metricas_personalizadas.csv",
    )
