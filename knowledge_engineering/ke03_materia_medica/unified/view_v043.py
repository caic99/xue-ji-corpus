"""KE03 v0.4.3: immutable baseline plus 5 new cards, exact-span index and CHP B05.
Research only; no diagnosis, drug identity resolution, or default retrieval.
"""
import argparse, copy
from pathlib import Path
from collections import Counter, defaultdict
import re
from current_view import CurrentResearchView, validate as validate_previous
from literal_view import parse, meta, key, parents, REPO
from loader import ROOT, read_json, git_blob

BATCH = ROOT/"round3/candidate_batch02.json"
SCIENTIFIC = ROOT/"round3/modern_chp_scientific_b05.json"
BATCH_BLOB = "e593f6f78210bd02f3bde513bf87da2b6b20cfac"
SCIENTIFIC_BLOB = "049699e1b3415c04237ce3192bc12b7bedc92b1d"

class ResearchViewV043:
    def __init__(self, *, research_only=False):
        self.base = CurrentResearchView(research_only=research_only)
        if git_blob(BATCH)!=BATCH_BLOB or git_blob(SCIENTIFIC)!=SCIENTIFIC_BLOB:
            raise ValueError("fixed source blob mismatch")
        self.batch=read_json(BATCH)
        self.scientific=read_json(SCIENTIFIC)
        for name,digest in self.batch["input_blobs"].items():
            if git_blob(ROOT/name)!=digest:raise ValueError("input blob mismatch: "+name)
        for p in (self.batch["policy"],self.scientific["policy"]):
            if p["clinical_use"] is not False or p["default_reasoning"] is not False or p["identity_resolved"] is not False:
                raise ValueError("unsafe policy")
        self.new_cards={c["id"]:c for c in self.batch["cards"]}
        if self.new_cards.keys() & self.base.cards.keys():raise ValueError("duplicate card")
        self.ids=sorted(set(self.base.cards)|set(self.new_cards))
        self.rows=copy.deepcopy(self.base.rows)+copy.deepcopy(self.batch["delta"])
        groups=defaultdict(list)
        for x in self.rows:groups[x["source_id"]].append(x)
        for x in self.rows:
            x["nested_in"]=parents(x,groups[x["source_id"]])
            x["status"]="nested_candidate" if x["nested_in"] else "standalone_literal_candidate"
            if x["clinical_use"] is not False or x["default_retrieval"] is not False:raise ValueError("unsafe mention")
        self.by_key={key(x):x for x in self.rows}
        if len(self.by_key)!=len(self.rows):raise ValueError("duplicate mention")

    def exact_name(self, raw):
        # Names are lookup candidates only, never exact historical identity.
        out=copy.deepcopy(self.base.exact_name(raw))
        for c in self.new_cards.values():
            if raw in [c["raw_name"],c["name"]]+c["alias_candidates"]:
                out.append({"id":c["id"],"kind":"concept_name_candidate"})
        return out

    def literal_mentions(self, raw=None):
        return copy.deepcopy([x for x in self.rows if raw is None or x["raw"]==raw])

    def ke02_candidates(self):
        return copy.deepcopy(self.batch["crosswalk"])

    def get(self, cid):
        if cid in self.new_cards:
            r={"id":cid,"concept":copy.deepcopy(self.new_cards[cid]),"qualified_forms":[],
               "historical_source_records":[],"historical_original_image_anchors":[],
               "modern_evidence":[],"chp2025_definition_fact_candidates":[],
               "legacy_ke02_crosswalk_candidates":[],"legacy_layers":{},
               "clinical_use":False,"default_reasoning":False}
        else:r=self.base.get(cid)
        fids={x["id"] for x in r["qualified_forms"]}
        r["current_ke02_crosswalk_candidates"]=[x for x in self.ke02_candidates() if cid in x["concept_candidates"] or fids.intersection(x["form_candidates"])]
        r["chp2025_scientific_token_candidates"]=[copy.deepcopy(x) for x in self.scientific["records"] if x["concept_id"]==cid]
        r["current_literal_candidate_count"]=sum(cid in x["concept_candidates"] or bool(fids.intersection(x["form_candidates"])) for x in self.rows)
        r["current_literal_scope"]="74 exact source spellings of 52 cards and four separate qualified forms; no automatic normalization or identity"
        return r

    def acquisition_status(self):
        return self.base.acquisition_status()

