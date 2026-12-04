#!/usr/bin/env python3
"""Validate B05a+B05b against frozen NKZY mentions and case spans."""
import argparse
import copy
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

P=Path(__file__).resolve().parent
K=P.parent
ROOT=K.parents[1]
sys.path.insert(0,str(ROOT/"work"))
from audit_corpus import books, BLOCK_RE, parse_metadata

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def blob(p):
    raw=p.read_bytes()
    return hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--corpus",type=Path,default=ROOT/"outputs/薛己核心医案_结构化样本.md")
    args=ap.parse_args()
    a_path=K/"round5a/usage_context_review.json"
    d=json.loads((P/"usage_context_review.json").read_text(encoding="utf-8"))
    prior=json.loads(a_path.read_text(encoding="utf-8"))
    up=K/"usage/NKZY.jsonl"
    require(d["source_commit"]=="0b6208d000c0ef2823456a970f60b14782183dfa","source commit")
    require(blob(args.corpus)==d["source_blob"]=="e8459e27e93711c44357fafcf7d106f97ecaca26","source blob")
    require(blob(up)==d["original_usage_blob"] and blob(a_path)==d["prior_sidecar_blob"],"unchanged originals")
    old=[json.loads(l) for l in up.read_text(encoding="utf-8").splitlines() if l.strip()]
    unresolved=[u for u in old if u["role"]=="mention_only_role_unresolved"]
    require(len(old)==59 and len(unresolved)==50,"legacy counts")
    require([r["usage_id"] for r in prior["rows"]+d["rows"]]==[u["id"] for u in unresolved],"all and only unresolved rows")
    require(len(prior["rows"])==24 and len(d["rows"])==26 and d["cumulative_reviewed"]==61 and d["remaining_unreviewed"]==746 and d["clinical_default"] is False,"state")
    txt=args.corpus.read_text(encoding="utf-8")
    src={r["meta"]["source_id"]:r["body"] for b in books(txt) for r in b["rows"]}
    metas=[parse_metadata(m.group(1))[0] for m in BLOCK_RE.finditer(txt)]
    cases={m["case_id"]:m for m in metas if m.get("case_id")}
    def check(r,u):
        require(r["usage_id"]==u["id"] and r["case_id"]==u["case_id"] and r["name"]==u["name"] and r["mention_evidence"]==u["evidence"] and r["original_role"]==u["role"] and r["source_status"]==u["status"],"old mention changed")
        require(r["default_retrieval"] is False and r["resolved_version_id"] is None and r["review"]=="AI_context_reviewed_not_human_reviewed","isolation")
        m,c,a=(r[k] for k in ("mention_evidence","case_context","action_evidence"))
        for e in (m,c,a):
            require(e["source_id"]==m["source_id"] and 0<=e["start"]<e["end"]<=len(src[e["source_id"]]) and src[e["source_id"]][e["start"]:e["end"]]==e["quote"],"span")
        cm=cases[r["case_id"]]
        require(c["source_id"]==cm["source_ref"] and c["start"]==int(cm["source_start_char"]) and c["end"]==int(cm["source_end_char_exclusive"]),"case boundary")
        require(c["start"]<=a["start"]<=m["start"]<m["end"]<=a["end"]<=c["end"],"containment")
        k=r["attribution_kind"]
        require(k in ("unspecified","narrator_context","explicit_narrator","explicit_patient_self_use"),"attribution kind")
        if k=="explicit_patient_self_use":
            require(r["treating_person_candidate"]=="patient" and r["role_candidate"]=="other_person_actual_reported" and a["quote"].startswith("自用") and a["quote"].endswith("不應"),"self-use not narrator")
        else:
            require(r["role_candidate"]=="actual_reported","role")
            require(r["treating_person_candidate"] is None if k=="unspecified" else r["treating_person_candidate"]=="余" and "余" in c["quote"],"attribution")
            if k=="explicit_narrator":
                require(a["quote"].startswith("余用"),"direct attribution")
        raw=r["relation_or_modification_raw"]
        require(raw is None or raw in a["quote"],"unwritten relation")
    for r,u in zip(d["rows"],unresolved[24:]):
        check(r,u)
    require(Counter(r["role_candidate"] for r in d["rows"])==Counter(d["role_counts"])==Counter(actual_reported=25,other_person_actual_reported=1),"role counts")
    require(Counter(r["attribution_kind"] for r in d["rows"])==Counter(d["attribution_counts"])==Counter(unspecified=17,explicit_narrator=1,narrator_context=7,explicit_patient_self_use=1),"attribution counts")
    idx=next(i for i,r in enumerate(d["rows"]) if r["attribution_kind"]=="explicit_patient_self_use")
    n=0
    for key,value in [("default_retrieval",True),("resolved_version_id","invented"),("role_candidate","actual_reported")]:
        bad=copy.deepcopy(d["rows"][idx]);bad[key]=value
        try:
            check(bad,unresolved[24+idx])
        except ValueError:
            n+=1
        else:
            raise ValueError("negative test failed")
    print(json.dumps({"status":"PASS","B05b_rows":26,"NKZY_reviewed":59,"negative_tests":n},ensure_ascii=False))

if __name__=="__main__":
    main()
