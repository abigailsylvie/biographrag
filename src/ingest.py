"""
Session 1 — Fetch PubMed abstracts and save to data/abstracts.jsonl
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import time
from pathlib import Path
from Bio import Entrez
from tqdm import tqdm
from config import NCBI_EMAIL, PUBMED_QUERY, PUBMED_MAX_DOCS, ABSTRACTS_FILE

Entrez.email = NCBI_EMAIL


def search_pubmed(query: str, max_results: int) -> list[str]:
    handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results)
    record = Entrez.read(handle)
    handle.close()
    return record["IdList"]


def fetch_abstracts(pmids: list[str]) -> list[dict]:
    abstracts = []
    for i in tqdm(range(0, len(pmids), 50), desc="Fetching"):
        batch = pmids[i:i + 50]
        handle = Entrez.efetch(db="pubmed", id=batch, rettype="abstract", retmode="xml")
        records = Entrez.read(handle)
        handle.close()
        for article in records["PubmedArticle"]:
            try:
                pmid     = str(article["MedlineCitation"]["PMID"])
                title    = str(article["MedlineCitation"]["Article"]["ArticleTitle"])
                abs_text = article["MedlineCitation"]["Article"].get("Abstract", {}).get("AbstractText", [])
                abstract = " ".join(str(t) for t in abs_text).strip()
                if abstract:
                    abstracts.append({"pmid": pmid, "title": title, "abstract": abstract})
            except Exception:
                pass
        time.sleep(0.4)
    return abstracts


def main():
    Path(DATA_DIR := "data").mkdir(exist_ok=True)
    print(f"Searching: '{PUBMED_QUERY}' (max {PUBMED_MAX_DOCS})")
    pmids     = search_pubmed(PUBMED_QUERY, PUBMED_MAX_DOCS)
    abstracts = fetch_abstracts(pmids)
    with open(ABSTRACTS_FILE, "w") as f:
        for doc in abstracts:
            f.write(json.dumps(doc) + "\n")
    print(f"✅ {len(abstracts)} abstracts → {ABSTRACTS_FILE}")


if __name__ == "__main__":
    main()
