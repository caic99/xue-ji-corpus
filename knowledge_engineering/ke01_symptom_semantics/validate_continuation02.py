#!/usr/bin/env python3
"""Read-only checks for continuation 02. Requires jsonschema==4.23.0."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

P = Path(__file__).resolve().parent
R = P.parent.parent
sys.path.insert(0, str(R / "work"))
from audit_corpus import books, CORPUS

def load(name):
    return json.loads((P / name).read_text(encoding="utf-8"))

def blob_bytes(b):
    return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()

def blob(name):
    return blob_bytes((P / name).read_bytes())

schema = load("schema_v0_3.json")
data = load("consolidated_v0_3.json")
Draft202012Validator.check_schema(schema)
Draft202012Validator(schema).validate(data)
print("Draft 2020-12 schema and consolidated data valid", flush=True)
maps = {r["id"]: r for r in data["mappings"]}
terms = {r["id"]: r for r in data["ancient_terms"]}
assert len(maps) == 109
assert blob_bytes(CORPUS.read_bytes()) == data["source_blob"]
src = {r["meta"]["source_id"]: r["body"] for b in books(CORPUS.read_text(encoding="utf-8")) for r in b["rows"]}
assert len(src) == 5361

def verify(spans):
    assert spans
    for s in spans:
        body = src[s["source_id"]]
        assert 0 <= s["start"] < s["end_exclusive"] <= len(body), s
        assert body[s["start"]:s["end_exclusive"]] == s["quote"], s
    return "".join(s["quote"] for s in spans)

ctx = load("context_review_batch01_v0_3.json")
assert ctx["candidate_blob"] == blob("missing_field_literal_candidates_v0_3.jsonl")
assert ctx["source_blob"] == data["source_blob"]
orig = [json.loads(l) for l in (P/"missing_field_literal_candidates_v0_3.jsonl").read_text(encoding="utf-8").splitlines()]
index = {r["case_id"]: r for r in orig[1:]}
assert len(index) == 244
assert len({r["case_id"] for r in ctx["rows"]}) == 12
counts = {"mentions": 0, "nohit": 0, "new_symptom": 0, "attribute": 0}
for row in ctx["rows"]:
    old = index[row["case_id"]]
    assert row["case_source_spans"] == old["source_spans"]
    assert row["clinical_use_eligible"] is False
    body = "\n\n".join(src[s["source_id"]][s["start"]:s["end_exclusive"]] for s in old["source_spans"])
    assert len(row["mentions"]) == len(old["mentions"])
    if not old["mentions"]:
        counts["nohit"] += 1
    for i, m in enumerate(row["mentions"]):
        o = old["mentions"][i]
        assert m["mention_index"] == i
        assert all(m[k] == o[k] for k in ("term", "source_spans", "mapping_candidates"))
        assert verify(m["source_spans"]) == m["term"]
        assert m["basis"] in body
        assert m["default_retrieval"] is False
        assert all(k in maps for k in m["mapping_candidates"])
        if m["disposition"] == "nested_duplicate":
            parent = row["mentions"][m["parent_mention_index"]]
            assert all(any(p["source_id"] == s["source_id"] and p["start"] <= s["start"] < s["end_exclusive"] <= p["end_exclusive"] for p in parent["source_spans"]) for s in m["source_spans"])
        if m["disposition"] == "exclude_positive":
            assert m["assertion"] in ("absent", "uncertain")
        counts["mentions"] += 1
    for m in row["new_candidates"]:
        assert verify(m["source_spans"]) == m["quote"]
        assert all(any(s["source_id"] == p["source_id"] and p["start"] <= s["start"] < s["end_exclusive"] <= p["end_exclusive"] for p in old["source_spans"]) for s in m["source_spans"])
        assert m["default_retrieval"] is False and m["status"] == "model_draft_unmapped"
        assert m["candidate_kind"] in ("symptom_or_sign_expression", "temporal_attribute_only")
        counts["attribute" if m["candidate_kind"] == "temporal_attribute_only" else "new_symptom"] += 1
assert counts == {"mentions": 31, "nohit": 2, "new_symptom": 7, "attribute": 1}, counts

w = load("witness_variant_review_v0_3.json")
assert w["source_data_blob"] == blob("consolidated_v0_3.json")
assert len({r["mapping_id"] for r in w["rows"]}) == 11
for row in w["rows"]:
    m = maps[row["mapping_id"]]
    assert row["case_id"] == m["evidence"]["case_id"]
    assert row["frozen_term"] == terms[m["ancient_id"]]["traditional_attested"]
    assert row["frozen_spans"] == m["evidence"]["raw_term_spans"]
    assert verify(row["frozen_spans"]) == row["frozen_term"]
    assert all(row[k] is False for k in ("default_retrieval", "research_candidate", "clinical_use_eligible"))
    # Exact original witness bytes, not the newer working-tree copy.
    raw = subprocess.check_output(["git", "show", row["registered_witness_commit"] + ":" + row["registered_witness_path"]], cwd=R)
    assert blob_bytes(raw) == row["registered_witness_blob"]
    witness = json.loads(raw)
    if "cases" in witness:
        witness = next(c for c in witness["cases"] if c["case_id"] == row["case_id"])
    assert witness["case_id"] == row["case_id"]
    cols = [c if isinstance(c, str) else c["reading"] for c in witness["scan_columns"]]
    out = []
    for span in row["column_spans"]:
        col = cols[span["column_index"]-1]
        assert 0 <= span["start_zero_based"] < span["end_exclusive"] <= len(col)
        q = col[span["start_zero_based"]:span["end_exclusive"]]
        assert q == span["quote"]
        out.append(q)
    assert "".join(out) == row["registered_reading"]
print("Continuation 02 OK:", counts, "11 registered witness variants; zero admissions", flush=True)
