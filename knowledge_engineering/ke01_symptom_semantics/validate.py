#!/usr/bin/env python3
"""Read-only KE01 pilot validator and deterministic retrieval smoke test (MIT).
Run at any cwd: python3 knowledge_engineering/ke01_symptom_semantics/validate.py
Use --check-upstream with a checkout whose source files match the pinned baseline.
"""
import argparse, hashlib, json
from pathlib import Path
P = Path(__file__).resolve().parent
a=argparse.ArgumentParser()
a.add_argument('--check-upstream', action='store_true')
args=a.parse_args()
d=json.loads((P/'pilot_v0_1.json').read_text(encoding='utf-8'))
def indexed(rows, key):
    out={r[key]:r for r in rows}
    assert len(out)==len(rows), ('duplicate',key)
    return out
cs=indexed(d['cases'],'case_id')
ss=indexed(d['concepts'],'id')
ts=indexed(d['ancient_terms'],'id')
ms=indexed(d['mappings'],'id')
vs=indexed(d['modern_variants'],'id')
indexed(d['negative_rules'],'id')
indexed(d['tests'],'id')
assert len({c['work_id'] for c in cs.values()})==8
assert len(ms)>=30
for c in cs.values():
    if args.check_upstream:
        raw=(P.parent.parent/c['source_path']).read_bytes()
        blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        assert blob==c['blob'], ('upstream blob mismatch',c['case_id'])
        text=raw.decode('utf-8')
        body=text.split('## 简体正文\n\n',1)[1].split('\n\n## 底本与书影定位',1)[0].split('\n\n> 待核',1)[0]
        assert body==c['body']
for v in vs.values():
    assert v['origin']=='synthetic_ai_not_patient' and v['concept_id'] in ss
for m in ms.values():
    assert m['concept_id'] in ss and m['ancient_id'] in ts
    e=m['evidence']; c=cs[e['case_id']]
    assert c['partition']=='development'
    assert e['commit']==d['upstream_commit'] and e['blob']==c['blob']
    assert e['source_path']==c['source_path'] and e['source_url']==c['source_url']
    assert e['frozen_case_spans']==c['source_case_spans'] and e['source_ids']
    assert all(0<=s['start']<s['end_exclusive'] for s in e['frozen_case_spans'])
    assert e['scan_and_alignment_links'] and e['raw_term_spans'] is None
    assert 0<=e['start']<e['end_exclusive']<=len(c['body'])
    assert c['body'][e['start']:e['end_exclusive']]==e['quote']
    assert ts[m['ancient_id']]['attested_simplified']==e['quote']
    assert ss[m['concept_id']]['kind']=='symptom_or_sign'
    assert m['default_retrieval'] is False and m['clinical_use_eligible'] is False
    assert m['review_status']=='model_draft_pending_expert'
    assert m['scope'] and m['counterevidence']
    assert not any(k in m for k in ('syndrome_id','mechanism_id','formula_id','treatment_id'))
    if m['relation'] in ('partial','related','not_equivalent','uncertain'):
        assert not m['research_candidate']
held=[c for c in cs.values() if c['partition']=='holdout']
def retrieve(t,mode):
    ok=t['assertion']=='present' and t['subject']=='self' and t['time']=='current'
    q=t['query']
    v=next((v for v in vs.values() if v['text']==q),None)
    m=next((m for m in ms.values() if v and m['concept_id']==v['concept_id'] and m['research_candidate']),None)
    if mode=='literal': terms=[q]
    elif mode=='controlled': terms=[ts[m['ancient_id']]['normalized']] if ok and m else []
    else: terms=[q]+(['热','寒热','晡热'] if '发烧' in q or '发热' in q else [])
    return sorted(c['case_id'] for c in held if any(x in c['body'] for x in terms))
for mode in ('literal','controlled','broad'):
    tp=fp=fn=0
    for t in d['tests']:
        got=retrieve(t,mode)
        assert got==next(x['got'] for x in d['results'][mode]['details'] if x['id']==t['id'])
        if t['type']=='abstain': continue
        g,e=set(got),set(t['expected'])
        tp+=len(g&e); fp+=len(g-e); fn+=len(e-g)
        if mode=='controlled' and t['type']=='guard': assert not g
    r=d['results'][mode]
    assert (tp,fp,fn)==(r['tp'],r['fp'],r['fn'])
    print(mode, 'TP',tp,'FP',fp,'FN',fn,'precision',tp/(tp+fp) if tp+fp else None,'recall',tp/(tp+fn) if tp+fn else None)
print('OK',len(ms),'maps;',len(cs),'cases;',len(held),'held out; no clinical/default admissions')
