#!/usr/bin/env python3
"""Validate final no-hit review batch against original frozen sources and prior overlays."""
import runpy
from pathlib import Path
from collections import Counter

g = runpy.run_path(str(Path(__file__).resolve().parent / "validate_normalization02.py"))
# Earlier normalization validator runs batch01 and batch02 checks internally.
h = runpy.run_path(str(Path(__file__).resolve().parent / "validate_nohit02_normalization01.py"))
load, file_blob, disabled, verify = (h[k] for k in ("load","file_blob","disabled","verify"))
data, original, index = (h[k] for k in ("data","original","index"))
prior = [r for doc in h["files"].values() for r in doc["rows"]]
prior_ids = {r["case_id"] for r in prior}
assert len(prior_ids) == len(prior) == 54
prior_quotes = set(index)
assert len(prior_quotes) == 93
remaining = [r for r in original if not r["mentions"] and r["case_id"] not in prior_ids]
assert len(remaining) == 22
batch = load("nohit_review_batch03_v0_3.json")
assert batch["baseline"] == data["baseline"]
assert batch["source_blob"] == data["source_blob"]
assert batch["candidate_blob"] == file_blob("missing_field_literal_candidates_v0_3.jsonl")
assert [r["case_id"] for r in batch["rows"]] == [r["case_id"] for r in remaining]
assert len(prior_ids | {r["case_id"] for r in batch["rows"]}) == 76
assert {r["case_id"] for r in original if not r["mentions"]} <= (prior_ids | {r["case_id"] for r in batch["rows"]})
known = {t["traditional_attested"] for t in data["ancient_terms"]}
ids, desc, kinds = set(), [], Counter()
cross = none = 0
context_assertions = {"attribute":"present","other_subject":"present","outcome":"outcome_record","hypothetical":"hypothetical","normal_observation":"normal_observation","unresolved_case_reference":"unresolved_scope","historical_aggregate":"unresolved_scope"}
for row, old in zip(batch["rows"], remaining):
    assert row["case_source_spans"] == old["source_spans"]
    assert row["original_literal_mentions"] == 0 and row["clinical_use_eligible"] is False
    assert row["review_status"] == "model_full_case_context_review_pending_expert"
    none += not any(n["status"] == "model_draft_unmapped" for n in row["candidates"])
    for n in row["candidates"]:
        assert n["candidate_id"].startswith("KE01-NH03-") and n["candidate_id"] not in ids
        ids.add(n["candidate_id"])
        assert n["quote"] not in known
        assert verify(n["source_spans"], row["case_source_spans"]) == n["quote"]
        assert n["seen_in_prior_overlay"] == (n["quote"] in prior_quotes)
        disabled(n)
        assert n["mapping_eligibility"] == "none"
        assert n["phase"] in ("pre_intervention","during_intervention","post_intervention","unknown")
        kind = n["kind"]
        kinds[kind] += 1
        assert n["subject"] == ("case_patient_mother" if kind == "other_subject" else "case_patient")
        if kind in ("symptom","descriptive_uncertain","historical_sign"):
            assert n["status"] == "model_draft_unmapped"
            assert n["assertion"] == ("uncertain_semantic_scope" if kind == "descriptive_uncertain" else "present")
            desc.append(n["quote"])
        else:
            assert n["status"] == "context_only"
            assert n["assertion"] == context_assertions[kind]
        cross += len(n["source_spans"]) > 1
s = batch["summary"]
assert len(batch["rows"]) == s["cases"] == 22
assert len(ids) == s["candidate_occurrences"] == 67
assert len(desc) == s["descriptive_candidate_occurrences"] == 51
assert len(set(desc)) == s["distinct_descriptive_quotes"] == 48
assert len(set(desc)-prior_quotes) == s["new_distinct_descriptive_quotes"] == 43
assert len(ids)-len(desc) == s["context_only_occurrences"] == 16
assert dict(kinds) == s["kinds"]
assert cross == s["cross_source_candidates"] == 8
assert none == s["cases_without_positive_descriptive_candidates"] == 1
assert s["cumulative_reviewed_nohit_cases"] == 54 and s["remaining_nohit_cases"] == 0
assert len(prior_quotes | set(desc)) == s["cumulative_distinct_descriptive_quotes"] == 136
assert len(data["mappings"]) == 109 and len(data["concepts"]) == 104
for m in data["mappings"]:
    disabled(m)
print("KE01 no-hit batch03 OK: final 22 cases, 67 records, 43 new distinct descriptive strings; no-hit queue closed; zero admissions",flush=True)
