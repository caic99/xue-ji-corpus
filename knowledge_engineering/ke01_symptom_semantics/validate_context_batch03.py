#!/usr/bin/env python3
"""Validate the third context overlay against the fixed corpus and all prior batches."""
import runpy
from pathlib import Path
from collections import Counter

g = runpy.run_path(str(Path(__file__).resolve().parent / "validate_nohit_batch03.py"))
load, file_blob, verify, data, original = (g[k] for k in ("load","file_blob","verify","data","original"))
src = g["h"]["src"]
prior = g["prior"] + g["batch"]["rows"]
ids = {r["case_id"] for r in prior}
assert len(ids) == len(prior) == 76
todo = [r for r in original if r["case_id"] not in ids]
assert len(todo) == 168 and sum(len(r["mentions"]) for r in todo) == 490
doc = load("context_review_batch03_v0_3.json")
assert doc["baseline"] == data["baseline"]
assert doc["source_blob"] == data["source_blob"]
assert doc["candidate_blob"] == file_blob("missing_field_literal_candidates_v0_3.jsonl")
assert [r["case_id"] for r in doc["rows"]] == [r["case_id"] for r in todo[:16]]
known = {t["traditional_attested"] for t in data["ancient_terms"]}
maps = {m["id"] for m in data["mappings"]}
seen = {n["quote"] for r in prior for n in r.get("new_candidates",r.get("candidates",[])) if n["status"] == "model_draft_unmapped" and n.get("candidate_kind") != "temporal_attribute_only"}
assert len(seen) == 136
dispositions, assertions, phases = Counter(), Counter(), Counter()
new_count = old_count = count = 0
for row, old in zip(doc["rows"], todo):
    assert row["case_source_spans"] == old["source_spans"]
    assert row["clinical_use_eligible"] is False
    assert row["review_status"] == "model_full_case_context_review_pending_expert"
    body = "".join(src[s["source_id"]][s["start"]:s["end_exclusive"]] for s in old["source_spans"])
    assert len(row["mentions"]) == len(old["mentions"])
    for j, (m, orig) in enumerate(zip(row["mentions"],old["mentions"])):
        assert m["mention_index"] == j
        assert all(m[k] == orig[k] for k in ("term","source_spans","mapping_candidates"))
        assert verify(m["source_spans"],old["source_spans"]) == m["term"]
        assert m["basis"] in body and m["term"] in m["basis"]
        assert set(m["mapping_candidates"]) <= maps
        assert m["subject"] == "case_patient" and m["default_retrieval"] is False
        assert m["assertion"] == "present"
        assert m["phase"] in ("pre_intervention","during_intervention","post_intervention")
        if m["disposition"] == "nested_duplicate":
            p = m["related_mention_index"]
            assert 0 <= p < j
            assert verify(m["source_spans"],row["mentions"][p]["source_spans"]) == m["term"]
        else:
            assert m["disposition"] == "independent"
        dispositions[m["disposition"]] += 1
        assertions[m["assertion"]] += 1
        phases[m["phase"]] += 1
    for n in row["new_candidates"]:
        assert verify(n["source_spans"],old["source_spans"]) == n["quote"]
        assert n["quote"] not in known
        assert n["seen_in_prior_overlay"] == (n["quote"] in seen)
        old_count += n["quote"] in seen
        new_count += n["quote"] not in seen
        seen.add(n["quote"])
        assert n["status"] == "model_draft_unmapped"
        assert n["candidate_kind"] == "symptom_or_sign_expression"
        assert n["subject"] == "case_patient"
        assert n["assertion"] in ("present","uncertain_semantic_scope")
        assert n["phase"] in ("pre_intervention","during_intervention","post_intervention")
        assert all(n[k] is False for k in ("default_retrieval","research_candidate","clinical_use_eligible"))
        count += 1
s = doc["summary"]
assert len(doc["rows"]) == s["cases"] == 16
assert sum(dispositions.values()) == s["original_mentions"] == 64
assert dict(dispositions) == s["dispositions"] == {"independent":55,"nested_duplicate":9}
assert dict(assertions) == s["assertions"] and dict(phases) == s["phases"]
assert count == s["selected_unmapped_occurrences"] == 41
assert new_count == s["new_distinct_descriptive_quotes"] == 41
assert old_count == s["previously_seen_occurrences"] == 0
assert len(seen) == s["cumulative_distinct_descriptive_quotes"] == 177
assert s["cumulative_reviewed_cases"] == 92 and s["cumulative_reviewed_original_mentions"] == 139
assert s["remaining_cases"] == 152 and s["remaining_original_mentions"] == 426
assert todo[16]["case_id"] == s["next_case_id"] == "XJ-LYJY-C-V1-P101"
assert len(maps) == 109 and len(data["concepts"]) == 104
print("KE01 context batch03 OK: 16 cases, 64 mentions, 9 nested duplicates, 41 new descriptive strings; zero admissions",flush=True)
