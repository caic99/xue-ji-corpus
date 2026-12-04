#!/usr/bin/env python3
"""Validate B04f complex sidecars and complete B04 coverage against the fixed corpus and fixed KE03 inputs.
Read-only, fail closed. No clinical inference or identity adjudication."""
import argparse
import copy
import json
import subprocess
import sys
from pathlib import Path
from collections import Counter
from jsonschema import Draft202012Validator, ValidationError

P = Path(__file__).resolve().parent
K = P.parent
ROOT = K.parents[1]
sys.path.insert(0, str(ROOT / "work"))
from audit_corpus import books, BLOCK_RE, parse_metadata

BASE = "0b6208d000c0ef2823456a970f60b14782183dfa"
BLOB = "e8459e27e93711c44357fafcf7d106f97ecaca26"
KE03 = "a2669b01d5b1bebaa62aa3b96e63f6e792b19b3f"

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def read(path):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]

def one(path):
    return json.loads(path.read_text(encoding="utf-8"))

def key(e):
    return (e["source_id"], e["start"], e["end"], e["quote"])

def contained(a,b):
    return a["source_id"] == b["source_id"] and b["start"] <= a["start"] < a["end"] <= b["end"]

def validator(path):
    schema = one(path)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ke03-dir", required=True, type=Path, help="fixed KE03 checkout directory containing data.json and mentions_v2.jsonl")
    args = ap.parse_args()
    corpus = ROOT / "outputs/薛己核心医案_结构化样本.md"
    actual = subprocess.check_output(["git","hash-object",str(corpus)],cwd=ROOT,text=True).strip()
    require(actual == BLOB, "fixed source blob mismatch")
    t = corpus.read_text(encoding="utf-8")
    src = {r["meta"]["source_id"]:r["body"] for b in books(t) for r in b["rows"]}
    require(len(src)==5361,"source count")
    groups = {}
    for m in BLOCK_RE.finditer(t):
        d = parse_metadata(m.group(1))[0]
        if d.get("formula_id"):
            groups.setdefault(d["formula_id"],[]).append(d)
    def spans(gid):
        out=[]
        for m in groups[gid]:
            out.append((m["source_ref"],int(m["source_start_char"]),int(m["source_end_char_exclusive"])))
            if m.get("continued_source_ref"):
                out.append((m["continued_source_ref"],int(m["continued_start_char"]),int(m["continued_end_char_exclusive"])))
            for z in m.get("continued_source_refs","").split("; "):
                if z:
                    s,a,b=z.split(":");out.append((s,int(a),int(b)))
        return out
    evidence_count=0
    def ev(e, gid=None):
        nonlocal evidence_count
        evidence_count+=1
        s,a,b,q=key(e)
        require(s in src and 0<=a<b<=len(src[s]) and src[s][a:b]==q,"invalid evidence "+str(key(e)))
        if gid:
            require(any(s==z and x<=a<b<=y for z,x,y in spans(gid)),"evidence outside formula group "+gid)
    versions=read(K/"formula_version.jsonl")+read(K/"round2/formula_version_candidates.jsonl")
    vm={v["id"]:v for v in versions}
    require(len(vm)==len(versions)==58,"version count")
    prior=[r for batch in "abcde" for r in read(K/f"round4{batch}/text_scope_review.jsonl")]
    rows=read(P/"text_scope_review.jsonl")
    all_ids=[r["version_id"] for r in prior+rows]
    require(len(prior)==49 and len(rows)==9 and len(all_ids)==len(set(all_ids))==58 and set(all_ids)==set(vm),"complete nonoverlapping version coverage")
    sv=validator(P/"text_scope.schema.json")
    lv=validator(K/"round4b/ke03_span.schema.json")
    expected={}
    by_group={}
    for r in rows:
        sv.validate(r)
        v=vm[r["version_id"]];gid=r["group_id"];by_group[gid]=r
        require(all(r[k]==v[k] for k in ("group_id","name","composition_kind","group_status")),"version metadata mismatch")
        legacy=r["legacy_composition_evidence"];clauses=r["composition_clauses"];method=r["method_evidence"]
        require(legacy==v["composition_evidence"],"legacy evidence changed")
        for e in legacy:ev(e,gid)
        def inside(e,spans_):
            ev(e,gid);require(any(contained(e,c) for c in spans_),"outside declared span")
        for e in clauses+method:inside(e,legacy)
        for e in method:
            require(not any(e["source_id"]==c["source_id"] and e["start"]<c["end"] and e["end"]>c["start"] for c in clauses),"method overlaps composition")
        im={}
        for i in r["ingredient_mentions"]:
            e=i["evidence"];inside(e,clauses)
            require(i["raw"]==e["quote"] and key(e) not in im,"duplicate or altered ingredient")
            im[key(e)]=i
            expected[(r["version_id"],key(e),"ingredient_or_added_mention")]=gid
        covered=[]
        for d in r["dose_scope_candidates"]:
            for e in d["clause_evidence"]:inside(e,clauses)
            inside(d["dose_token_evidence"],d["clause_evidence"])
            if len(d["clause_evidence"])>1:
                require(d["scope_status"]=="unresolved_punctuation_scope","cross-line dose promoted")
            for m in d["candidate_members"]:
                e=m["evidence"];inside(e,d["clause_evidence"])
                require(key(e) in im and m["raw"]==im[key(e)]["raw"]==e["quote"],"dose member mismatch")
                covered.append(key(e))
        require(len(covered)==len(set(covered)),"duplicate dose member")
        for d in r["processing_candidates"]:
            ie,pe=d["ingredient_evidence"],d["processing_evidence"]
            inside(ie,clauses);inside(pe,clauses)
            require(key(ie) in im and d["ingredient_raw"]==im[key(ie)]["raw"],"processing member mismatch")
        added=[]
        for o in r["relative_operations"]:
            e=o["evidence"];inside(e,clauses)
            if o["role"]=="added_drug_mention":added.append(key(e))
        require(len(added)==len(set(added)),"duplicate addition")
        if r["composition_kind"]=="explicit_multispan":
            require(set(covered)==set(im) and not r["relative_operations"] and all(i["role"]=="explicit_ingredient_mention" for i in im.values()),"explicit scope mismatch")
        else:
            require(r["relative_operations"] and not covered and not r["processing_candidates"] and set(added)==set(im) and all(i["role"]=="added_drug_mention" for i in im.values()),"relative scope mismatch")
    require(Counter(r["composition_kind"] for r in rows)==Counter(relative=5,explicit_multispan=2,relative_multispan=2),"complex type counts")
    require(sum(len(r["relative_operations"]) for r in rows)==26 and sum(len(r["dose_scope_candidates"]) for r in rows)==6 and sum(len(r["processing_candidates"]) for r in rows)==1 and sum(bool(r["method_evidence"]) for r in rows)==3,"complex scope counts")
    cross=by_group["XJ-BYCY-F-V5-L0870"]
    crossdose=[d for d in cross["dose_scope_candidates"] if len(d["clause_evidence"])==2]
    require(len(crossdose)==1 and [m["raw"] for m in crossdose[0]["candidate_members"]]==["白术","當歸身","陳皮"] and crossdose[0]["dose_token_evidence"]["quote"]=="各五/分","cross-line scope changed")
    require([i["raw"] for i in cross["ingredient_mentions"]]==["人參","黄茋","甘草","白术","當歸身","陳皮","柴胡","升麻"],"raw glyphs changed")
    pair=by_group["XJ-BYCY-F-V5-L0968"]
    require([o["role"] for o in pair["relative_operations"]]==["base_formula_written_abbreviation","base_formula_written_abbreviation"] and pair["composition_clauses"][0]["quote"]=="即四君四物" and pair["method_evidence"][0]["quote"]=="薑水煎服","unwritten operation or boundary")
    d=one(args.ke03_dir/"data.json");lm=one(args.ke03_dir/"mention_links_v2.json")
    require(d["base"]==BASE and lm["source_commit"]==BASE and lm["corpus_blob"]==BLOB,"KE03 baseline mismatch")
    require(subprocess.check_output(["git","-C",str(args.ke03_dir),"rev-parse","HEAD"],text=True).strip()==KE03,"KE03 commit mismatch")
    mentions=read(args.ke03_dir/"mentions_v2.jsonl")
    mm={(m["source_id"],m["start"],m["end"],m["raw"]):m for m in mentions}
    require(len(mm)==len(mentions)==7447,"KE03 mentions input mismatch")
    hc={h["id"]:h for h in d["herb_concept"]}
    links=read(P/"ke03_span_candidates.jsonl")
    seen=set();counts=Counter()
    for r in links:
        lv.validate(r);e=r["evidence"];ev(e,r["group_id"])
        k=(r["version_id"],key(e),r["role"])
        require(k not in seen and expected.get(k)==r["group_id"] and r["raw"]==e["quote"],"unexpected link")
        seen.add(k)
        m=mm.get(key(e));aligned=m is not None and r["group_id"] in m["formula_refs"]
        ids=m["concept_candidates"] if aligned else []
        status="no_exact_span_match" if m is None else "span_match_group_unconfirmed" if not aligned else "exact_span_candidate_only" if ids else "span_match_no_concept"
        require(r["candidate_concept_ids"]==ids and r["ke03_formula_ref_match"]==aligned and r["link_status"]==status and r["ke03_mention_status"]==(m["status"] if m else None),"link not reproducible")
        require(all(i in hc and hc[i]["default_reasoning"] is False and hc[i]["clinical_use"] is False for i in ids),"unsafe KE03 concept")
        counts[status]+=1
    require(seen==set(expected) and len(links)==20 and counts==Counter(exact_span_candidate_only=11,no_exact_span_match=9),"B04f link coverage")
    all_links=[r for batch in "bcdef" for r in read(K/f"round4{batch}/ke03_span_candidates.jsonl")]
    require(len(all_links)==len({r["id"] for r in all_links})==327 and Counter(r["link_status"] for r in all_links)==Counter(exact_span_candidate_only=257,no_exact_span_match=70),"cumulative link coverage")
    negatives=[]
    for field,value in [("default_retrieval",True),("drug_entity_resolution","invented"),("review","expert_verified"),("composition_kind","explicit")]:
        bad=copy.deepcopy(rows[0]);bad[field]=value;negatives.append((sv,bad))
    bad=copy.deepcopy(rows[0]);bad["relative_operations"][0]["resolved_entity_id"]="invented";negatives.append((sv,bad))
    bad=copy.deepcopy(links[0]);bad["resolved_drug_entity_id"]="invented";negatives.append((lv,bad))
    for vv,bad in negatives:
        try:vv.validate(bad)
        except ValidationError:pass
        else:raise ValueError("negative schema test failed")
    print(json.dumps(dict(status="PASS",scope_rows=58,complex_rows=9,link_counts=dict(counts),cumulative_links=327,evidence_checks=evidence_count,negative_schema_tests=len(negatives)),ensure_ascii=False))
if __name__=="__main__":
    main()
