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
        with path.open("r", encoding="utf-8-sig") as history_file:
            for line in history_file:
                identifier = line.rstrip("\r\n")
                if identifier:
                    yield (identifier,)

    results = execute_concurrent_with_args(
        session,  
        insert,
        rows(),
        concurrency=1000,
        raise_on_first_error=True,
        results_generator=True,
    )

    processed = 0
    for _ in results:
        processed += 1
    return processed


def create_history_lookup(session):
    lookup = session.prepare(
        "SELECT identificador FROM historico WHERE identificador = ?"
    )

    def exists(identifier):
        row = session.execute(lookup, (identifier,)).one()
        return row is not None

    return exists


def create_history_batch_lookup(session, concurrency=100):
    if concurrency < 1:
        raise ValueError("A concorrência deve ser maior que zero.")

    lookup = session.prepare(
        "SELECT identificador FROM historico WHERE identificador = ?"
    )

    def exists_many(identifiers):
        results = execute_concurrent_with_args(
            session,
            lookup,
            ((identifier,) for identifier in identifiers),
            concurrency=concurrency,
            raise_on_first_error=True,
            results_generator=True,
        )
        for success, result in results:
            if not success:
                raise RuntimeError("Falha na consulta ao Cassandra.")
            yield result.one() is not None

    return exists_many

