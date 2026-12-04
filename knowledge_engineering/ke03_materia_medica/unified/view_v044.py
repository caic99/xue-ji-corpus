"""Current research-only view, including source-preserving qualified spelling candidates.
No automatic normalization or clinical admission.
"""
import argparse,copy,re
from pathlib import Path
from collections import Counter,defaultdict
from view_v043 import ResearchViewV043,validate as validate_v043
from literal_view import parse,meta,key,parents,REPO
from loader import ROOT,read_json,git_blob

OVERLAY=ROOT/"round3/qualified_forms_batch02.json"
BLOB="a42c682703e8e72064898460f211cd89e99b867b"

class ResearchViewV044:
    def __init__(self,*,research_only=False):
        self.base=ResearchViewV043(research_only=research_only)
        if git_blob(OVERLAY)!=BLOB:raise ValueError("qualified-form source mismatch")
        self.overlay=read_json(OVERLAY)
        for p,d in self.overlay["input_blobs"].items():
            if git_blob(ROOT/p)!=d:raise ValueError("source mismatch: "+p)
        for p in ("clinical_use","default_retrieval","default_reasoning","identity_resolved","automatic_normalization"):
            if self.overlay["policy"][p] is not False:raise ValueError("unsafe policy")
        self.ids=self.base.ids
        self.forms={x["id"]:x for x in self.overlay["forms"]}
        self.rows=copy.deepcopy(self.base.rows)+copy.deepcopy(self.overlay["delta"])
        groups=defaultdict(list)
        for x in self.rows:groups[x["source_id"]].append(x)
        for x in self.rows:
            x["nested_in"]=parents(x,groups[x["source_id"]])
            x["status"]="nested_candidate" if x["nested_in"] else "standalone_literal_candidate"
        self.by_key={key(x):x for x in self.rows}
        if len(self.by_key)!=len(self.rows):raise ValueError("duplicate source span")
        self.overrides={x["ke02_id"]:x for x in self.overlay["crosswalk_overrides"]}
        source=ROOT/"unified/archive_and_context_b06.json"
        errata=ROOT/"round3/chp_edition_review_b05.json"
        if git_blob(source)!="ce4bed13c1adc9d12b3810ec6a648686e1e4f06a" or git_blob(errata)!="9bfcdb0b247dae23df442dc6731a80df9ece3217":
            raise ValueError("source evidence digest mismatch")
        self.context=read_json(source)
        self.errata=read_json(errata)
        if self.context["policy"]["clinical_use"] is not False or self.context["policy"]["default_reasoning"] is not False:
            raise ValueError("invalid context policy")

    def exact_name(self,raw):
        out=self.base.exact_name(raw)
        out.extend({"id":f["id"],"kind":"qualified_form_candidate","target_candidate":f["target_candidate"],"relation":f["relation"]} for f in self.forms.values() if f["raw_name"]==raw)
        return out

    def literal_mentions(self,raw=None):
        return copy.deepcopy([x for x in self.rows if raw is None or x["raw"]==raw])

    def ke02_candidates(self):
        return copy.deepcopy([self.overrides.get(x["ke02_id"],x) for x in self.base.ke02_candidates()])

    def get(self,cid):
        r=self.base.get(cid)
        r["qualified_forms"].extend(copy.deepcopy(f) for f in self.forms.values() if f["target_candidate"]==cid)
        fids={f["id"] for f in r["qualified_forms"]}
        r["current_ke02_crosswalk_candidates"]=[x for x in self.ke02_candidates() if cid in x["concept_candidates"] or fids.intersection(x["form_candidates"])]
        r["current_literal_candidate_count"]=sum(cid in x["concept_candidates"] or bool(fids.intersection(x["form_candidates"])) for x in self.rows)
        r["current_literal_scope"]="78 literal terms; 52 concept cards, eight separate qualified forms; no normalization or identity resolution"
        names={x["name"] for x in r["chp2025_scientific_token_candidates"]}
        r["chp2025_context_candidates"]=[copy.deepcopy(x) for x in self.context["chp"]["report"]["records"] if x["query"] in names]
        if names:r["chp2025_errata_scope"]=copy.deepcopy(self.errata["errata"])
        if cid in ("KE03-H-0043","KE03-H-0047"):
            r["kyushu_durable_comparison_witness"]=copy.deepcopy(self.context["archive"])
        return r

    def acquisition_status(self):return self.base.acquisition_status()

