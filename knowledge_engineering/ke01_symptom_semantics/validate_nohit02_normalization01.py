#!/usr/bin/env python3
"""Validate no-hit batch02 and normalization proposals; no admissions."""
import hashlib
import json
import sys
from pathlib import Path
from collections import Counter

P = Path(__file__).resolve().parent
R = P.parent.parent
sys.path.insert(0, str(R / "work"))
from audit_corpus import books, CORPUS

def load(name):
    return json.loads((P / name).read_text(encoding="utf-8"))

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def file_blob(name):
    return blob((P / name).read_bytes())

data = load("consolidated_v0_3.json")
assert blob(CORPUS.read_bytes()) == data["source_blob"]
src = {r["meta"]["source_id"]: r["body"] for b in books(CORPUS.read_text(encoding="utf-8")) for r in b["rows"]}
assert len(src) == 5361
raw = (P / "missing_field_literal_candidates_v0_3.jsonl").read_bytes()
original = [json.loads(l) for l in raw.decode("utf-8").splitlines()][1:]
assert len(original) == 244
assert sum(not r["mentions"] for r in original) == 54
names = ["context_review_batch01_v0_3.json","context_review_batch02_v0_3.json","nohit_review_batch01_v0_3.json","nohit_review_batch02_v0_3.json"]
files = {n:load(n) for n in names}
prior = [r for n in names[:3] for r in files[n]["rows"]]
prior_ids = {r["case_id"] for r in prior}
assert len(prior_ids) == len(prior) == 39
def candidates(r):
    return r.get("new_candidates",r.get("candidates",[]))
def is_desc(n):
    return n["status"] == "model_draft_unmapped" and n.get("candidate_kind") != "temporal_attribute_only"
prior_quotes = {n["quote"] for r in prior for n in candidates(r) if is_desc(n)}
assert len(prior_quotes) == 53
remaining = [r for r in original if not r["mentions"] and r["case_id"] not in prior_ids]
assert len(remaining) == 37
assert remaining[15]["case_id"] == "XJ-BYCY-C-V5-L0299"
batch = files[names[3]]
assert batch["candidate_blob"] == blob(raw)
assert batch["source_blob"] == data["source_blob"]
assert batch["baseline"] == data["baseline"]
assert [r["case_id"] for r in batch["rows"]] == [r["case_id"] for r in remaining[:15]]
assert len(prior_ids | {r["case_id"] for r in batch["rows"]}) == 54
known = {t["traditional_attested"] for t in data["ancient_terms"]}
def disabled(n):
    assert all(n[k] is False for k in ("default_retrieval","research_candidate","clinical_use_eligible"))
assert len(data["mappings"]) == 109
for m in data["mappings"]:
    disabled(m)
def verify(spans, enclosing):
    assert spans
    for s in spans:
        assert 0 <= s["start"] < s["end_exclusive"] <= len(src[s["source_id"]])
        assert src[s["source_id"]][s["start"]:s["end_exclusive"]] == s["quote"]
        assert any(p["source_id"] == s["source_id"] and p["start"] <= s["start"] < s["end_exclusive"] <= p["end_exclusive"] for p in enclosing)
    positions = [(p["source_id"],i) for p in enclosing for i in range(p["start"],p["end_exclusive"])]
    selected = [(s["source_id"],i) for s in spans for i in range(s["start"],s["end_exclusive"])]
    j = positions.index(selected[0])
    assert positions[j:j+len(selected)] == selected
    return "".join(s["quote"] for s in spans)
ids, desc, kinds = set(), [], Counter()
cross, none = 0, 0
for row, old in zip(batch["rows"],remaining):
    assert row["case_source_spans"] == old["source_spans"]
    assert row["original_literal_mentions"] == 0
    assert row["clinical_use_eligible"] is False
    none += not any(is_desc(n) for n in row["candidates"])
    for n in row["candidates"]:
        assert n["candidate_id"] not in ids
        ids.add(n["candidate_id"])
        assert n["quote"] not in known
        assert verify(n["source_spans"],row["case_source_spans"]) == n["quote"]
        assert n["seen_in_prior_overlay"] == (n["quote"] in prior_quotes)
        disabled(n)
        assert n["mapping_eligibility"] == "none"
        assert n["subject"] == "case_patient"
        assert n["phase"] in ("pre_intervention","during_intervention","post_intervention","unknown")
        kinds[n["kind"]] += 1
        if n["kind"] in ("symptom","descriptive_uncertain","historical_sign"):
            assert is_desc(n)
            assert n["assertion"] == ("uncertain_semantic_scope" if n["kind"]=="descriptive_uncertain" else "present")
            desc.append(n["quote"])
        else:
            assert n["status"] == "context_only"
            allowed = {"hypothetical":"hypothetical","outcome":"outcome_record","attribute":"present","theory_only":"not_observation","normal_observation":"normal_observation"}
            assert n["assertion"] == allowed[n["kind"]]
        cross += len(n["source_spans"]) > 1
