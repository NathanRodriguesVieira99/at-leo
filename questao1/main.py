import argparse
from pathlib import Path
import sys
from time import perf_counter

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from questao1.database import connect_cassandra, load_history_file
from questao1.experimentos import (
    executar_configuracao_personalizada,
    executar_experimentos,
)

#######################################
# Comandos para executar a Questão 1
#
# Na raiz do projeto, iniciar o Cassandra:
# docker compose up -d
#
# Conferir o keyspace e a tabela no cqlsh:
# docker exec -it cassandra-at-1 cqlsh
# DESCRIBE KEYSPACES;
# USE at_pb;
# DESCRIBE TABLE historico;
# EXIT;
#
# Dentro de questao1, carregar o histórico uma única vez (demora um pouco):
# python main.py --load-database --historico "historico.txt"
#
# Executar A (5%), B (1%) e C (0,1%):
# python main.py --run-experiments --historico "historico.txt" --consultas "consultas.txt" --registros-esperados 2000000 --saida "resultados"
#
# Executar uma taxa personalizada, por exemplo 2%:
# python main.py --run-single --historico "historico.txt" --consultas "consultas.txt" --registros-esperados 2000000 --taxa-falsos-positivos 0.02 --saida "resultados"
#
# Na raiz do projeto, executar os testes:
# python -m unittest -v questao1.test_bloom_filter
#######################################

def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Filtro de Bloom Sentinela e experimentos do enunciado."
    )
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument(
        "--load-database",
        action="store_true",
        help="Carrega o histórico no Cassandra; executar uma vez.",
    )
    modo.add_argument(
        "--run-experiments",
        action="store_true",
        help="Executa as configurações A, B e C.",
    )
    modo.add_argument(
        "--run-single",
        action="store_true",
        help="Executa um experimento com taxa personalizada.",
    )
    parser.add_argument(
        "--historico",
        type=Path,
        default=Path(__file__).with_name("historico.txt"),
    )
    parser.add_argument(
        "--consultas",
        type=Path,
        default=Path(__file__).with_name("consultas.txt"),
    )
    parser.add_argument("--registros-esperados", type=int, default=2_000_000)
    parser.add_argument("--taxa-falsos-positivos", type=float, default=0.01)
    parser.add_argument(
        "--saida",
        type=Path,
        default=Path(__file__).with_name("resultados"),
    )
    parser.add_argument("--concorrencia-consultas", type=int, default=100)
    return parser


def main() -> None:
    parser = criar_parser()
    args = parser.parse_args()

    if not args.historico.is_file():
        parser.error(f"Arquivo histórico não encontrado: {args.historico}")
    if args.registros_esperados <= 0:
        parser.error("--registros-esperados deve ser maior que zero")
    if not 0 < args.taxa_falsos_positivos < 1:
        parser.error("--taxa-falsos-positivos deve estar entre 0 e 1")
    if args.concorrencia_consultas <= 0:
        parser.error("--concorrencia-consultas deve ser maior que zero")
    if (args.run_experiments or args.run_single) and not args.consultas.is_file():
        parser.error(f"Arquivo de consultas não encontrado: {args.consultas}")

    cluster, session = connect_cassandra()
    try:
        version = session.execute(
            "SELECT release_version FROM system.local"
        ).one()
        print(f"Apache Cassandra v{version.release_version} conectado")

        if args.load_database:
            inicio = perf_counter()
            processados = load_history_file(session, args.historico)
            print(
                f"Carga no Cassandra concluída: {processados:,} registros "
                f"em {perf_counter() - inicio:.3f} s"
            )
        elif args.run_experiments:
            executar_experimentos(
                session,
                args.historico,
                args.consultas,
                args.registros_esperados,
                args.saida,
                args.concorrencia_consultas,
            )
        else:
            executar_configuracao_personalizada(
                session,
                args.historico,
                args.consultas,
                args.registros_esperados,
                args.taxa_falsos_positivos,
                args.saida,
                args.concorrencia_consultas,
            )
    finally:
        cluster.shutdown()


if __name__ == "__main__":
    main()
