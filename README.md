# BioGraphRAG

Most AI systems answer biomedical questions by searching for similar text chunks. That works for simple questions, but falls apart the moment you ask something like *"what drugs target proteins associated with Alzheimer's disease?"* — because the answer isn't in any single paragraph. It requires connecting dots across many documents.

BioGraphRAG does that by building a knowledge graph from PubMed abstracts and traversing it at query time, alongside vector search. The result is an answer that's grounded in real papers, traceable step by step, and actually reasons across relationships.

---

## How it works

The pipeline has five steps:

1. **Fetch** — pulls abstracts from PubMed using the NCBI API
2. **Extract** — sends each abstract to a local LLM (Ollama + llama3.1) and extracts structured triples like `(donepezil, Treats, Alzheimer's disease)`
3. **Build** — loads all triples into a Neo4j property graph
4. **Embed** — chunks the abstracts and indexes them with FAISS for vector search
5. **Retrieve** — at query time, combines graph traversal (2-hop ego-graph) with vector similarity, then generates a grounded answer

The frontend is a chat interface served by FastAPI. Everything runs locally — no cloud, no subscription.

---

## Stack

| Layer | Tool |
|---|---|
| LLM | Ollama + llama3.1 (local) |
| Graph DB | Neo4j |
| Vector index | FAISS + sentence-transformers |
| Backend | FastAPI |
| Frontend | HTML/CSS/JS |

---

## Getting started

You'll need [Ollama](https://ollama.com/download) and [Neo4j Desktop](https://neo4j.com/download) installed before running anything.

```bash
git clone https://github.com/abigailsylvie/biographrag
cd biographrag

python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt

cp .env.example .env         # add your email and Neo4j password
```

Pull the model and start Ollama:
```bash
ollama pull llama3.1
ollama serve
```

Run the pipeline in order:
```bash
python src/ingest.py         # fetch PubMed abstracts
python src/extract.py        # extract triples (this takes a while)
python src/build_graph.py    # load into Neo4j
python src/embed.py          # build FAISS index
```

Launch the app:
```bash
uvicorn app.backend:app --port 8000
# then open app/index.html in your browser
```

---

## Project structure

```
src/
  ingest.py        fetch abstracts from PubMed
  extract.py       LLM triple extraction
  build_graph.py   load triples into Neo4j
  analyze.py       graph stats and hub nodes
  embed.py         FAISS vector index
  retrieve.py      hybrid GraphRAG retriever
  evaluate.py      precision / recall / F1

app/
  backend.py       FastAPI server
  index.html       chat UI

eval/
  gold_qa.jsonl    20 hand-labeled Q&A pairs
```

---

## What's working and what's not

The system answers questions well when the relevant entities appear frequently in the corpus. Graph traversal adds real value on multi-hop questions — it can connect a drug to a protein to a disease across separate abstracts, which pure vector search can't do.

The main limitation right now is entity normalization. "Alzheimer's disease", "AD", and "Alzheimer disease" are three different nodes in the graph, which fragments the traversal. A proper biomedical NER model like PubMedBERT would fix this — it's the next thing on the list.

Evaluation is also incomplete. The current F1 scorer measures entity overlap, which is a proxy metric at best. A proper eval would use LLM-as-judge on answer quality, which is planned as a future contribution.

---

## Future work

- Replace rule-based entity normalization with PubMedBERT NER
- Add LLM-as-judge evaluation (answer quality, not just entity F1)
- Extend to full-text articles via PubMed Central
- Add Leiden community detection for global "what are the main themes" queries
- Support other disease domains beyond Alzheimer's
