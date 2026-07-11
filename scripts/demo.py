"""
The end-to-end demo.

  1. SEARCH  — plain-English question -> right datasets (TF-IDF stand-in for embeddings;
               production swaps in real vector search over Neo4j, same interface).
  2. RELATED — given a dataset, find others connected through shared topics/geography
               in the graph, even though nobody typed that link directly.

Run:  python scripts/demo.py
"""
import json, glob, os
import networkx as nx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from build_graph import build_networkx, AREAS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- load corpus for search ----
docs, ids, names = [], [], []
for path in sorted(glob.glob(os.path.join(ROOT, "datasets", "*.json"))):
    o = json.load(open(path)); g, k = o["graph_info"], o["knowledge_content"]
    ids.append(g["dataset_id"]); names.append(g["name"])
    docs.append(" ".join([g["name"], g["description"], " ".join(g["domains"]),
                          " ".join(g["use_cases"]), k["overview"]]))

vec = TfidfVectorizer(stop_words="english")
M = vec.fit_transform(docs)

def search(query, k=3):
    sims = cosine_similarity(vec.transform([query]), M)[0]
    ranked = sorted(zip(ids, names, sims), key=lambda x: -x[2])[:k]
    return [(i, n, round(float(s), 3)) for i, n, s in ranked if s > 0]

# ---- graph for related-datasets ----
G = build_networkx()

def related(dataset_id):
    if dataset_id not in G: return []
    shared = {}
    for concept in G.neighbors(dataset_id):
        ckind = G.nodes[concept]["kind"]
        for other in G.neighbors(concept):
            if G.nodes[other]["kind"] == "Dataset" and other != dataset_id:
                shared.setdefault(other, []).append((concept, ckind))
    # rank by how many concepts are shared, prioritising specific tags over broad geography
    def score(links):
        return sum(3 if k == "DomainTag" else 2 if k == "DomainArea" else 1 for _, k in links)
    return sorted(((o, score(l), l) for o, l in shared.items()), key=lambda x: -x[1])

if __name__ == "__main__":
    print("=" * 62)
    print("SEARCH  — 'what data could help me study port congestion?'")
    print("=" * 62)
    for i, n, s in search("what data could help me study port congestion?"):
        print(f"  {s:>5}  {n}")

    print("\n" + "=" * 62)
    print("SEARCH  — 'air pollution near industrial areas'")
    print("=" * 62)
    for i, n, s in search("air pollution near industrial areas"):
        print(f"  {s:>5}  {n}")

    print("\n" + "=" * 62)
    print("RELATED — datasets connected to 'epa-aqs' (none typed by hand)")
    print("=" * 62)
    for other, sc, links in related("epa-aqs"):
        via = ", ".join(sorted({c for c, _ in links}))
        print(f"  [{sc:>2}]  {G.nodes[other]['name']}")
        print(f"         via: {via}")
