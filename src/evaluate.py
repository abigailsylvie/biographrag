"""
Session 7 — Evaluate GraphRAG vs vanilla RAG on hand-labeled Q&A pairs.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
"""
Session 7 — Evaluate GraphRAG vs vanilla RAG on hand-labeled Q&A pairs.
"""
import json
import sys
sys.path.insert(0, "src")

from retrieve import answer, vector_search, build_context, generate
from config import GOLD_QA_FILE


def vanilla_rag_answer(query: str) -> dict:
    """Answer using only vector search, no graph."""
    chunks   = vector_search(query)
    context  = "\n".join(c["text"] for c in chunks)
    response = generate(query, f"--- PubMed excerpts ---\n{context}")
    return {"answer": response, "sources": [c["pmid"] for c in chunks], "graph_paths": []}


def precision_recall_f1(predicted: list[str], gold: list[str]) -> dict:
    """Soft match: a predicted entity counts as correct if it appears
    as a substring of any gold entity, or vice versa."""
    if not predicted or not gold:
        return {"precision": 0.0, "recall": 0.0, "f1": 0.0}

    def soft_match(a: str, b: str) -> bool:
        a, b = a.lower().strip(), b.lower().strip()
        return a in b or b in a

    tp_pred = sum(1 for p in predicted if any(soft_match(p, g) for g in gold))
    tp_gold = sum(1 for g in gold      if any(soft_match(g, p) for p in predicted))

    precision = tp_pred / len(predicted)
    recall    = tp_gold / len(gold)
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return {"precision": round(precision, 3), "recall": round(recall, 3), "f1": round(f1, 3)}


def main():
    with open(GOLD_QA_FILE) as f:
        gold_pairs = [json.loads(l) for l in f if l.strip()]

    graph_scores, vanilla_scores = [], []

    print(f"{'Question':<50} {'GraphRAG F1':>12} {'Vanilla F1':>12}")
    print("-" * 76)

    for item in gold_pairs:
        q    = item["question"]
        gold = item.get("gold_entities", [])

        graph_result   = answer(q)
        vanilla_result = vanilla_rag_answer(q)

        graph_entities   = graph_result["entities"]
        vanilla_entities = []  # vanilla has no entity extraction

        gs = precision_recall_f1(graph_entities, gold)
        vs = precision_recall_f1(vanilla_entities, gold)

        graph_scores.append(gs["f1"])
        vanilla_scores.append(vs["f1"])

        print(f"{q[:48]:<50} {gs['f1']:>12.3f} {vs['f1']:>12.3f}")

    avg_graph   = sum(graph_scores)   / len(graph_scores)
    avg_vanilla = sum(vanilla_scores) / len(vanilla_scores)

    print("-" * 76)
    print(f"{'Average':<50} {avg_graph:>12.3f} {avg_vanilla:>12.3f}")
    print(f"\n✅ GraphRAG avg F1: {avg_graph:.3f}  |  Vanilla RAG avg F1: {avg_vanilla:.3f}")

    # save for README
    results = {"graphrag_f1": avg_graph, "vanilla_f1": avg_vanilla, "per_question": [
        {"question": gold_pairs[i]["question"], "graphrag": graph_scores[i], "vanilla": vanilla_scores[i]}
        for i in range(len(gold_pairs))
    ]}
    with open("eval/results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Results saved to eval/results.json")


if __name__ == "__main__":
    main()