s=batch["summary"]
assert len(ids)==s["candidate_occurrences"]==52
assert len(desc)==s["descriptive_candidate_occurrences"]==42
assert len(set(desc))==s["distinct_descriptive_quotes"]==41
assert len(set(desc)-prior_quotes)==s["new_distinct_descriptive_quotes"]==40
assert len(ids)-len(desc)==s["context_only_occurrences"]==10
assert dict(kinds)==s["kinds"]
assert cross==s["cross_source_candidates"]==2
assert none==s["cases_without_positive_descriptive_candidates"]==1
assert len(prior_quotes|set(desc))==93
print("KE01 no-hit batch02 OK: 15 cases, 52 records, 40 new distinct descriptive strings",flush=True)

# Rebuild the evidence index from immutable review overlays.
index={}
for name in names:
    for row in files[name]["rows"]:
        for j,n in enumerate(candidates(row)):
            if not is_desc(n):
                continue
            e={"file":name,"blob":file_blob(name),"case_id":row["case_id"],"candidate_index":j,"candidate_id":n.get("candidate_id"),"quote":n["quote"],"source_spans":n["source_spans"],"phase":n["phase"],"assertion":n["assertion"]}
            index.setdefault(n["quote"],[]).append(e)
assert len(index)==93
norm=load("normalization_proposals_batch01_v0_3.json")
assert norm["baseline"]==data["baseline"]
assert norm["source_blob"]==data["source_blob"]
assert norm["consolidated_blob"]==file_blob("consolidated_v0_3.json")
assert norm["input_files"]==[{"name":n,"blob":file_blob(n)} for n in names]
maps={m["id"]:m for m in data["mappings"]}
terms={t["id"]:t for t in data["ancient_terms"]}
concepts={c["id"]:c for c in data["concepts"]}
proposals,quotes,provisional,counts=set(),set(),set(),Counter()
for r in norm["rows"]:
    assert r["proposal_id"] not in proposals
    proposals.add(r["proposal_id"])
    assert r["raw_quote"] not in quotes
    quotes.add(r["raw_quote"])
    assert r["evidence"] == index[r["raw_quote"]]
    disabled(r)
    assert r["scope"] and r["proposed_label"]
    assert r["modern_query_variants"] and all(v["origin"]=="synthetic_ai_not_patient" and v["text"] for v in r["modern_query_variants"])
    assert r["review_status"]=="model_draft_pending_evidence_and_expert"
    assert r["simplified_and_witness_status"]=="not_independently_verified_for_new_occurrence"
    rel=r["relation_to_existing_concept"]
    counts[rel]+=1
    if rel=="new":
        assert r["target"] is None
        assert r["provisional_concept"] not in provisional and r["provisional_concept"] not in concepts
        provisional.add(r["provisional_concept"])
    else:
        assert rel in ("near","narrower","broader","partial","related")
        assert r["provisional_concept"] is None
        t=r["target"]; m=maps[t["mapping_id"]]
        assert t["concept_id"]==m["concept_id"] and t["ancient_id"]==m["ancient_id"]
        assert t["existing_label"]==concepts[m["concept_id"]]["label"]
        assert t["existing_raw"]==terms[m["ancient_id"]]["traditional_attested"]
        assert t["existing_scope"]==m["scope"]
ns=norm["summary"]
assert len(quotes)==ns["reviewed_quotes"]==30
assert len(provisional)==ns["provisional_new_concept_candidates"]==10
assert len(quotes)-len(provisional)==ns["existing_concept_comparison"]==20
assert dict(counts)==ns["relation_counts"]
assert sum(len(r["evidence"]) for r in norm["rows"])==ns["evidence_occurrences"]==31
assert ns["remaining_quotes"]==63 and ns["formal_mapping_additions"]==0
print("KE01 normalization batch01 OK: 30 distinct proposals, 31 occurrence links, zero admissions",flush=True)
