#!/usr/bin/env python3
"""Read-only verification of no-hit review batch 01."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

P = Path(__file__).resolve().parent
R = P.parent.parent
sys.path.insert(0, str(R / "work"))
from audit_corpus import books, CORPUS

def load(name):
    return json.loads((P / name).read_text(encoding="utf-8"))

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

data = load("consolidated_v0_3.json")
assert blob(CORPUS.read_bytes()) == data["source_blob"]
src = {r["meta"]["source_id"]: r["body"] for b in books(CORPUS.read_text(encoding="utf-8")) for r in b["rows"]}
assert len(src) == 5361
raw = (P / "missing_field_literal_candidates_v0_3.jsonl").read_bytes()
original = [json.loads(l) for l in raw.decode("utf-8").splitlines()][1:]
assert len(original) == 244
assert sum(not r["mentions"] for r in original) == 54
prev = [r for name in ("context_review_batch01_v0_3.json", "context_review_batch02_v0_3.json") for r in load(name)["rows"]]
assert len({r["case_id"] for r in prev}) == 24
prior_ids = {r["case_id"] for r in prev}
prior_quotes = {n["quote"] for r in prev for n in r["new_candidates"]}
remaining = [r for r in original if not r["mentions"] and r["case_id"] not in prior_ids]
assert len(remaining) == 52
assert remaining[15]["case_id"] == "XJ-BYCY-C-V5-L0565"
batch = load("nohit_review_batch01_v0_3.json")
assert batch["baseline"] == data["baseline"]
assert batch["candidate_blob"] == blob(raw)
assert batch["source_blob"] == data["source_blob"]
assert [r["case_id"] for r in batch["rows"]] == [r["case_id"] for r in remaining[:15]]
assert len({r["case_id"] for r in batch["rows"]} | prior_ids) == 39
known = {t["traditional_attested"] for t in data["ancient_terms"]}
assert len(data["mappings"]) == 109
assert all(m[k] is False for m in data["mappings"] for k in ("default_retrieval","research_candidate","clinical_use_eligible"))

def verify(spans, enclosing):
    assert spans
    for s in spans:
        assert 0 <= s["start"] < s["end_exclusive"] <= len(src[s["source_id"]])
        assert src[s["source_id"]][s["start"]:s["end_exclusive"]] == s["quote"]
        assert any(p["source_id"] == s["source_id"] and p["start"] <= s["start"] < s["end_exclusive"] <= p["end_exclusive"] for p in enclosing)
    # Verify contiguous positions in the flattened ordered case, including line breaks.
    positions = [(p["source_id"], i) for p in enclosing for i in range(p["start"], p["end_exclusive"])]
    selected = [(s["source_id"], i) for s in spans for i in range(s["start"], s["end_exclusive"])]
    j = positions.index(selected[0])
    assert positions[j:j+len(selected)] == selected
    return "".join(s["quote"] for s in spans)

ids, descriptive, kinds, books_count = set(), [], Counter(), Counter()
cross = 0
for row, old in zip(batch["rows"], remaining):
    assert row["case_source_spans"] == old["source_spans"]
    assert row["original_literal_mentions"] == 0
    assert row["clinical_use_eligible"] is False
    assert row["review_status"] == "model_full_case_context_review_pending_expert"
    books_count[row["work_id"]] += 1
    for n in row["candidates"]:
        assert n["candidate_id"] not in ids
        ids.add(n["candidate_id"])
        assert n["quote"] not in known
        assert verify(n["source_spans"], row["case_source_spans"]) == n["quote"]
        assert n["seen_in_prior_overlay"] == (n["quote"] in prior_quotes)
        assert n["mapping_eligibility"] == "none"
        assert all(n[k] is False for k in ("default_retrieval","research_candidate","clinical_use_eligible"))
        assert n["subject"] == "case_patient"
        assert n["phase"] in ("pre_intervention","during_intervention","post_intervention","unknown")
        kind = n["kind"]
        kinds[kind] += 1
        if kind in ("symptom","historical_sign","descriptive_uncertain"):
            assert n["status"] == "model_draft_unmapped"
            assert n["assertion"] == ("uncertain_semantic_scope" if kind == "descriptive_uncertain" else "present")
            descriptive.append(n["quote"])
        else:
            assert n["status"] == "context_only"
            assert kind in ("hypothetical","outcome","attribute")
            if kind == "hypothetical":
                assert n["assertion"] == "hypothetical"
            elif kind == "outcome":
                assert n["assertion"] == "resolved_or_improved"
        cross += len(n["source_spans"]) > 1
s = batch["summary"]
assert len(batch["rows"]) == s["cases"] == 15
assert dict(books_count) == s["by_book"] == {"LYJY":6,"BYCY":9}
assert len(ids) == s["candidate_occurrences"] == 46
assert len(descriptive) == s["descriptive_candidate_occurrences"] == 38
assert len(set(descriptive)) == s["distinct_descriptive_quotes"] == 35
assert len(ids)-len(descriptive) == s["context_only_occurrences"] == 8
assert dict(kinds) == s["kinds"]
assert cross == s["cross_source_candidates"] == 1
assert len(set(descriptive) - prior_quotes) == 35
assert len([r for r in batch["rows"] if r["near_duplicate_group"] == "KE01-NH-SIM-01"]) == 2
print("KE01 no-hit batch01 OK: 15 new cases, 46 expressions, 35 distinct descriptive strings, one cross-source expression; no admissions", flush=True)
