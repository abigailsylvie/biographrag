import os
from dotenv import load_dotenv

load_dotenv()

# --- API keys ---
NCBI_EMAIL = os.getenv("NCBI_EMAIL", "your@email.com")

# --- Ollama (local, no API key needed) ---
OLLAMA_URL   = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")

# --- Neo4j ---
NEO4J_URI      = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER     = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# --- Embedding model (local, no API needed) ---
EMBED_MODEL = "all-MiniLM-L6-v2"

# --- Paths ---
DATA_DIR       = "data"
ABSTRACTS_FILE = f"{DATA_DIR}/abstracts.jsonl"
TRIPLES_FILE   = f"{DATA_DIR}/triples.jsonl"
GRAPH_FILE     = f"{DATA_DIR}/graph_export.json"
FAISS_INDEX    = f"{DATA_DIR}/embeddings/faiss.index"
EMBED_META     = f"{DATA_DIR}/embeddings/metadata.jsonl"
GOLD_QA_FILE   = "eval/gold_qa.jsonl"

# --- PubMed ---
PUBMED_QUERY    = "Alzheimer's disease"
PUBMED_MAX_DOCS = 500

# --- Extraction ---
PREDICATES = [
    "Treats",
    "Causes",
    "Targets",
    "Associated_with",
    "Inhibits",
    "Expressed_in",
    "Located_in",
    "Interacts_with",
]

ENTITY_TYPES = ["Drug", "Protein", "Disease", "Gene", "Anatomy"]
