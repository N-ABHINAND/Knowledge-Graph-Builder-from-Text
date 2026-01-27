from neo4j import GraphDatabase
import os

# Default fallback if env vars not set, stripping whitespace to avoid copy-paste errors
URI = os.getenv("NEO4J_URI", "bolt://localhost:7687").strip()
USER = os.getenv("NEO4J_USER", "neo4j").strip()
PASSWORD = os.getenv("NEO4J_PASSWORD", "password").strip()
AUTH = (USER, PASSWORD)

class GraphDB:
    def __init__(self):
        print(f"DEBUG: Connecting to Neo4j at {URI}")
        self.connection_error = None
        try:
            self.driver = GraphDatabase.driver(URI, auth=AUTH)
            self.driver.verify_connectivity()
            print("DEBUG: Neo4j connection verified.")
        except Exception as e:
            self.connection_error = str(e)
            print(f"CRITICAL: Neo4j connection failed: {e}")

    def is_connected(self):
        """Check if the driver is initialized and connected."""
        if self.connection_error:
            return False, self.connection_error
        try:
            self.driver.verify_connectivity()
            return True, "Connected"
        except Exception as e:
            self.connection_error = str(e)
            return False, str(e)

    def close(self):
        self.driver.close()

    def clear_database(self):
        """Wipe everything!"""
        def _clear(tx):
            tx.run("MATCH (n) DETACH DELETE n")
        try:
            with self.driver.session() as session:
                session.execute_write(_clear)
            print("INFO: Database cleared.")
            return True, None
        except Exception as e:
            print(f"ERROR: Failed to clear database: {e}")
            return False, str(e)

    def create_graph(self, entities, relationships):
        """
        Ingest parsed data into Neo4j with atomic transactions.
        """
        def _create_nodes(tx, entities):
            count = 0
            for ent in entities:
                label = ent.get('label', 'UNKNOWN')
                name = ent.get('name')
                color = ent.get('color', '#94a3b8')
                if not name: continue
                safe_label = "".join(c for c in label if c.isalnum())
                query = f"MERGE (n:`{safe_label}` {{name: $name}}) SET n.color = $color"
                tx.run(query, name=name, color=color)
                count += 1
            return count

        def _create_rels(tx, relationships):
            count = 0
            for source, rel_type, target, s_idx in relationships:
                safe_rel = "".join(c for c in rel_type if c.isalnum() or c == '_')
                query = f"""
                MATCH (a {{name: $source}}), (b {{name: $target}})
                MERGE (a)-[r:`{safe_rel}`]->(b)
                SET r.s_idx = $s_idx
                """
                tx.run(query, source=source, target=target, s_idx=s_idx)
                count += 1
            return count

        try:
            with self.driver.session() as session:
                n_count = session.execute_write(_create_nodes, entities)
                r_count = session.execute_write(_create_rels, relationships)
                print(f"INFO: Persistence complete. {n_count} nodes, {r_count} rels.")
                return True, None
        except Exception as e:
            print(f"ERROR: Graph creation failed: {e}")
            return False, str(e)

    def get_visualization_data(self):
        """Retrieve all nodes and rels for frontend visualization."""
        nodes = []
        edges = []
        try:
            with self.driver.session() as session:
                # Use a single query for nodes to ensure consistency
                result = session.run("MATCH (n) RETURN n.name AS id, n.name AS label, labels(n) AS params, n.color as color")
                for record in result:
                    labels = record["params"]
                    group = labels[0] if labels else "unknown"
                    nodes.append({
                        "id": record["id"],
                        "label": record["label"],
                        "group": group,
                        "color": record["color"] or "#94a3b8"
                    })
                
                # Get relationships
                result = session.run("MATCH (a)-[r]->(b) RETURN a.name AS source, type(r) AS label, b.name AS target, r.s_idx as s_idx")
                for record in result:
                    edges.append({
                        "from": record["source"],
                        "to": record["target"],
                        "label": record["label"],
                        "arrows": "to",
                        "s_idx": record["s_idx"]  # Pass payload
                    })
            print(f"INFO: Dispatching {len(nodes)} nodes and {len(edges)} edges to UI.")
            return {"nodes": nodes, "edges": edges}, None
        except Exception as e:
            print(f"ERROR: Visualization data failed: {e}")
            return {"nodes": [], "edges": []}, str(e)

    def search_graph(self, query_term):
        """Find a node and its immediate neighbors."""
        results = []
        try:
            with self.driver.session() as session:
                cypher = """
                MATCH (n)-[r]-(m)
                WHERE toLower(n.name) CONTAINS toLower($term)
                RETURN n.name as source, type(r) as rel, m.name as target
                LIMIT 50
                """
                res = session.run(cypher, term=query_term)
                for record in res:
                    results.append(f"{record['source']} --[{record['rel']}]--> {record['target']}")
        except Exception as e:
            print(f"ERROR: Search failed: {e}")
        return results
