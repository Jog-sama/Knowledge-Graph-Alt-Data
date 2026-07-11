"""
Validate every dataset file against the schema and the approved vocabulary.
Run:  python scripts/validate.py
Exit code is non-zero if anything fails — this is what wires into GitHub Actions
so a malformed file can't be merged.
"""
import json, sys, glob, os
from jsonschema import Draft202012Validator

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
schema = json.load(open(os.path.join(ROOT, "schema", "dataset.schema.json")))
validator = Draft202012Validator(schema)

errors_total = 0
files = sorted(glob.glob(os.path.join(ROOT, "datasets", "*.json")))
seen_ids = {}

for path in files:
    name = os.path.basename(path)
    try:
        data = json.load(open(path))
    except json.JSONDecodeError as e:
        print(f"  FAIL {name}: not valid JSON — {e}")
        errors_total += 1
        continue

    file_errors = sorted(validator.iter_errors(data), key=lambda e: e.path)
    # cross-check: filename must match dataset_id
    did = data.get("graph_info", {}).get("dataset_id")
    if did and name != f"{did}.json":
        print(f"  FAIL {name}: filename must match dataset_id ('{did}.json')")
        errors_total += 1
    # cross-check: duplicate ids
    if did in seen_ids:
        print(f"  FAIL {name}: duplicate dataset_id '{did}' (also in {seen_ids[did]})")
        errors_total += 1
    seen_ids[did] = name

    if file_errors:
        for e in file_errors:
            loc = ".".join(str(p) for p in e.path) or "(root)"
            print(f"  FAIL {name}: {loc} — {e.message}")
        errors_total += len(file_errors)
    else:
        print(f"  ok   {name}")

print(f"\n{len(files)} files checked, {errors_total} error(s).")
sys.exit(1 if errors_total else 0)
