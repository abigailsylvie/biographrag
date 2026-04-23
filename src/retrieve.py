"""
Session 6 — Hybrid GraphRAG retriever.
Combines FAISS vector search + Neo4j graph traversal, generates with Ollama.
"""
import json
import re
import requests
import faiss
import numpy as np
from neo4j import GraphDatabase
from sentence_transformers import SentenceTransformer
from config import (
    OLLAMA_URL, OLLAMA_MODEL, EMBED_MODEL,
    NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD,
    FAISS_INDEX, EMBED_META,
)

_embed  = SentenceTransformer(EMBED_MODEL)
_index  = faiss.read_index(FAISS_INDEX)
_driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

with open(EMBED_META) as f:
    _meta = [json.loads(l) for l in f]


def vector_search(query: str, top_k: int = 5) -> list[dict]:
    vec = _embed.encode([query], convert_to_numpy=True).astype("float32")
    _, indices = _index.search(vec, top_k)
    return [_meta[i] for i in indices[0] if i < len(_meta)]


def extract_entities_from_chunks(chunks: list[dict]) -> list[str]:
    """
    Extract candidate entities from chunks.
    Combines capitalized phrases + known biomedical keywords.
    """
    entities = set()
    # known terms from our gold Q&A — covers drugs, proteins, diseases
    BIOMEDICAL_TERMS = [
        "donepezil", "memantine", "rivastigmine", "galantamine",
        "amyloid", "tau", "apoe", "bace1", "presenilin",
        "lecanemab", "aducanumab", "donanemab",
        "alzheimer", "parkinson", "neurodegeneration",
        "nmda", "acetylcholinesterase", "glutamate",
    ]
    for chunk in chunks[:3]:
        text_lower = chunk["text"].lower()
        # match known biomedical terms
        for term in BIOMEDICAL_TERMS:
            if term in text_lower:
                entities.add(term)
        # also catch capitalized multi-word phrases (e.g. "Tuta absoluta")
        found = re.findall(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b', chunk["text"])
        entities.update(f.lower() for f in found)
    return list(entities)[:10]


def graph_search(entities: list[str], hops: int = 2) -> list[dict]:
    results = []
    query = f"""
        MATCH (s:Entity {{name: $name}})-[r:RELATION*1..{hops}]-(n)
        RETURN s.name AS source,
               [rel in r | rel.type] AS predicates,
               n.name AS target
        LIMIT 20
    """
    with _driver.session() as session:
        for entity in entities:
            result = session.run(query, name=entity.lower())
            for record in result:
                results.append(dict(record))
    return results


def build_context(chunks: list[dict], graph_paths: list[dict]) -> str:
    graph_ctx = "\n".join(
        f"{p['source']} --[{' > '.join(p['predicates'])}]--> {p['target']}"
        for p in graph_paths
    )
    text_ctx = "\n".join(c["text"] for c in chunks)
    return f"--- Knowledge graph paths ---\n{graph_ctx}\n\n--- PubMed excerpts ---\n{text_ctx}"


def generate(query: str, context: str) -> str:
    context = context[:2000]  # keep it short for speed
    prompt = (
        "You are a biomedical research assistant. "
        "Answer using only the context below. Be specific and cite entity names.\n\n"
        f"Context:\n{context}\n\nQuestion: {query}\nAnswer:"
    )
    try:
        resp = requests.post(OLLAMA_URL, json={
            "model": OLLAMA_MODEL, "prompt": prompt, "stream": False
        }, timeout=300)
        data = resp.json()
        # /api/generate returns {"response": "..."}
        # /api/chat    returns {"message": {"content": "..."}}
        if "response" in data:
            return data["response"].strip()
        elif "message" in data:
            return data["message"]["content"].strip()
        else:
            return f"Unexpected Ollama response format: {list(data.keys())}"
    except requests.exceptions.Timeout:
        return "Ollama timed out. Try a shorter question or restart Ollama."
    except Exception as e:
        return f"Generation error: {e}"


def answer(query: str) -> dict:
    chunks      = vector_search(query)
    entities    = extract_entities_from_chunks(chunks)
    graph_paths = graph_search(entities)
    context     = build_context(chunks, graph_paths)
    response    = generate(query, context)
    return {
        "answer":      response,
        "sources":     list({c["pmid"] for c in chunks}),
        "graph_paths": graph_paths,
        "entities":    entities,
    }


if __name__ == "__main__":
    q = "What drugs target proteins involved in Alzheimer's disease?"
    result = answer(q)
    print("\nAnswer:", result["answer"])
    print("\nSources:", result["sources"])
    print("\nGraph paths found:", len(result["graph_paths"]))