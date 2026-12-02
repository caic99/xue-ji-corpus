#!/usr/bin/env python3
"""KE-02 v0.3 read-only research interface. No clinical query mode."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "0b6208d000c0ef2823456a970f60b14782183dfa"
BOOKS = ("BYCY", "KCLY", "LYJY", "LZWKFH", "NKCZ", "NKZY", "WKSY", "ZTLY")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def read(path, root=ROOT):
    return [json.loads(line) for line in (root/path).read_text(encoding="utf-8").splitlines() if line.strip()]

def index(rows, key):
    out = {}
    for row in rows:
        require(row[key] not in out, "duplicate " + str(row[key]))
        out[row[key]] = row
    return out

def load(root=ROOT, *, research_only=False):
    require(research_only is True, "KE-02 is research-only; explicit opt-in required")
    inventory = read_many("inventory", root)
    audit = index(read("round2/group_audit.jsonl", root), "group_id")
    concepts = read("formula_concept.jsonl", root) + read("round2/formula_concept_candidates.jsonl", root)
    relations = read("formula_relation.jsonl", root) + read("round2/formula_relation_candidates.jsonl", root)
    usage = read_many("usage", root)
    refs = read("round2/reference_candidates.jsonl", root)
    clauses = read("round2/composition_clauses.jsonl", root)
    issues = read("round2/witness_queue.jsonl", root)
    versions = []
    for path in ("formula_version.jsonl", "round2/formula_version_candidates.jsonl"):
        for raw in read(path, root):
            require(raw["default_retrieval"] is False, "unsafe source " + raw["id"])
            e = raw["composition_evidence"]
            v = {k: raw[k] for k in ("id","concept_id","group_id","name","work","witness","composition_kind","ingredient_mentions","group_status","review","default_retrieval")}
            v["composition_evidence"] = e if isinstance(e, list) else [e]
            for k in ("all_group_evidence","method_evidence","method_scope","source_author_attribution","dose_processing_raw"):
                v[k] = raw.get(k)
            v["upstream_commit"] = raw.get("upstream_commit", BASE)
            v["origin"] = path
            versions.append(v)
    I, V, C = index(inventory, "group_id"), index(versions, "id"), index(concepts, "id")
    require(set(audit) <= set(I), "unknown audited group")
    groups = []
    for gid, g in sorted(I.items()):
        a = audit.get(gid)
        if a:
            require(a["name"] == g["name"] and a["group_status"] == g["status"], "group conflict " + gid)
            require(not g["version_id"] or a["version_id"] == g["version_id"], "legacy version conflict " + gid)
        vid = a["version_id"] if a else g["version_id"]
        target = a["candidate_reference_target"] if a else None
        require(vid is None or (vid in V and V[vid]["group_id"] == gid), "version mismatch " + gid)
        require(target is None or target in I, "reference target unknown " + gid)
        if a and a["classification"] in ("name_only","explicit_cross_reference"):
            require(vid is None, "name-only/reference cannot have inferred version " + gid)
        groups.append(dict(group_id=gid,name=g["name"],kind=g["kind"],group_status=g["status"],classification=a["classification"] if a else None,version_id=vid,candidate_reference_target=target,default_retrieval=False))
    require(groups == read("unified/group_index.jsonl", root), "materialized index stale")
    for v in versions:
        require(v["upstream_commit"] == BASE and v["group_id"] in I, "version source " + v["id"])
        require(v["concept_id"] in C and v["id"] in C[v["concept_id"]]["version_ids"], "concept backref " + v["id"])
        require(v["group_status"] == I[v["group_id"]]["status"], "status conflict " + v["id"])
        require(audit[v["group_id"]]["version_id"] == v["id"], "unmapped version " + v["id"])
    for c in concepts:
        require(all(k in V and V[k]["concept_id"] == c["id"] for k in c["version_ids"]), "version backref " + c["id"])
    for r in relations:
        require(r["from"] in C and r["to"] in C and r["status"] == "candidate", "relation " + r["id"])
    for r in refs:
        require(r["from_group"] in I and r["to_group"] in I and r["identity_confirmed"] is False, "xref " + r["id"])
        require(audit[r["from_group"]]["candidate_reference_target"] == r["to_group"], "xref audit mismatch " + r["id"])
    for r in clauses:
        require(r["version_id"] in V and V[r["version_id"]]["group_id"] == r["group_id"], "clause " + r["id"])
    for u in usage:
        require(all(u[k] is None for k in ("version_id","composition","dose","method")), "inferred usage " + u["id"])
        require(all(k in C for k in u["candidate_concept_ids"]), "usage concept " + u["id"])
    all_rows = concepts + versions + relations + usage + refs + clauses + issues
    index(all_rows, "id")
    require(all(r["default_retrieval"] is False for r in all_rows + list(audit.values())), "retrieval gate violated")
    return dict(groups=groups, concepts=concepts, versions=versions, relations=relations, usage=usage, references=refs, clauses=clauses, issues=issues)

def read_many(directory, root):
    return [r for b in BOOKS for r in read(f"{directory}/{b}.jsonl", root)]

def schema_validate(data, root=ROOT):
    # Fail closed: do not count missing dependency as a pass.
    from jsonschema import Draft202012Validator
    pairs = [
        ("unified/group.schema.json", data["groups"]),
        ("unified/version.schema.json", data["versions"]),
        ("schema/formula_concept.schema.json", data["concepts"]),
        ("schema/formula_relation.schema.json", data["relations"]),
        ("schema/formula_usage.schema.json", data["usage"]),
        ("schema/formula_version.schema.json", read("formula_version.jsonl", root)),
        ("round2/formula_version_candidates.schema.json", read("round2/formula_version_candidates.jsonl", root)),
    ]
    for path, rows in pairs:
        schema = json.loads((root/path).read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        for row in rows:
            validator.validate(row)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--research-only", action="store_true")
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--exact-name", help="Exact written group name; does not resolve identity")
    args = ap.parse_args()
    data = load(research_only=args.research_only)
    if args.validate:
        schema_validate(data)
    if args.exact_name is not None:
        # Research group lookup only; does not follow cross references or infer usage.
        result = [g for g in data["groups"] if g["name"] == args.exact_name]
    else:
        result = {k:len(v) for k,v in data.items()}
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
