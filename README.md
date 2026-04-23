# BioGraphRAG

A GraphRAG system that answers biomedical questions by reasoning over a knowledge graph built from PubMed abstracts — running fully locally with Ollama and Neo4j.

## What it does

Instead of dumb vector search, BioGraphRAG traverses a graph of
`Drug → Targets → Protein → Associated_with → Disease` to answer multi-hop questions like:
venv\Scripts\activate
> *"What drugs target proteins involved in Alzheimer's disease?"*

The answer is traceable, grounded in real PubMed papers, and visualized as a graph path.

## Architecture

```
PubMed API → abstracts.jsonl
     ↓
Ollama (llama3.1) → triples.jsonl
     ↓
Neo4j property graph ←→ FAISS vector index
     ↓
Hybrid retriever (graph traversal + vector search)
     ↓
Ollama → grounded answer + graph path + PubMed sources
     ↓
Streamlit app
```

## Quick start

```bash
git clone https://github.com/yourname/biographrag
cd biographrag

pip install -r requirements.txt
cp .env.example .env          # fill in your email and Neo4j password

# make sure Ollama is running
ollama serve &
ollama pull llama3.1

# run the full pipeline
python src/ingest.py          # fetch 500 PubMed abstracts
python src/extract.py         # extract triples with llama3.1
python src/build_graph.py     # load into Neo4j
python src/embed.py           # build FAISS index

# launch the demo
streamlit run app/app.py
```

## Results

| System      | Avg F1 |
|-------------|--------|
| Vanilla RAG | —      |
| BioGraphRAG | —      |

*(fill in after running `python src/evaluate.py`)*

## Project structure

```
src/              core pipeline — ingest → extract → build → embed → retrieve → evaluate
app/              Streamlit demo + PyVis graph visualizer
eval/             20 gold Q&A pairs + evaluation script
```

## Limitations

- LLM extraction quality depends on model size — llama3.1:70b gives better triples
- Entity normalization is rule-based (lowercasing) — not perfect for synonyms
- Only covers abstracts, not full-text articles
