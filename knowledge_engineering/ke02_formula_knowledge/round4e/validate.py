#!/usr/bin/env python3
"""Validate B04a/b/c/d/e sidecars against the fixed corpus and fixed KE03 inputs.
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
    require(len(vm)==58,"version count")
    sv=validator(K/"round4b/text_scope.schema.json")
    lv=validator(K/"round4b/ke03_span.schema.json")
    a=read(K/"round4a/text_scope_review.jsonl");b=read(K/"round4b/text_scope_review.jsonl");c_batch=read(K/"round4c/text_scope_review.jsonl");d_batch=read(K/"round4d/text_scope_review.jsonl");e_batch=read(P/"text_scope_review.jsonl");rows=a+b+c_batch+d_batch+e_batch
    require(len(a)==len(b)==len(c_batch)==len(d_batch)==10 and len(e_batch)==9 and len({r["version_id"] for r in rows})==49,"batch size/duplicates")
    expected_links={}
    def add_link(r,e,role):
        k=(r["version_id"],key(e),role)
        require(k not in expected_links,"duplicate expected link")
        expected_links[k]=r["group_id"]
    for r in rows:
        sv.validate(r)
        v=vm[r["version_id"]];gid=r["group_id"]
        require(all(r[k]==v[k] for k in ("group_id","name","composition_kind","group_status")),"version metadata mismatch")
        c=r["composition_evidence"];original=v["composition_evidence"]
        require(c==original or (isinstance(original,list) and original==[c]),"composition changed");ev(c,gid)
        im={key(i["evidence"]):i["raw"] for i in v["ingredient_mentions"]}
        covered=[]
        for d in r["dose_scope_candidates"]:
            cl,dt=d["clause_evidence"],d["dose_token_evidence"];ev(cl,gid);ev(dt,gid)
            require(contained(cl,c) and contained(dt,cl),"dose scope outside composition")
            for m in d["candidate_members"]:
                e=m["evidence"];ev(e,gid)
                require(contained(e,cl) and im.get(key(e))==m["raw"]==e["quote"],"dose member mismatch")
                covered.append(key(e))
        require(len(covered)==len(set(covered)),"duplicate dose member")
        if r["composition_kind"]=="explicit":
            require(set(covered)==set(im),"explicit dose coverage incomplete")
            require(not r["relative_operations"],"relative operator in explicit record")
        else:
            require(bool(r["relative_operations"]),"missing relative annotation")
        for d in r["processing_candidates"]:
            ie,pe=d["ingredient_evidence"],d["processing_evidence"];ev(ie,gid);ev(pe,gid)
            require(contained(ie,c) and contained(pe,c) and im.get(key(ie))==d["ingredient_raw"],"processing member mismatch")
        for o in r["relative_operations"]:
            e=o["evidence"];ev(e,gid);require(contained(e,c),"relative phrase outside composition")
            if o["role"]=="removed_drug_mention":
                require(key(e) not in im and key(e) not in covered,"removed drug counted as composition")
                add_link(r,e,"removed_drug_mention")
            if o["role"]=="added_drug_mention":
                require(key(e) in im,"added drug not in source mention list")
        for i in v["ingredient_mentions"]:
            ev(i["evidence"],gid);add_link(r,i["evidence"],"ingredient_or_added_mention")
        if r["method_evidence"]:
            ev(r["method_evidence"],gid)
            legacy_method=v.get("method_evidence")
            if legacy_method is not None:
                require(contained(r["method_evidence"],legacy_method),"method not in legacy method")
            else:
                require(any(contained(r["method_evidence"],e) for e in v.get("all_group_evidence",[])),"method not in group evidence")
    q=read(K/"round4a/witness_recheck_queue.jsonl");oldq=read(K/"round2/witness_queue.jsonl")
    oq={r["id"]:r for r in oldq}
    require(len(q)==8 and {r["prior_issue_id"] for r in q}==set(oq),"witness queue coverage")
    for r in q:
        ev(r["original_evidence"]);require(r["original_evidence"]==oq[r["prior_issue_id"]]["evidence"],"witness evidence changed")
        require(r["source_body"]==src[r["original_evidence"]["source_id"]],"witness full body mismatch")
        require(r["review_status"]=="open" and r["image_status"]=="not_newly_viewed" and r["independent_reading"] is None and r["image_sha256"] is None and r["default_retrieval"] is False,"witness promoted")
    x=one(K/"round4a/unresolved_reference.json")
    require(src[x["source_id"]]==x["source_quote"] and x["target_group"] is None and x["default_retrieval"] is False,"xref promoted")
    for m in x["exact_mentions"]:
        for e in m["matches"]:
            ev(dict(e,source_id=m["source_id"]))
    for m in x["all_written_name_heading_candidates"]:
        require(src[m["source_id"]].startswith(m["heading_quote"]),"heading mismatch")
    d=one(args.ke03_dir/"data.json"); lm=one(args.ke03_dir/"mention_links_v2.json")
    require(d["base"]==BASE and lm["source_commit"]==BASE and lm["corpus_blob"]==BLOB,"KE03 baseline mismatch")
    require(subprocess.check_output(["git","-C",str(args.ke03_dir),"rev-parse","HEAD"],text=True).strip()==KE03,"KE03 commit mismatch")
    mentions=read(args.ke03_dir/"mentions_v2.jsonl")
    mm={(m["source_id"],m["start"],m["end"],m["raw"]):m for m in mentions}
    require(len(mm)==len(mentions)==7447,"KE03 mentions input mismatch")
    hc={h["id"]:h for h in d["herb_concept"]}
    links=read(K/"round4b/ke03_span_candidates.jsonl")+read(K/"round4c/ke03_span_candidates.jsonl")+read(K/"round4d/ke03_span_candidates.jsonl")+read(P/"ke03_span_candidates.jsonl")
    seen=set();counts=Counter()
    for r in links:
        lv.validate(r);e=r["evidence"];ev(e,r["group_id"])
        k=(r["version_id"],key(e),r["role"])
        require(k not in seen and expected_links.get(k)==r["group_id"],"link not expected")
        seen.add(k)
        require(r["raw"]==e["quote"],"link raw mismatch")
        m=mm.get(key(e));aligned=m is not None and r["group_id"] in m["formula_refs"]
        ids=m["concept_candidates"] if aligned else []
        status="no_exact_span_match" if m is None else "span_match_group_unconfirmed" if not aligned else "exact_span_candidate_only" if ids else "span_match_no_concept"
        require(r["candidate_concept_ids"]==ids and r["ke03_formula_ref_match"]==aligned and r["link_status"]==status and r["ke03_mention_status"]==(m["status"] if m else None),"link not reproducible")
        require(all(i in hc and hc[i]["default_reasoning"] is False and hc[i]["clinical_use"] is False for i in ids),"unsafe KE03 concept")
        counts[status]+=1
    require(seen==set(expected_links),"link coverage")
    require(len(links)==307 and counts["exact_span_candidate_only"]==246 and counts["no_exact_span_match"]==61,"crosswalk counts")
    require(sum(len(r["dose_scope_candidates"]) for r in c_batch)==31,"B04c dose scopes")
    require(sum(len(r["processing_candidates"]) for r in c_batch)==20,"B04c processing scopes")
    require(sum(bool(r["method_evidence"]) for r in c_batch)==9,"B04c method scopes")
    unresolved=[r for r in c_batch if "各錢五分" in r["composition_evidence"]["quote"]]
    require(len(unresolved)==1 and "不补缺省数字" in unresolved[0]["note"],"missing-number caveat")
    require(sum(len(r["dose_scope_candidates"]) for r in d_batch)==33,"B04d dose scopes")
    require(sum(len(r["processing_candidates"]) for r in d_batch)==28,"B04d processing scopes")
    require(sum(bool(r["method_evidence"]) for r in d_batch)==10,"B04d method scopes")
    ambiguous=[r for r in d_batch if r["group_id"]=="XJ-ZTLY-F-V2-P042"]
    require(len(ambiguous)==1,"B04d interrupted shared dose")
    shared=[d for d in ambiguous[0]["dose_scope_candidates"] if d["scope_status"]=="unresolved_punctuation_scope"]
    require(len(shared)==1 and len(shared[0]["candidate_members"])==9 and all(m["raw"]!="肉桂" for m in shared[0]["candidate_members"]),"interrupted shared dose remains candidate")
    variant=[r for r in d_batch if r["group_id"]=="XJ-KCLY-F-H13-P053"]
    require(len(variant)==1 and "黃連" in variant[0]["composition_evidence"]["quote"] and "黃芩" not in variant[0]["composition_evidence"]["quote"] and "怒動肝火" not in variant[0]["method_evidence"]["quote"],"variant or method boundary altered")
    require(sum(len(r["dose_scope_candidates"]) for r in e_batch)==25,"B04e dose scopes")
    require(sum(len(r["processing_candidates"]) for r in e_batch)==19,"B04e processing scopes")
    require(sum(bool(r["method_evidence"]) for r in e_batch)==9,"B04e method scopes")
    by_group={r["group_id"]:r for r in e_batch}
    require("生地黃" in by_group["XJ-LZWKFH-F-V5-P056"]["composition_evidence"]["quote"] and "熟地黃" not in by_group["XJ-LZWKFH-F-V5-P056"]["composition_evidence"]["quote"],"raw rehmannia variant")
    short=by_group["XJ-LZWKFH-F-V7-P148"]
    short_members=[m["raw"] for d in short["dose_scope_candidates"] for m in d["candidate_members"]]
    require(len(short_members)==8 and "茯神" in short_members and "當歸" not in short_members and "遠志" not in short_members,"short witness must not be supplemented")
    for gid in ("XJ-ZTLY-F-V2-P020","XJ-ZTLY-F-V2-P030"):
        require("加" not in by_group[gid]["method_evidence"]["quote"],"derivative clause not a method")
    require(all(v["id"] in {r["version_id"] for r in rows} for v in versions if v["composition_kind"]=="explicit"),"remaining explicit versions")
    negatives=[]
    for field,value in [("default_retrieval",True),("drug_entity_resolution","invented"),("review","expert_verified")]:
        bad=copy.deepcopy(rows[0]);bad[field]=value;negatives.append((sv,bad))
    bad=copy.deepcopy(links[0]);bad["resolved_drug_entity_id"]="invented";negatives.append((lv,bad))
    for vv,bad in negatives:
        try:vv.validate(bad)
        except ValidationError:pass
        else:raise ValueError("negative schema test failed")
    print(json.dumps(dict(status="PASS",scope_rows=len(rows),witness_open=len(q),link_counts=dict(counts),evidence_checks=evidence_count,negative_schema_tests=len(negatives)),ensure_ascii=False))
if __name__=="__main__":
    main()
