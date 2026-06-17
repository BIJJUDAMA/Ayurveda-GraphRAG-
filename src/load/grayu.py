class GrayuLoader:
    def __init__(self, client):
        self.client = client

    def load(self):
        print("Loading GRAYU with 'GR_' prefix...")
        
        # 1. Establish Unique Constraints
        print("Establishing constraints...")
        self.client.query("CREATE CONSTRAINT IF NOT EXISTS FOR (n:GRAYU) REQUIRE n.id IS UNIQUE")
        self.client.query("CREATE CONSTRAINT IF NOT EXISTS FOR (n:Disease) REQUIRE n.id IS UNIQUE")
        self.client.query("CREATE CONSTRAINT IF NOT EXISTS FOR (n:Formulation) REQUIRE n.id IS UNIQUE")
        self.client.query("CREATE CONSTRAINT IF NOT EXISTS FOR (n:Plant) REQUIRE n.id IS UNIQUE")

        # 2. Ingest Nodes (Pass 1: Properties and :GRAYU label)
        print("Ingesting nodes (pass 1: properties)...")
        self.client.query("""
            LOAD CSV WITH HEADERS FROM 'file:///graph_nodes.csv' AS row
            MERGE (n:GRAYU {id: 'GR_' + row.id})
            SET n.name = row.name
            SET n += apoc.convert.fromJsonMap(row.attributes)
        """)

        # 3. Add dynamic labels (Pass 2)
        print("Ingesting nodes (pass 2: labels)...")
        self.client.query("""
            LOAD CSV WITH HEADERS FROM 'file:///graph_nodes.csv' AS row
            MATCH (n:GRAYU {id: 'GR_' + row.id})
            WITH n, row.label AS label
            CALL apoc.create.addLabels(n, [label]) YIELD node
            RETURN count(*)
        """)

        # 4. Ingest Relationships
        print("Ingesting INGREDIENT_OF relationships...")
        self.client.query("""
            LOAD CSV WITH HEADERS FROM 'file:///graph_edges.csv' AS row
            WITH row WHERE row.relationship = 'INGREDIENT_OF'
            WITH row, apoc.convert.fromJsonMap(row.properties) AS props
            MATCH (f:GRAYU {id: 'GR_' + row.source})
            MATCH (p:GRAYU {id: 'GR_' + props.pharmacopoeia_ref})
            MERGE (f)-[r:INGREDIENT_OF]->(p)
            SET r += props
        """)

        print("Ingesting ASSOCIATED_WITH relationships...")
        self.client.query("""
            LOAD CSV WITH HEADERS FROM 'file:///graph_edges.csv' AS row
            WITH row WHERE row.relationship = 'ASSOCIATED_WITH'
            MATCH (f:GRAYU {id: 'GR_' + row.source})
            MATCH (d:GRAYU {id: 'GR_' + row.target})
            MERGE (f)-[r:ASSOCIATED_WITH]->(d)
            SET r += apoc.convert.fromJsonMap(row.properties)
        """)

        print("Ingesting TREATMENT_FOR relationships...")
        self.client.query("""
            LOAD CSV WITH HEADERS FROM 'file:///graph_edges.csv' AS row
            WITH row WHERE row.relationship = 'TREATMENT_FOR'
            MATCH (p:GRAYU {id: 'GR_' + row.source})
            MATCH (d:GRAYU {id: 'GR_' + row.target})
            MERGE (p)-[r:TREATMENT_FOR]->(d)
            SET r += apoc.convert.fromJsonMap(row.properties)
        """)
        print("GRAYU loading complete.")
