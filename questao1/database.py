from pathlib import Path
from cassandra.concurrent import execute_concurrent_with_args
from cassandra.cluster import Cluster


def connect_cassandra():
    cluster = Cluster(["127.0.0.1"], port=9042) # localhost:9042
    try:
        session = cluster.connect("at_pb") # KEYSPACE do Cassandra
    except Exception:
        cluster.shutdown()
        raise
    return cluster, session


def load_history_file(session, path):
    insert = session.prepare(
        "INSERT INTO historico (identificador) VALUES (?)"
    )

    def rows():
        with path.open("r", encoding="utf-8") as history_file:
            for line in history_file:
                identifier = line.rstrip("\r\n")
                if identifier:
                    yield (identifier,)

    results = execute_concurrent_with_args(
        session,  
        insert,
        rows(),
        concurrency=2000, # 
        raise_on_first_error=True,
        results_generator=True,
    )

    processed = 0
    for _ in results:
        processed += 1
        if processed % 100_000 == 0:
            print(f"Processados: {processed:,}")

    return processed
  

