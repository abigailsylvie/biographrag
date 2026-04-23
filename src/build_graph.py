"""
Session 3 — Load extracted triples into Neo4j as a property graph.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
from neo4j import GraphDatabase
from tqdm import tqdm
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, TRIPLES_FILE

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


def normalize(name: str) -> str:
    """Lowercase + strip so 'Alzheimer' and 'alzheimer' become one node."""
    return name.strip().lower()


def insert_triple(tx, subject: str, predicate: str, obj: str, pmid: str):
    tx.run("""
        MERGE (s:Entity {name: $subject})
        MERGE (o:Entity {name: $object})
        MERGE (s)-[r:RELATION {type: $predicate}]->(o)
        ON CREATE SET r.pmids = [$pmid], r.count = 1
        ON MATCH  SET r.pmids = r.pmids + $pmid, r.count = r.count + 1
    """, subject=normalize(subject), predicate=predicate,
         object=normalize(obj), pmid=pmid)


def main():
    with open(TRIPLES_FILE) as f:
        records = [json.loads(l) for l in f]

    total = 0
    with driver.session() as session:
        for record in tqdm(records, desc="Inserting"):
            for triple in record["triples"]:
                session.execute_write(
                    insert_triple,
                    triple["subject"],
                    triple["predicate"],
                    triple["object"],
                    record["pmid"],
                )
                total += 1

    print(f"✅ {total} triples inserted into Neo4j")
    driver.close()


if __name__ == "__main__":
    main()
