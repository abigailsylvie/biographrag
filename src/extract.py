"""
Session 2 — Extract biomedical triples using Ollama (local, fully free).
Resume-safe: re-running skips already processed abstracts.
Output: data/triples.jsonl
"""
import json
import time
import os
import requests
from tqdm import tqdm
from config import OLLAMA_URL, OLLAMA_MODEL, PREDICATES, ABSTRACTS_FILE, TRIPLES_FILE

SYSTEM = (
    "You are a biomedical knowledge graph expert. "
    "Extract subject-predicate-object triples from the given abstract. "
    "Return ONLY a JSON array, no explanation, no markdown fences."
)


def build_prompt(abstract: str) -> str:
    return f"""Extract biomedical triples from this abstract.

Allowed predicates (use exact strings): {", ".join(PREDICATES)}
Entity types: Drug, Protein, Disease, Gene, Anatomy

Rules:
- subject and object must be entity names from the text (plain strings)
- predicate must be one of the allowed predicates
- return [] if no valid triple exists
- up to 15 triples max

Return format: [{{"subject": "...", "predicate": "...", "object": "..."}}]

Abstract:
{abstract}"""


def call_ollama(abstract: str) -> list[dict]:
    try:
        resp = requests.post(OLLAMA_URL, json={
            "model":  OLLAMA_MODEL,
            "prompt": SYSTEM + "\n\n" + build_prompt(abstract),
            "stream": False,
        }, timeout=120)
        data = resp.json()
        raw = (data.get("response") or data.get("message", {}).get("content") or "").strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        start = raw.find("[")
        end   = raw.rfind("]") + 1
        if start == -1 or end == 0:
            return []
        triples = json.loads(raw[start:end])
        return [
            t for t in triples
            if isinstance(t.get("subject"),    str)
            and isinstance(t.get("predicate"), str)
            and isinstance(t.get("object"),    str)
            and t["predicate"] in PREDICATES
        ]
    except Exception as e:
        print(f"  error: {e}")
        return []


def load_already_processed() -> set:
    """Return pmids already saved — allows safe resume after interruption."""
    done = set()
    if os.path.exists(TRIPLES_FILE):
        with open(TRIPLES_FILE) as f:
            for line in f:
                try:
                    done.add(json.loads(line)["pmid"])
                except Exception:
                    pass
    return done


def main():
    with open(ABSTRACTS_FILE) as f:
        docs = [json.loads(l) for l in f]

    already_done = load_already_processed()
    remaining    = [d for d in docs if d["pmid"] not in already_done]

    print(f"Total abstracts : {len(docs)}")
    print(f"Already done    : {len(already_done)}")
    print(f"Remaining       : {len(remaining)}")

    if not remaining:
        print("✅ All abstracts already processed.")
        return

    print(f"\nExtracting with {OLLAMA_MODEL} (this will take a while)...")
    with open(TRIPLES_FILE, "a") as out:    # append — never overwrites done work
        for doc in tqdm(remaining):
            triples = call_ollama(doc["abstract"])
            out.write(json.dumps({"pmid": doc["pmid"], "triples": triples}) + "\n")
            out.flush()                     # write to disk immediately

    total = len(already_done) + len(remaining)
    print(f"\n✅ Done — {total} abstracts → {TRIPLES_FILE}")


if __name__ == "__main__":
    main()