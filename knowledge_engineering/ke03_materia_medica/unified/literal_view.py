"""Read-only v0.4.2 literal overlay; explicit research-only opt-in.
Run from the repository root: python .../literal_view.py --ke02-root /path/to/pinned/KE02/worktree
"""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from loader import ResearchView, git_blob

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent.parent
SIDECAR = ROOT / "unified/literal_reindex_v042.json"

def key(r):
    return r["source_id"], r["start"], r["end"], r["raw"]

def parents(r, group):
    return sorted((dict(start=x["start"], end=x["end"], raw=x["raw"]) for x in group
                   if x["start"] <= r["start"] and x["end"] >= r["end"]
                   and (x["start"] < r["start"] or x["end"] > r["end"])),
                  key=lambda x:(x["start"],-x["end"],x["raw"]))

class LiteralResearchView(ResearchView):
    def __init__(self, *, research_only=False):
        super().__init__(research_only=research_only)
        self.reindex=json.loads(SIDECAR.read_text(encoding="utf-8"))
        for k,v in self.reindex["input_blobs"].items():
            if git_blob(ROOT/k)!=v:
                raise ValueError("source mismatch: "+k)
        if self.reindex["policy"]["clinical_use"] is not False or self.reindex["policy"]["default_retrieval"] is not False:
            raise ValueError("invalid research policy")
        old=[json.loads(l) for l in (ROOT/"mentions_v2.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        self.rows=[dict(x, form_candidates=[], default_retrieval=False, clinical_use=False) for x in old]+self.reindex["delta"]
        grouped=defaultdict(list)
        for x in self.rows: grouped[x["source_id"]].append(x)
        for x in self.rows:
            x["nested_in"]=parents(x,grouped[x["source_id"]])
            x["status"]="nested_candidate" if x["nested_in"] else "standalone_literal_candidate"
        self.by_key={key(x):x for x in self.rows}
        if len(self.by_key)!=len(self.rows):raise ValueError("duplicate spans")
    def literal_mentions(self, raw=None):
        return [x for x in self.rows if raw is None or x["raw"]==raw]
    def ke02_candidates(self):
        return self.reindex["crosswalk"]

def parse(s):
    h=list(re.finditer(r'^# 《([^》]+)》[^\n]*$',s,re.M)); assert len(h)==8
    records={}
    for i,x in enumerate(h):
        sec=s[x.start():h[i+1].start() if i+1<len(h) else len(s)]
        for m in re.finditer(r'^##### (\S+)\n\n```yaml\n([\s\S]*?)\n```\n\n([\s\S]*?)(?=\n#{3,5} |\Z)',sec,re.M):
            assert m[1] not in records
            records[m[1]]=m[3].rstrip()
    return records

def meta(s):
    out={}
    for l in s.splitlines():
        m=re.match(r'^([A-Za-z_][A-Za-z_0-9]*):\s*(.*)$',l)
        if m:
            try:out[m[1]]=str(json.loads(m[2]))
            except ValueError:out[m[1]]=m[2].strip('"')
    return out

def validate(ke02_root):
    v=LiteralResearchView(research_only=True)
    d=v.docs["data.json"]; b=v.docs["round3/candidate_batch01.json"]; p=v.reindex
    source=REPO/d["corpus_path"]
    assert git_blob(source)==p["corpus_blob"]
    s=source.read_text(encoding="utf-8");records=parse(s)
    assert len(records)==5361
    spans=defaultdict(list)
    for m in re.finditer(r'```yaml\n([\s\S]*?)\n```',s):
        a=meta(m[1])
        if not a.get("case_id") and not a.get("text_unit_id"):continue
        ss=[(a.get("source_ref"),a.get("source_start_char"),a.get("source_end_char_exclusive"))]
        if a.get("continued_source_ref"):
            ss.append((a["continued_source_ref"],a["continued_start_char"],a["continued_end_char_exclusive"]))
        ss.extend(x.split(":") for x in a.get("continued_source_refs","").split("; ") if x)
        for sid,start,end in ss:
            spans[sid].append((int(start),int(end),a))
    terms=defaultdict(lambda:{"concepts":set(),"forms":set()})
    for c in d["herb_concept"]+b["cards"]:
        for t in [c["raw_name"]]+c["alias_candidates"]:terms[t]["concepts"].add(c["id"])
    for f in b["forms"]:terms[f["raw_name"]]["forms"].add(f["id"])
    assert len(terms)==69
    expected=set()
    for sid,body in records.items():
        for t in terms:
            start=body.find(t)
            while start!=-1:
                expected.add((sid,start,start+len(t),t));start=body.find(t,start+1)
    assert set(v.by_key)==expected
    grouped=defaultdict(list)
    for x in v.rows:grouped[x["source_id"]].append(x)
    for x in v.rows:
        assert records[x["source_id"]][x["start"]:x["end"]]==x["raw"]
        t=terms[x["raw"]]
        assert set(x["concept_candidates"])==t["concepts"] and set(x["form_candidates"])==t["forms"]
        cv=[a for start,end,a in spans[x["source_id"]] if start<=x["start"] and end>=x["end"]]
        assert cv
        for k,field in [("case_refs","case_id"),("formula_refs","formula_id"),("text_unit_refs","text_unit_id")]:
            assert set(x[k])=={a[field] for a in cv if a.get(field)}
        assert x["nested_in"]==parents(x,grouped[x["source_id"]])
        assert x["default_retrieval"] is False and x["clinical_use"] is False
    old=[json.loads(l) for l in (ROOT/"mentions_v2.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    old_keys={key(x) for x in old}
    assert {key(x) for x in p["delta"]}==expected-old_keys
    status_changes={key(x) for x in old if x["status"]!=v.by_key[key(x)]["status"]}
    assert status_changes=={key(x) for x in p["legacy_nested_status_updates"]}
    for x in p["legacy_nested_status_updates"]:
        assert x["nested_in"]==v.by_key[key(x)]["nested_in"]
    by_word=Counter(x["raw"] for x in v.rows)
    assert {x["raw"]:x["count"] for x in p["terms"]}=={t:by_word[t] for t in terms}
    cross={}
    for batch in ("round4b","round4c","round4d","round4e"):
        path=ke02_root/"knowledge_engineering/ke02_formula_knowledge"/batch/"ke03_span_candidates.jsonl"
        for line in path.read_text(encoding="utf-8").splitlines():
            x=json.loads(line); assert x["id"] not in cross
            cross[x["id"]]=(batch,x)
    assert len(cross)==307 and {x["ke02_id"] for x in p["crosswalk"]}==set(cross)
    for x in p["crosswalk"]:
        batch,o=cross[x["ke02_id"]];e=o["evidence"]
        assert x["batch"]==batch and x["role"]==o["role"] and x["group_id"]==o["group_id"] and x["previous"]==o["link_status"]
        assert (x["source_id"],x["start"],x["end"],x["raw"])==(e["source_id"],e["start"],e["end"],e["quote"]) and records[e["source_id"]][e["start"]:e["end"]]==e["quote"]
        hit=v.by_key.get(key(x));match=bool(hit and x["group_id"] in hit["formula_refs"])
        assert x["status"]==("exact_span_formula_candidate" if match else "no_exact_span_formula_match")
        assert set(x["concept_candidates"])==set(hit["concept_candidates"] if match else [])
        assert set(x["form_candidates"])==set(hit["form_candidates"] if match else [])
        assert x["resolved_drug_entity_id"] is None and x["default_retrieval"] is False
    c=p["counts"];assert c["combined"]==len(expected)==8158
    assert c["new_exact_hits"]==len(p["delta"])==711
    assert c["legacy_nested_status_updates"]==len(status_changes)==198
    assert c["combined_nested"]==sum(x["status"]=="nested_candidate" for x in v.rows)
    assert c["cases"]==len({z for x in v.rows for z in x["case_refs"]})
    assert c["formula_groups"]==len({z for x in v.rows for z in x["formula_refs"]})
    assert c["crosswalk_matched"]==sum(x["status"]=="exact_span_formula_candidate" for x in p["crosswalk"])==287
    assert c["crosswalk_unmatched"]==20
    assert c["removed_drug_mentions"]==sum(x["role"]=="removed_drug_mention" for x in p["crosswalk"])==6
    try:LiteralResearchView()
    except PermissionError:pass
    else:raise AssertionError("default access unexpectedly allowed")
    print(json.dumps(c,ensure_ascii=False))
    print("PASS independent full rescan, codepoint spans, all nested parents, associations, KE02 role-preserving crosswalk, research gate")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--ke02-root",required=True,type=Path)
    validate(parser.parse_args().ke02_root)
