"""
Build the knowledge graph from the dataset files.

Two outputs from the same code so nobody's blocked on live credentials:
  1. An in-memory networkx graph used for the local demo (related.py / search.py).
  2. A Cypher script (graph/load.cypher) that loads the identical graph into Neo4j AuraDB.

Nodes:  Dataset, DomainArea, DomainTag, Source, Geography, DataType
Edges:  IN_AREA, TAGGED, PUBLISHED_BY, COVERS, IS_TYPE
Uses MERGE semantics so re-running as curators add files never duplicates nodes.

Run:  python scripts/build_graph.py
"""
import json, glob, os
import networkx as nx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
vocab = json.load(open(os.path.join(ROOT, "vocabulary.json")))
AREAS = set(vocab["domain_areas"])

def load_datasets():
    for path in sorted(glob.glob(os.path.join(ROOT, "datasets", "*.json"))):
        yield json.load(open(path))["graph_info"]

def build_networkx():
    G = nx.Graph()
    for g in load_datasets():
        d = g["dataset_id"]
        G.add_node(d, kind="Dataset", name=g["name"], tier=g["content_access_tier"])
        for dom in g["domains"]:
            kind = "DomainArea" if dom in AREAS else "DomainTag"
            G.add_node(dom, kind=kind); G.add_edge(d, dom, rel="IN_AREA" if dom in AREAS else "TAGGED")
        G.add_node(g["source_name"], kind="Source"); G.add_edge(d, g["source_name"], rel="PUBLISHED_BY")
        for geo in g["geographies"]:
            G.add_node(geo, kind="Geography"); G.add_edge(d, geo, rel="COVERS")
        for dt in g["data_types"]:
            G.add_node(dt, kind="DataType"); G.add_edge(d, dt, rel="IS_TYPE")
    return G

def export_cypher():
    lines = ["// Auto-generated. Idempotent (MERGE). Run against Neo4j AuraDB.",
             "CREATE CONSTRAINT dataset_id IF NOT EXISTS FOR (d:Dataset) REQUIRE d.dataset_id IS UNIQUE;"]
    for g in load_datasets():
        d = g["dataset_id"].replace("'", "\\'")
        lines.append(f"MERGE (d:Dataset {{dataset_id:'{d}'}}) SET d.name='{g['name'].replace(chr(39),chr(92)+chr(39))}', d.tier='{g['content_access_tier']}';")
        for dom in g["domains"]:
            label = "DomainArea" if dom in AREAS else "DomainTag"
            rel = "IN_AREA" if dom in AREAS else "TAGGED"
            lines.append(f"MERGE (n:{label} {{name:'{dom}'}}) WITH n MATCH (d:Dataset {{dataset_id:'{d}'}}) MERGE (d)-[:{rel}]->(n);")
        for geo in g["geographies"]:
            lines.append(f"MERGE (n:Geography {{name:'{geo}'}}) WITH n MATCH (d:Dataset {{dataset_id:'{d}'}}) MERGE (d)-[:COVERS]->(n);")
        lines.append(f"MERGE (s:Source {{name:'{g['source_name'].replace(chr(39),chr(92)+chr(39))}'}}) WITH s MATCH (d:Dataset {{dataset_id:'{d}'}}) MERGE (d)-[:PUBLISHED_BY]->(s);")
    os.makedirs(os.path.join(ROOT, "graph"), exist_ok=True)
    with open(os.path.join(ROOT, "graph", "load.cypher"), "w") as f:
        f.write("\n".join(lines) + "\n")

if __name__ == "__main__":
    G = build_networkx()
    export_cypher()
    datasets = [n for n, a in G.nodes(data=True) if a["kind"] == "Dataset"]
    concepts = [n for n, a in G.nodes(data=True) if a["kind"] != "Dataset"]
    print(f"Graph built: {len(datasets)} datasets, {len(concepts)} concept nodes, {G.number_of_edges()} edges.")
    print("Cypher for AuraDB written to graph/load.cypher")
