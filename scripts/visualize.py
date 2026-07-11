"""
Visualize the knowledge graph so you can SEE the connections.

Outputs two files in graph/:
  graph.png   — static image, works offline
  graph.html  — interactive: drag nodes, zoom, hover (open in a browser)

Colors:
  Dataset = dark, DomainArea = blue, DomainTag = orange,
  Source = green, Geography = purple, DataType = gray

Run:  python scripts/visualize.py
"""
import os
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from build_graph import build_networkx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, "graph"), exist_ok=True)

COLORS = {
    "Dataset": "#2b2b3a", "DomainArea": "#3b7dd8", "DomainTag": "#e08a1e",
    "Source": "#3c9a5f", "Geography": "#8b5cf6", "DataType": "#9aa0a6",
}

G = build_networkx()

# ---------- static PNG ----------
pos = nx.spring_layout(G, k=0.9, seed=7, iterations=200)
plt.figure(figsize=(15, 11))
for kind, color in COLORS.items():
    nodes = [n for n, a in G.nodes(data=True) if a["kind"] == kind]
    sizes = [1900 if kind == "Dataset" else 900 for _ in nodes]
    nx.draw_networkx_nodes(G, pos, nodelist=nodes, node_color=color,
                           node_size=sizes, edgecolors="white", linewidths=1.5)
nx.draw_networkx_edges(G, pos, edge_color="#cfcfcf", width=1.3)
labels = {n: (a.get("name", n) if a["kind"] == "Dataset" else n)
          for n, a in G.nodes(data=True)}
nx.draw_networkx_labels(G, pos, labels, font_size=8, font_color="#111")
handles = [plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=c,
           markersize=11, label=k) for k, c in COLORS.items()]
plt.legend(handles=handles, loc="upper left", frameon=True, fontsize=9)
plt.title("Alternative Data Knowledge Graph — datasets connected through shared concepts",
          fontsize=13)
plt.axis("off"); plt.tight_layout()
plt.savefig(os.path.join(ROOT, "graph", "graph.png"), dpi=140, bbox_inches="tight")
print("wrote graph/graph.png")

# ---------- interactive HTML ----------
try:
    from pyvis.network import Network
    net = Network(height="750px", width="100%", bgcolor="#ffffff", font_color="#111")
    net.barnes_hut(spring_length=140)
    for n, a in G.nodes(data=True):
        net.add_node(n, label=(a.get("name", n) if a["kind"] == "Dataset" else n),
                     color=COLORS[a["kind"]], title=a["kind"],
                     size=28 if a["kind"] == "Dataset" else 16)
    for u, v, a in G.edges(data=True):
        net.add_edge(u, v, title=a.get("rel", ""))
    net.write_html(os.path.join(ROOT, "graph", "graph.html"), notebook=False)
    print("wrote graph/graph.html  (open in a browser — drag, zoom, hover)")
except Exception as e:
    print("skipped interactive html:", e)
