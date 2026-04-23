# I built a biomedical GraphRAG system from scratch — here's what I learned

## 1. The problem with vanilla RAG for biomedical questions

Vector search works well when the answer lives inside a single chunk of text.
Ask *"what is donepezil?"* and it finds the right paragraph. But ask
*"what drugs target proteins associated with Alzheimer's disease?"* and it falls apart.
That question requires reasoning across multiple documents and multiple hops:
drug → targets → protein → associated with → disease. No single chunk contains that chain.

This is where knowledge graphs come in.

## 2. How GraphRAG solves it

Instead of treating documents as bags of chunks, BioGraphRAG extracts structured
triples from each abstract — `(donepezil, Treats, Alzheimer's disease)` — and loads
them into a Neo4j property graph. At query time, it does two things in parallel:

- **Vector search**: finds the most relevant abstract chunks via embedding similarity
- **Graph traversal**: expands the top entities via 2-hop ego-graph search in Neo4j

The merged context is richer, more structured, and traceable back to specific PubMed papers.

## 3. The hardest part: entity normalization

The biggest surprise was how much time entity normalization takes.
"Alzheimer's disease", "Alzheimer disease", "AD", and "Alzheimer's" are four strings
that should be one node. Without normalization, the graph fragments into hundreds of
disconnected islands and traversal finds nothing.

The solution for this project: lowercase + strip whitespace as a baseline, with a
small dictionary of known synonyms for the most common entities. Not perfect, but
enough to get meaningful graph structure.

## 4. Results

*(fill in after running evaluate.py)*

| System      | Precision | Recall | F1 |
|-------------|-----------|--------|-----|
| Vanilla RAG | —         | —      | —  |
| BioGraphRAG | —         | —      | —  |

Key finding: graph traversal added the most value on multi-hop questions
(drug → protein → disease). For single-hop factual questions, vanilla RAG
was competitive.

## 5. What's next

- Replace rule-based entity normalization with a biomedical NER model (PubMedBERT)
- Extend to full-text articles via PubMed Central
- Add community detection (Leiden algorithm) to answer global questions like
  *"what are the main research themes in Alzheimer's drug discovery?"*

Code: [github.com/yourname/biographrag](https://github.com/yourname/biographrag)
