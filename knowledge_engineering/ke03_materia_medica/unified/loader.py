"""Read-only KE03 research interface. Explicit opt-in; no clinical/default retrieval."""
import hashlib
import json
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "unified/index.json"

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def git_blob(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

class ResearchView:
    def __init__(self, *, research_only=False):
        if research_only is not True:
            raise PermissionError("KE03 research_only=True required; no clinical access")
        self.index = read_json(INDEX)
        if self.index["policy"]["clinical_use"] is not False or self.index["policy"]["default_reasoning"] is not False:
            raise ValueError("invalid policy")
        for name, digest in self.index["input_files"].items():
            path = (ROOT / name).resolve()
            if not path.is_relative_to(ROOT) or git_blob(path) != digest:
                raise ValueError("unverified source: " + name)
        self.docs = {name: read_json(ROOT / name) for name in ("data.json", "round3/candidate_batch01.json", "round3/modern_hk_evidence_batch01.json")}
        self.cards = {x["id"]: x for x in self.index["concepts"]}
        if len(self.cards) != len(self.index["concepts"]):
            raise ValueError("duplicate concept IDs")

    def _resolve(self, ptr):
        rows = self.docs[ptr["file"]][ptr["layer"]]
        field = "ke02_id" if ptr["layer"] == "links" else "id"
        found = [r for r in rows if r[field] == ptr["id"]]
        if len(found) != 1:
            raise ValueError("invalid reference: " + str(ptr))
        return found[0]

    def exact_name(self, name):
        # Candidate results only. No stripping, fuzzy matching or automatic mapping.
        return self.index["exact_name_index"].get(name, [])

    def get(self, concept_id):
        x = self.cards[concept_id]
        result = {"id": concept_id, "concept": self._resolve(x["concept"]),
                  "historical_source_records": [self._resolve(p) for p in x["historical_source_refs"]],
                  "qualified_forms": [self._resolve(p) for p in x["forms"]],
                  "modern_evidence": [self._resolve(p) for p in x["modern_evidence"]],
                  "ke02_crosswalk_candidates": [self._resolve(p) for p in x["crosswalk_candidates"]],
                  "legacy_layers": {k: [self._resolve(p) for p in v] for k, v in x["legacy_layers"].items()},
                  "clinical_use": False, "default_reasoning": False,
                  "legacy_mention_coverage": self.index["policy"]["legacy_mention_coverage"]}
        return result

    def acquisition_status(self):
        return read_json(ROOT / self.index["source_acquisition_file"])

def validate():
    from jsonschema import Draft202012Validator, FormatChecker
    view = ResearchView(research_only=True)
    i = view.index
    schema = read_json(ROOT / "unified/index.schema.json")
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    validator.validate(i)
    d,b,h = view.docs["data.json"],view.docs["round3/candidate_batch01.json"],view.docs["round3/modern_hk_evidence_batch01.json"]
    for doc,path in [(d,"schema.json"),(h,"round3/modern_hk_evidence.schema.json")]:
        Draft202012Validator(read_json(ROOT/path),format_checker=FormatChecker()).validate(doc)
    ids = {r["id"] for r in d["herb_concept"]+b["cards"]}
    assert len(ids)==47 and set(view.cards)==ids
    counts=Counter()
    expected_names=defaultdict(set)
    for r in d["herb_concept"]+b["cards"]:
        for name in [r["raw_name"],r["name"],*r["alias_candidates"]]:
            expected_names[name].add((r["id"],"concept_name_candidate",None))
    for r in b["forms"]:
        expected_names[r["raw_name"]].add((r["id"],"qualified_form_candidate",r["target_candidate"]))
    actual_names={k:{(r["id"],r["kind"],r.get("target_candidate")) for r in v} for k,v in i["exact_name_index"].items()}
    assert actual_names==expected_names
    for cid in sorted(ids):
        v=view.get(cid)
        c=v["concept"]
        assert c["id"]==cid and c["default_reasoning"] is False and c["clinical_use"] is False
        assert (c["name"],c["raw_name"])==(view.cards[cid]["name"],view.cards[cid]["raw_name"])
        assert {x["id"] for x in v["qualified_forms"]}=={x["id"] for x in b["forms"] if x["target_candidate"]==cid}
        assert {x["id"] for x in v["modern_evidence"]}=={x["id"] for x in h["records"] if x["concept_id"]==cid}
        assert {x["id"] for x in v["historical_source_records"]}==set(c.get("historical_source_refs",[]))
        for k,rows in v["legacy_layers"].items():
            assert {r["id"] for r in rows}=={r["id"] for r in d[k] if r["concept_id"]==cid}
            counts[k]+=len(rows)
        form_ids={x["id"] for x in v["qualified_forms"]}
        assert {r["ke02_id"] for r in v["ke02_crosswalk_candidates"]}=={r["ke02_id"] for r in b["links"] if r["candidate_ref"] in form_ids|{cid}}
        for r in v["ke02_crosswalk_candidates"]:
            assert r["default_retrieval"] is False and r["resolved_drug_entity_id"] is None
        counts["forms"]+=len(v["qualified_forms"])
        counts["modern_evidence"]+=len(v["modern_evidence"])
        counts["crosswalk"]+=len(v["ke02_crosswalk_candidates"])
    expected_counts={"concepts":len(ids),"legacy_identity":counts["herb_identity"],"legacy_preparation":counts["herb_preparation"],"theory":counts["materia_medica_claim"],"legacy_safety":counts["herb_safety"],"forms":counts["forms"],"modern_evidence":counts["modern_evidence"],"crosswalk":counts["crosswalk"],"inventory":len(d["inventory"]),"legacy_mentions":sum(1 for l in (ROOT/"mentions_v2.jsonl").read_text().splitlines() if l.strip()),"name_keys":len(actual_names)}
    assert i["counts"]==expected_counts
    assert expected_counts["legacy_mentions"]==7447 and expected_counts["crosswalk"]==21
    acq=view.acquisition_status()
    # The v0.4 index is immutable; acquisition register evolves independently.
    assert all(not x["entry_verified"] for x in acq["pharmacopoeia"]["queue"])
    assert all(x["local_sha256"] is None for x in acq["historical_witnesses"])
    if acq.get("historical_visual_evidence"):
        entry=acq["historical_visual_evidence"]
        evidence=ROOT/entry["file"]
        assert git_blob(evidence)==entry["blob"]
        assert acq["verified_scan_spans"]==len(read_json(evidence)["records"])
        assert all(x["review"]=="model_visual_checked_original_pdf_render_pending_human_expert" for x in read_json(evidence)["records"])
    else:
        assert acq["verified_scan_spans"]==0
    assert {x["concept_id"] for x in acq["pharmacopoeia"]["queue"]}<=ids
    try:
        ResearchView()
    except PermissionError:
        pass
    else:
        raise AssertionError("default access admitted")
    import copy
    for key in ("clinical_use","default_reasoning"):
        bad=copy.deepcopy(i)
        bad["policy"][key]=True
        assert not validator.is_valid(bad)
        bad=copy.deepcopy(i)
        bad["concepts"][0][key]=True
        assert not validator.is_valid(bad)
    assert view.exact_name("南五味子")==[] or all(x["kind"]!="concept_name_candidate" or x["id"]!="KE03-H-0042" for x in view.exact_name("南五味子"))
    print(json.dumps(expected_counts,ensure_ascii=False))
    print("PASS: explicit opt-in, exact names, source blobs, complete pointer coverage, no clinical admission")

if __name__=="__main__":
    validate()
