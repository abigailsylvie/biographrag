"""
Session 5 — Embed abstract chunks into a FAISS vector index.
Output: data/embeddings/faiss.index + data/embeddings/metadata.jsonl
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import faiss
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
from config import EMBED_MODEL, ABSTRACTS_FILE, FAISS_INDEX, EMBED_META

model = SentenceTransformer(EMBED_MODEL)


def chunk_text(text: str, size: int = 200, overlap: int = 50) -> list[str]:
    words  = text.split()
    chunks = []
    for i in range(0, len(words), size - overlap):
        chunk = " ".join(words[i:i + size])
        if chunk:
            chunks.append(chunk)
    return chunks


def main():
    Path("data/embeddings").mkdir(parents=True, exist_ok=True)

    with open(ABSTRACTS_FILE) as f:
        docs = [json.loads(l) for l in f]

    texts, meta = [], []
    for doc in docs:
        for chunk in chunk_text(doc["abstract"]):
            texts.append(chunk)
            meta.append({"pmid": doc["pmid"], "title": doc["title"], "text": chunk})

    print(f"Embedding {len(texts)} chunks with {EMBED_MODEL}...")
    vectors = model.encode(texts, show_progress_bar=True, batch_size=64)
    vectors = np.array(vectors, dtype="float32")

    index = faiss.IndexFlatL2(vectors.shape[1])
    index.add(vectors)
    faiss.write_index(index, FAISS_INDEX)

    with open(EMBED_META, "w") as f:
        for m in meta:
            f.write(json.dumps(m) + "\n")

    print(f"✅ FAISS index saved ({index.ntotal} vectors) → {FAISS_INDEX}")


if __name__ == "__main__":
    main()
