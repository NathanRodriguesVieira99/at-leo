from cassandra.cluster import Cluster

def main() -> None:
    cluster = Cluster(["127.0.0.1"], port=9042) 
    try:
        session = cluster.connect("at_pb") # KEYSPACE no Cassandra
        result = session.execute(
            "SELECT release_version FROM system.local"
        ).one()
        print(f"Apache Cassandra conectado: v{result.release_version}")
    finally:
        cluster.shutdown()

if __name__ == "__main__":
    main()
