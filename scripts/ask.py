"""
Interactive search and related-datasets lookup.

Usage:
  python scripts/ask.py                        # interactive REPL
  python scripts/ask.py "study port congestion"   # one-shot search
  python scripts/ask.py --related epa-aqs         # related datasets for an id

Type a plain-English need at the prompt, e.g.:
  > air pollution near factories
  > federal contract spending by region
  > weather data for the US
  > related: epa-aqs
"""
import sys, json, glob, os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from build_graph import build_networkx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

docs, ids, names = [], [], []
for path in sorted(glob.glob(os.path.join(ROOT, "datasets", "*.json"))):
    o = json.load(open(path)); g, k = o["graph_info"], o["knowledge_content"]
    ids.append(g["dataset_id"]); names.append(g["name"])
    docs.append(" ".join([g["name"], g["description"], " ".join(g["domains"]),
                          " ".join(g["use_cases"]), k["overview"], k["whats_inside"]]))
vec = TfidfVectorizer(stop_words="english"); M = vec.fit_transform(docs)
G = build_networkx()

def search(query, k=5):
    sims = cosine_similarity(vec.transform([query]), M)[0]
    ranked = sorted(zip(ids, names, sims), key=lambda x: -x[2])[:k]
    return [(i, n, round(float(s), 3)) for i, n, s in ranked if s > 0.001]

def related(did):
    if did not in G: return None
    shared = {}
    for c in G.neighbors(did):
        for o in G.neighbors(c):
            if G.nodes[o]["kind"] == "Dataset" and o != did:
                shared.setdefault(o, []).append((c, G.nodes[c]["kind"]))
    sc = lambda l: sum(3 if k=="DomainTag" else 2 if k=="DomainArea" else 1 for _,k in l)
    return sorted(((o, sc(l), l) for o, l in shared.items()), key=lambda x:-x[1])

def show_search(q):
    res = search(q)
    if not res:
        print("  (no matches — try words that appear in the datasets: air, pollution, port,\n"
              "   shipping, weather, spending, congestion, factory, health)")
        return
    print(f"  results for: \"{q}\"")
    for i, n, s in res:
        print(f"    {s:>5}  {n}  [{i}]")

def show_related(did):
    r = related(did)
    if r is None:
        print(f"  '{did}' not found. ids:", ", ".join(ids)); return
    print(f"  datasets related to '{did}' (via shared graph concepts):")
    for o, s, links in r:
        via = ", ".join(sorted({c for c, _ in links}))
        print(f"    [{s:>2}]  {G.nodes[o]['name']}  —  via: {via}")

if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--related":
        show_related(args[1]); sys.exit()
    if args:
        show_search(" ".join(args)); sys.exit()
    print("Type a data need, or 'related: <id>', or 'quit'.  ids:", ", ".join(ids))
    while True:
        try:
            q = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if q.lower() in ("quit", "exit", "q", ""): break
        if q.lower().startswith("related:"):
            show_related(q.split(":", 1)[1].strip())
        else:
            show_search(q)
