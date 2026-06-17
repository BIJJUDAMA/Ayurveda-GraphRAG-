from neo4j import GraphDatabase

class Neo4jClient:
    def __init__(self, uri, user, password, logger=None):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.logger = logger

    def close(self):
        self.driver.close()

    def query(self, cypher, parameters=None):
        with self.driver.session() as session:
            result = session.run(cypher, parameters)
            consumed = result.consume()
            if self.logger:
                self.logger.log_graph_query(cypher, 0, parameters) # consume() doesn't return count directly easily without data
            return consumed

    def run_query(self, cypher, parameters=None):
        """Returns the full result set."""
        with self.driver.session() as session:
            result = session.run(cypher, parameters)
            data = result.data()
            if self.logger:
                self.logger.log_graph_query(cypher, len(data), parameters)
            return data

    def wipe_database(self):
        print("Wiping database and clearing schema...")
        self.query("MATCH (n) DETACH DELETE n")
        self.query("CALL apoc.schema.assert({}, {})")
