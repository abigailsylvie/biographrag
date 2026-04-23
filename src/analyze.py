"""
Session 4 — Graph statistics, hub nodes, community detection.
Reads from Neo4j and exports a NetworkX graph for analysis.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import networkx as nx
from neo4j import GraphDatabase
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


def load_graph_from_neo4j() -> nx.DiGraph:
    G = nx.DiGraph()
    with driver.session() as session:
        result = session.run("MATCH (s)-[r:RELATION]->(o) RETURN s.name, r.type, o.name, r.count")
        for record in result:
            s, p, o, count = record["s.name"], record["r.type"], record["o.name"], record["r.count"]
            G.add_node(s)
            G.add_node(o)
            G.add_edge(s, o, predicate=p, count=count)
    return G


def main():
    print("Loading graph from Neo4j...")
    G = load_graph_from_neo4j()

    print(f"\nNodes : {G.number_of_nodes()}")
    print(f"Edges : {G.number_of_edges()}")

    # top hub nodes by degree
    centrality = nx.degree_centrality(G)
    top10 = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:10]
    print("\nTop 10 hub nodes:")
    for name, score in top10:
        print(f"  {name:<40} {score:.4f}")

    # most cited edges
    edges = [(u, v, d["predicate"], d["count"]) for u, v, d in G.edges(data=True)]
    top_edges = sorted(edges, key=lambda x: x[3], reverse=True)[:10]
    print("\nTop 10 most cited relations:")
    for s, o, p, c in top_edges:
        print(f"  {s} --[{p}]--> {o}  (count: {c})")

    # export for notebooks
    data = {
        "nodes": [{"id": n} for n in G.nodes()],
        "edges": [{"source": u, "target": v, "predicate": d["predicate"]} for u, v, d in G.edges(data=True)],
    }
    with open("data/graph_export.json", "w") as f:
        json.dump(data, f)
    print("\n✅ Graph exported to data/graph_export.json")

    driver.close()


if __name__ == "__main__":
    main()