def validate(ke02_previous,ke02_current):
    validate_v043(ke02_previous,ke02_current)
    v=ResearchViewV044(research_only=True);p=v.overlay;d=v.base.base.docs["data.json"]
    assert git_blob(REPO/d["corpus_path"])==p["corpus_blob"]
    s=(REPO/d["corpus_path"]).read_text(encoding="utf-8");records=parse(s);assert len(records)==5361
    forms=v.forms
    assert len(forms)==4 and all(x["target_candidate"] in v.ids for x in forms.values())
    expected=set()
    for sid,body in records.items():
        for f in forms.values():
            raw=f["raw_name"];i=body.find(raw)
            while i!=-1:
                expected.add((sid,i,i+len(raw),raw));i=body.find(raw,i+1)
    assert len(expected)==67
    assert expected=={key(x) for x in p["delta"]}
    assert not expected.intersection(v.base.by_key) and set(v.by_key)==set(v.base.by_key)|expected and len(v.rows)==8331
    spans=defaultdict(list)
    for m in re.finditer(r'```yaml\n([\s\S]*?)\n```',s):
        a=meta(m[1])
        if not a.get("case_id") and not a.get("text_unit_id"):continue
        ss=[(a.get("source_ref"),a.get("source_start_char"),a.get("source_end_char_exclusive"))]
        if a.get("continued_source_ref"):ss.append((a["continued_source_ref"],a["continued_start_char"],a["continued_end_char_exclusive"]))
        ss.extend(x.split(":") for x in a.get("continued_source_refs","").split("; ") if x)
        for sid,start,end in ss:spans[sid].append((int(start),int(end),a))
    for x in p["delta"]:
        assert not x["concept_candidates"] and len(x["form_candidates"])==1
        f=forms[x["form_candidates"][0]]
        assert records[x["source_id"]][x["start"]:x["end"]]==x["raw"]==f["raw_name"]
        cover=[a for start,end,a in spans[x["source_id"]] if start<=x["start"] and end>=x["end"]];assert cover
        for k,n in (("case_refs","case_id"),("formula_refs","formula_id"),("text_unit_refs","text_unit_id")):
            assert set(x[k])=={a[n] for a in cover if a.get(n)}
        assert x["clinical_use"] is False and x["default_retrieval"] is False
    for f in forms.values():
        hits=[x for x in p["delta"] if f["id"] in x["form_candidates"]]
        assert f["literal_count"]==len(hits)
        assert Counter(x["source_id"].split("-")[1] for x in hits)==f["by_book"]
        assert f["identity_status"]=="unresolved" and f["default_reasoning"] is False and f["clinical_use"] is False
        assert len(f["examples"])==4
        for e in f["examples"]:assert records[e["source_id"]][e["start"]:e["end"]]==e["quote"]==f["raw_name"]
    base={x["ke02_id"]:x for x in v.base.ke02_candidates()}
    assert len(v.overrides)==5 and set(v.overrides)=={k for k,x in base.items() if x["status"]=="no_exact_span_formula_match"}
    for k,x in v.overrides.items():
        o=base[k]
        for f in ("batch","group_id","role","source_id","start","end","raw","previous"):assert x[f]==o[f]
        assert x["status"]=="exact_span_formula_qualified_form_candidate" and x["previous_v043_status"]==o["status"]
        h=v.by_key[key(x)]
        assert x["group_id"] in h["formula_refs"] and x["form_candidates"]==h["form_candidates"] and not x["concept_candidates"]
        assert x["resolved_drug_entity_id"] is None and x["default_retrieval"] is False
    assert Counter(x["status"] for x in v.ke02_candidates())=={"exact_span_formula_candidate":322,"exact_span_formula_qualified_form_candidate":5}
    assert all(x["resolved_drug_entity_id"] is None for x in v.ke02_candidates())
    seen=set()
    for cid in v.ids:
        r=v.get(cid)
        for f in r["qualified_forms"]:
            if f["id"] in forms:
                seen.add(f["id"])
                assert f["id"] in {z["id"] for z in v.exact_name(f["raw_name"])}
    assert seen==set(forms)
    assert v.context["archive"]["pages"]==70 and v.context["archive"]["release_readback_byte_equal"] is True
    assert v.context["archive"]["original_body_anchor_verified"] is False
    assert v.context["archive"]["screening_zip_local_hash_matches"] is True
    assert v.errata["errata"]["pages_visual_checked"]==[1,2] and v.errata["errata"]["direct_named_matches"]==[]
    chp={x["query"]:x for x in v.context["chp"]["report"]["records"]}
    assert len(chp)==6
    assert chp["泽泻"]["between_taxa_connectives"]==["或"] and chp["远志"]["between_taxa_connectives"]==["或"]
    assert chp["山药"]["first_sentence_part_tokens"]==["干燥根茎"]
    assert chp["茯神"]["section_markers"]["处方"] is True and chp["茯神"]["first_sentence_latin_tokens"]==[]
    assert chp["陈皮"]["first_sentence_latin_tokens"]==chp["橘红"]["first_sentence_latin_tokens"]
    assert chp["陈皮"]["first_sentence_part_tokens"]!=chp["橘红"]["first_sentence_part_tokens"]
    assert all(x["clinical_use"] is False and x["historical_identity"]=="unconfirmed" for x in chp.values())
    assert sum(len(v.get(cid)["chp2025_context_candidates"]) for cid in v.ids)==6
    try:ResearchViewV044()
    except PermissionError:pass
    else:raise AssertionError("default access admitted")
    print("PASS v0.4.4: 8331 exact spans; 327 crosswalk candidates (322 original concept/form hits, 5 new unresolved forms); no identity resolution")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--ke02-previous",type=Path,required=True)
    ap.add_argument("--ke02-current",type=Path,required=True)
    a=ap.parse_args();validate(a.ke02_previous,a.ke02_current)
