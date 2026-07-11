# Alternative Data Knowledge Graph

This repo is the **foundation layer** : the dataset format, the validator, the
graph builder, and the search + related-datasets engine. Curators add one JSON file per
dataset under `datasets/`; everything else is automatic.

## Structure

```
vocabulary.json              # approved word list (single source of truth)
schema/dataset.schema.json   # JSON schema; enums are generated from vocabulary.json
datasets/<id>.json           # one file per dataset (curators own these)
scripts/validate.py          # schema + vocab + link-integrity checks (CI gate)
scripts/build_graph.py       # JSON -> networkx (local) AND -> Cypher (AuraDB)
scripts/demo.py              # search + related-datasets demo
graph/load.cypher            # generated; loads the graph into Neo4j AuraDB
.github/workflows/validate.yml  # runs validate.py on every PR
```

## Run it

```bash
pip install jsonschema networkx scikit-learn
python scripts/validate.py      # check every dataset file
python scripts/build_graph.py   # build graph + emit Cypher
python scripts/demo.py          # search + related-datasets
```

## Design decisions

- **Vocabulary is the single source of truth.** The schema's enums are generated from
  `vocabulary.json`, so the approved word list and the validation rules can never drift apart.
- **Two-tier domains.** `domains` holds a broad curation area *and* specific topic tags
  (e.g. `["Infrastructure & Environment", "Air Quality"]`). The graph connects datasets on
  the specific tags — that's what makes "related datasets" meaningful.
- **Idempotent graph build.** Cypher uses `MERGE`, so re-running as curators add files
  never duplicates nodes.
- **Same interface, swappable internals.** Search is TF-IDF today as a stand-in; production
  swaps in embedding search over Neo4j behind the same function. Graph runs locally
  (networkx) for demos and against AuraDB for real, from one codebase.

## Adding a dataset (for curators)

1. Copy an existing file in `datasets/` and rename it `<your-dataset-id>.json`.
2. Fill in all three sections (see `dataset_curation_format.md`).
3. Use only approved words from `vocabulary.json` in categorizing fields.
4. Open a PR — CI runs `validate.py` automatically and flags anything malformed.
