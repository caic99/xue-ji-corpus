#!/usr/bin/env python3
"""Validate the second context overlay without changing historical records."""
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

def blob(b):
    return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()

data = load("consolidated_v0_3.json")
assert blob(CORPUS.read_bytes()) == data["source_blob"]
src = {r["meta"]["source_id"]: r["body"] for b in books(CORPUS.read_text(encoding="utf-8")) for r in b["rows"]}
assert len(src) == 5361
raw = (P / "missing_field_literal_candidates_v0_3.jsonl").read_bytes()
original = [json.loads(line) for line in raw.decode("utf-8").splitlines()][1:]
assert len(original) == 244
first = load("context_review_batch01_v0_3.json")
batch = load("context_review_batch02_v0_3.json")
assert batch["candidate_blob"] == blob(raw)
assert batch["source_blob"] == data["source_blob"]
assert batch["baseline"] == data["baseline"]
assert [r["case_id"] for r in first["rows"]] == [r["case_id"] for r in original[:12]]
assert [r["case_id"] for r in batch["rows"]] == [r["case_id"] for r in original[12:24]]
assert len({r["case_id"] for r in first["rows"] + batch["rows"]}) == 24
assert original[24]["case_id"] == "XJ-LYJY-C-V1-P084"
known = {t["traditional_attested"] for t in data["ancient_terms"]}
maps = {m["id"] for m in data["mappings"]}
assert len(maps) == 109
assert all(m[k] is False for m in data["mappings"] for k in ("default_retrieval","research_candidate","clinical_use_eligible"))
def verify(spans, enclosing):
    assert spans
    for s in spans:
        sid = s["source_id"]
        assert 0 <= s["start"] < s["end_exclusive"] <= len(src[sid])
        assert src[sid][s["start"]:s["end_exclusive"]] == s["quote"]
        assert any(p["source_id"] == sid and p["start"] <= s["start"] < s["end_exclusive"] <= p["end_exclusive"] for p in enclosing)
    return "".join(s["quote"] for s in spans)

dispositions = Counter()
assertions = Counter()
candidate_count = 0
new_quotes = {n["quote"] for r in first["rows"] for n in r["new_candidates"]}
for r, o in zip(batch["rows"], original[12:24]):
    assert r["case_source_spans"] == o["source_spans"]
    assert r["clinical_use_eligible"] is False
    assert len(r["mentions"]) == len(o["mentions"])
    body = "\n\n".join(src[s["source_id"]][s["start"]:s["end_exclusive"]] for s in o["source_spans"])
    for i, (m, old) in enumerate(zip(r["mentions"], o["mentions"])):
        assert m["mention_index"] == i
        assert all(m[k] == old[k] for k in ("term","source_spans","mapping_candidates"))
        assert verify(m["source_spans"], o["source_spans"]) == m["term"]
        assert m["basis"] in body
        assert m["subject"] == "case_patient"
        assert m["phase"] in ("pre_intervention","during_intervention","post_intervention","unknown")
        assert m["default_retrieval"] is False
        assert set(m["mapping_candidates"]) <= maps
        kind = m["disposition"]
        if kind in ("nested_duplicate","outcome_followup","explanatory_restatement"):
            parent = m["related_mention_index"]
            assert 0 <= parent < i
            if kind == "nested_duplicate":
                assert verify(m["source_spans"], r["mentions"][parent]["source_spans"]) == m["term"]
        if kind == "exclude_positive":
            assert m["assertion"] in ("absent","uncertain","resolved")
        dispositions[kind] += 1
        assertions[m["assertion"]] += 1
    for n in r["new_candidates"]:
        assert verify(n["source_spans"], o["source_spans"]) == n["quote"]
        assert n["quote"] not in known and n["quote"] not in new_quotes
        new_quotes.add(n["quote"])
        assert n["candidate_kind"] == "symptom_or_sign_expression"
        assert n["status"] == "model_draft_unmapped" and n["default_retrieval"] is False
        candidate_count += 1
assert dict(dispositions) == batch["summary"]["dispositions"]
assert dict(assertions) == batch["summary"]["assertions"]
assert sum(dispositions.values()) == 44 and candidate_count == 11
print("KE01 context batch02 OK: 12 cases, 44 mentions, 11 unmapped expressions, no overlap or admissions", flush=True)