def validate(ke02_previous,ke02_current):
    validate_previous(ke02_previous)
    v=ResearchViewV043(research_only=True)
    d=v.base.docs["data.json"]; b=v.base.docs["round3/candidate_batch01.json"]; p=v.batch
    assert len(v.ids)==52 and len(v.new_cards)==5
    assert git_blob(REPO/d["corpus_path"])==p["corpus_blob"]
    s=(REPO/d["corpus_path"]).read_text(encoding="utf-8"); records=parse(s)
    assert len(records)==5361
    terms=defaultdict(lambda:[set(),set()])
    for c in d["herb_concept"]+b["cards"]+p["cards"]:
        assert c["default_reasoning"] is False and c["clinical_use"] is False
        for name in [c["raw_name"]]+c["alias_candidates"]:terms[name][0].add(c["id"])
    for f in b["forms"]:terms[f["raw_name"]][1].add(f["id"])
    assert len(terms)==74
    expected=set()
    for sid,body in records.items():
        for name in terms:
            start=body.find(name)
            while start!=-1:
                expected.add((sid,start,start+len(name),name));start=body.find(name,start+1)
    assert expected==set(v.by_key) and len(expected)==8264
    assert {key(x) for x in p["delta"]}==expected-set(v.base.by_key) and len(p["delta"])==106
    spans=defaultdict(list)
    for m in re.finditer(r'```yaml\n([\s\S]*?)\n```',s):
        a=meta(m[1])
        if not a.get("case_id") and not a.get("text_unit_id"):continue
        ss=[(a.get("source_ref"),a.get("source_start_char"),a.get("source_end_char_exclusive"))]
        if a.get("continued_source_ref"):ss.append((a["continued_source_ref"],a["continued_start_char"],a["continued_end_char_exclusive"]))
        ss.extend(x.split(":") for x in a.get("continued_source_refs","").split("; ") if x)
        for sid,start,end in ss:spans[sid].append((int(start),int(end),a))
    groups=defaultdict(list)
    for x in v.rows:groups[x["source_id"]].append(x)
    for x in v.rows:
        assert records[x["source_id"]][x["start"]:x["end"]]==x["raw"]
        cc,ff=terms[x["raw"]]
        assert set(x["concept_candidates"])==cc and set(x["form_candidates"])==ff
        cover=[a for start,end,a in spans[x["source_id"]] if start<=x["start"] and end>=x["end"]];assert cover
        for k,f in (("case_refs","case_id"),("formula_refs","formula_id"),("text_unit_refs","text_unit_id")):
            assert set(x[k])=={a[f] for a in cover if a.get(f)}
        assert x["nested_in"]==parents(x,groups[x["source_id"]])
    for c in p["cards"]:
        assert c["historical_identity"]=="unconfirmed" and c["taxon"] is None and c["part"] is None
        hits=[x for x in v.rows if c["id"] in x["concept_candidates"]]
        assert len(hits)==c["literal_count"]
        assert Counter(x["source_id"].split("-")[1] for x in hits)==c["by_book"]
        assert len(c["evidence"])==4
        for e in c["evidence"]:
            assert e["commit"]==p["corpus_commit"] and records[e["source_id"]][e["start"]:e["end"]]==e["quote"]==c["raw_name"]
    # Crosswalk from all five immutable KE02 source files.
    source={}
    for batch,digest in p["ke02_blobs"].items():
        path=ke02_current/"knowledge_engineering/ke02_formula_knowledge"/batch/"ke03_span_candidates.jsonl"
        assert git_blob(path)==digest
        import json
        for line in path.read_text(encoding="utf-8").splitlines():
            x=json.loads(line);assert x["id"] not in source;source[x["id"]]=(batch,x)
    assert len(source)==327 and {x["ke02_id"] for x in p["crosswalk"]}==set(source)
    for x in p["crosswalk"]:
        batch,o=source[x["ke02_id"]];e=o["evidence"]
        assert x["batch"]==batch and x["role"]==o["role"] and x["group_id"]==o["group_id"] and x["previous"]==o["link_status"]
        assert (x["source_id"],x["start"],x["end"],x["raw"])==(e["source_id"],e["start"],e["end"],e["quote"])
        assert records[e["source_id"]][e["start"]:e["end"]]==e["quote"]
        hit=v.by_key.get(key(x)); match=bool(hit and x["group_id"] in hit["formula_refs"])
        assert x["status"]==("exact_span_formula_candidate" if match else "no_exact_span_formula_match")
        assert set(x["concept_candidates"])==set(hit["concept_candidates"] if match else [])
        assert set(x["form_candidates"])==set(hit["form_candidates"] if match else [])
        assert x["resolved_drug_entity_id"] is None and x["default_retrieval"] is False
    c=p["counts"]
    assert c["nested"]==sum(bool(x["nested_in"]) for x in v.rows)==735
    assert c["cases"]==len({z for x in v.rows for z in x["case_refs"]})==901
    assert c["formula_groups"]==len({z for x in v.rows for z in x["formula_refs"]})==919
    assert c["matched"]==sum(x["status"]=="exact_span_formula_candidate" for x in p["crosswalk"])==322
    assert c["unmatched"]==5 and c["crosswalk"]==327
    assert c["removed_drug_mentions"]==sum(x["role"]=="removed_drug_mention" for x in p["crosswalk"])==6
    assert Counter(x["raw"] for x in p["crosswalk"] if x["status"]=="no_exact_span_formula_match")=={"黄茋":2,"白术":1,"當歸身":1,"熟地黄":1}
    # B05 facts are candidates, including unresolved Fushen page type.
    sci=v.scientific
    raw={r["name"]:r for r in sci["raw_extraction_report"]["entries"]}
    assert len(raw)==len(sci["records"])==12
    assert len({x["id"] for x in sci["records"]})==12 and len({x["url"] for x in sci["records"]})==12
    assert sum(bool(x["latin_segments"]) for x in sci["records"])==11
    for x in sci["records"]:
        a=raw[x["name"]]
        assert x["concept_id"] in v.ids and x["url"]==a["url"]
        for k in ("latin_segments","italic_segments","family_tokens","part_tokens"):assert x[k]==a[k]
        assert x["historical_identity"]=="unconfirmed" and x["default_reasoning"] is False and x["clinical_use"] is False
        if x["name"]=="茯神":assert not x["latin_segments"] and x["scientific_name_status"]=="not_extracted_entry_type_pending"
        if x["name"]=="南五味子":assert x["relation_to_historical_concept"]=="differential_comparator_only"
    seen=set()
    for cid in v.ids:
        r=v.get(cid)
        assert r["clinical_use"] is False and r["default_reasoning"] is False
        assert cid in {x["id"] for x in v.exact_name(r["concept"]["raw_name"])}
        seen.update(x["id"] for x in r["chp2025_scientific_token_candidates"])
    assert len(seen)==12
    try:ResearchViewV043()
    except PermissionError:pass
    else:raise AssertionError("default access admitted")
    print("PASS v0.4.3: 52 cards, 74 literal terms, 8264 spans, 327 KE02 rows, 12 CHP token records; all research-only")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--ke02-previous",type=Path,required=True)
    p.add_argument("--ke02-current",type=Path,required=True)
    a=p.parse_args()
    validate(a.ke02_previous,a.ke02_current)
