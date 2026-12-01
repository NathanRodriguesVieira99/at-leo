import argparse
from pathlib import Path
from database import connect_cassandra, load_history_file

# Como rodar para ler o historico.txt: 
# python .\main.py --load-history

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--load-history", action="store_true")
    args = parser.parse_args()
    cluster, session = connect_cassandra()
    try:
        if args.load_history:
            path = Path(__file__).with_name("historico.txt")
            processed = load_history_file(session, path)
            print(f"Carga concluída: {processed:,} linhas processadas")
        result = session.execute(
            "SELECT release_version FROM system.local"
        ).one()
        print(f"Apache Cassandra v{result.release_version} conectado")
    finally:
        cluster.shutdown()

if __name__ == "__main__":
    main()
