#!/usr/bin/env python3
"""Validate normalization batch02 against all preserved source overlays."""
import runpy
from collections import Counter
from pathlib import Path

g = runpy.run_path(str(Path(__file__).resolve().parent / "validate_nohit02_normalization01.py"))
load, file_blob, disabled = g["load"], g["file_blob"], g["disabled"]
index, data = g["index"], g["data"]
maps, terms, concepts = g["maps"], g["terms"], g["concepts"]
prior = load("normalization_proposals_batch01_v0_3.json")
doc = load("normalization_proposals_batch02_v0_3.json")
assert doc["baseline"] == data["baseline"]
assert doc["source_blob"] == data["source_blob"]
assert doc["consolidated_blob"] == file_blob("consolidated_v0_3.json")
assert doc["input_files"] == [{"name": n, "blob": file_blob(n)} for n in (
    "nohit_review_batch01_v0_3.json", "nohit_review_batch02_v0_3.json",
    "normalization_proposals_batch01_v0_3.json")]
old = {r["raw_quote"] for r in prior["rows"]}
ids = {r["proposal_id"] for r in prior["rows"]}
provisional = {r["provisional_concept"] for r in prior["rows"] if r["provisional_concept"]}
seen, counts = set(), Counter()
for r in doc["rows"]:
    q = r["raw_quote"]
    assert q not in old and q not in seen
    seen.add(q)
    assert r["proposal_id"] not in ids
    ids.add(r["proposal_id"])
    assert r["evidence"] == index[q]
    disabled(r)
    assert r["scope"] and r["proposed_label"]
    assert r["modern_query_variants"] and all(v["origin"] == "synthetic_ai_not_patient" and v["text"] for v in r["modern_query_variants"])
    assert r["review_status"] == "model_draft_pending_evidence_and_expert"
    assert r["simplified_and_witness_status"] == "not_independently_verified_for_new_occurrence"
    rel = r["relation_to_existing_concept"]
    counts[rel] += 1
    if rel == "new":
        assert r["target"] is None
        p = r["provisional_concept"]
        assert p and p not in provisional and p not in concepts
        provisional.add(p)
    else:
        assert rel in ("near", "narrower", "broader", "partial", "related")
        assert r["provisional_concept"] is None
        t = r["target"]; m = maps[t["mapping_id"]]
        assert t["concept_id"] == m["concept_id"] and t["ancient_id"] == m["ancient_id"]
        assert t["existing_label"] == concepts[m["concept_id"]]["label"]
        assert t["existing_raw"] == terms[m["ancient_id"]]["traditional_attested"]
        assert t["existing_scope"] == m["scope"]
s = doc["summary"]
assert len(index) == s["inventory_distinct_quotes"] == 93
assert len(seen) == s["reviewed_quotes"] == 12
assert counts["new"] == s["provisional_new_concept_candidates"] == 3
assert len(seen) - counts["new"] == s["existing_concept_comparison"] == 9
assert dict(counts) == s["relation_counts"]
assert sum(len(r["evidence"]) for r in doc["rows"]) == s["evidence_occurrences"] == 15
assert len(old | seen) == s["cumulative_reviewed_quotes"] == 42
assert len(index.keys() - (old | seen)) == s["remaining_quotes"] == 51
assert s["formal_mapping_additions"] == 0 and len(maps) == 109 and len(concepts) == 104
print("KE01 normalization batch02 OK: 12 distinct proposals, 15 occurrence links, zero admissions", flush=True)
