#!/usr/bin/env python3
"""Validate the B05a immutable research sidecar against the frozen corpus."""
import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
from collections import Counter

P = Path(__file__).resolve().parent
K = P.parent
ROOT = K.parents[1]
sys.path.insert(0, str(ROOT / "work"))
from audit_corpus import books, BLOCK_RE, parse_metadata

def require(test, message):
    if not test:
        raise ValueError(message)

def git_blob(path):
    raw = path.read_bytes()
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, default=ROOT / "outputs/薛己核心医案_结构化样本.md")
    args = parser.parse_args()
    d = json.loads((P / "usage_context_review.json").read_text(encoding="utf-8"))
    require(d["source_commit"] == "0b6208d000c0ef2823456a970f60b14782183dfa", "wrong source commit")
    require(git_blob(args.corpus) == d["source_blob"] == "e8459e27e93711c44357fafcf7d106f97ecaca26", "wrong source blob")
    up = K / "usage/NKZY.jsonl"
    require(git_blob(up) == d["original_usage_blob"], "old usage changed")
    old = [json.loads(line) for line in up.read_text(encoding="utf-8").splitlines() if line.strip()]
    old = [u for u in old if u["role"] == "mention_only_role_unresolved"][:24]
    corpus = args.corpus.read_text(encoding="utf-8")
    src = {r["meta"]["source_id"]: r["body"] for b in books(corpus) for r in b["rows"]}
    metas = [parse_metadata(m.group(1))[0] for m in BLOCK_RE.finditer(corpus)]
    cases = {m["case_id"]: m for m in metas if m.get("case_id")}
    rows = d["rows"]
    require(len(rows) == 24 and [r["usage_id"] for r in rows] == [u["id"] for u in old], "batch coverage")
    require(d["clinical_default"] is False and d["remaining_unreviewed"] == 772 and d["cumulative_reviewed"] == 35, "state mismatch")
    def check(r, u):
        require(r["default_retrieval"] is False and r["resolved_version_id"] is None and r["review"] == "AI_context_reviewed_not_human_reviewed", "research isolation")
        require(r["original_role"] == u["role"] and r["source_status"] == u["status"] and r["case_id"] == u["case_id"] and r["name"] == u["name"] and r["mention_evidence"] == u["evidence"], "old mention changed")
        require(r["role_candidate"] == "actual_reported", "unexpected role in this batch")
        m, c, a = (r[k] for k in ("mention_evidence", "case_context", "action_evidence"))
        for e in (m,c,a):
            require(e["source_id"] == m["source_id"] and 0 <= e["start"] < e["end"] <= len(src[e["source_id"]]) and src[e["source_id"]][e["start"]:e["end"]] == e["quote"], "wrong source span")
        cm = cases[r["case_id"]]
        require(c["source_id"] == cm["source_ref"] and c["start"] == int(cm["source_start_char"]) and c["end"] == int(cm["source_end_char_exclusive"]), "wrong case boundary")
        require(c["start"] <= a["start"] <= m["start"] < m["end"] <= a["end"] <= c["end"], "action not in case")
        k = r["attribution_kind"]
        require(k in ("unspecified","narrator_context","explicit_narrator"), "unknown attribution")
        require((r["treating_person_candidate"] is None) if k == "unspecified" else (r["treating_person_candidate"] == "余" and "余" in c["quote"]), "attribution evidence missing")
        if k == "explicit_narrator":
            require(a["quote"].startswith("余用"), "direct narrator not explicit")
        if r["relation_or_modification_raw"] is not None:
            require(r["relation_or_modification_raw"] in a["quote"], "unwritten modification")
    for r,u in zip(rows,old):
        check(r,u)
    counts = Counter(r["attribution_kind"] for r in rows)
    require(counts == Counter(narrator_context=14, unspecified=8, explicit_narrator=2) and dict(counts) == d["attribution_counts"], "counts mismatch")
    n = 0
    for field,value in [("default_retrieval",True),("resolved_version_id","invented"),("action_evidence",{**rows[0]["action_evidence"],"quote":"wrong"})]:
        bad = copy.deepcopy(rows[0])
        bad[field] = value
        try:
            check(bad,old[0])
        except ValueError:
            n += 1
        else:
            raise ValueError("negative test failed")
    print(json.dumps({"status":"PASS","rows":len(rows),"attribution_counts":dict(counts),"negative_tests":n},ensure_ascii=False))

if __name__ == "__main__":
    main()
