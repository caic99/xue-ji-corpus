#!/usr/bin/env python3
"""Read-only structural/provenance validator. No medical inference."""
import argparse, json, sys
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parent
root=p.parents[1]
sys.path.insert(0,str(root/'work'))
from audit_corpus import books, BLOCK_RE, parse_metadata
def read(path):
    return [json.loads(l) for l in path.read_text(encoding='utf-8').splitlines() if l.strip()]
def spans(m):
    out=[(m['source_ref'],int(m['source_start_char']),int(m['source_end_char_exclusive']))]
    if m.get('continued_source_ref'):
        out.append((m['continued_source_ref'],int(m['continued_start_char']),int(m['continued_end_char_exclusive'])))
    for part in m.get('continued_source_refs','').split('; '):
        if part:
            a,b,c=part.split(':');out.append((a,int(b),int(c)))
    return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--corpus',type=Path,default=root/'outputs/薛己核心医案_结构化样本.md');args=ap.parse_args()
    text=args.corpus.read_text(encoding='utf-8')
    sources={r['meta']['source_id']:r for b in books(text) for r in b['rows']}
    metas=[parse_metadata(m.group(1))[0] for m in BLOCK_RE.finditer(text)]
    groups={};cases={}
    for m in metas:
        if m.get('formula_id'):groups.setdefault(m['formula_id'],[]).append(m)
        if m.get('case_id'):cases[m['case_id']]=m
    inv=[r for f in sorted((p/'inventory').glob('*.jsonl')) for r in read(f)]
    C=read(p/'formula_concept.jsonl');V=read(p/'formula_version.jsonl');R=read(p/'formula_relation.jsonl');U=[r for f in sorted((p/'usage').glob('*.jsonl')) for r in read(f)]
    assert len(sources)==5361 and len(cases)==1532 and len(groups)==1242
    assert len(inv)==len(groups) and {i['group_id'] for i in inv}==set(groups)
    def status(ms):
        return 'needs_review' if any(m.get('retrieval_status')=='needs_review' or any(sources[a]['meta'].get('retrieval_status')=='needs_review' for a,_,_ in spans(m)) for m in ms) else 'source_research_with_caveats'
    def ev(e):
        if e is None:return
        b=sources[e['source_id']]['body'];assert 0<=e['start']<e['end']<=len(b)
        assert b[e['start']:e['end']]==e['quote'],e
    def within(e,ms):
        return any(a==e['source_id'] and b<=e['start']<e['end']<=c for m in ms for a,b,c in spans(m))
    assert len({r['id'] for r in C+V+R+U})==len(C+V+R+U)
    assert all(r['default_retrieval'] is False for r in C+V+R+U)
    cids={r['id']:r for r in C};vids={r['id']:r for r in V}
    for i in inv:
        ms=groups[i['group_id']];assert i['unit_ids']==[m['text_unit_id'] for m in ms]
        assert i['spans']==[list(x) for m in ms for x in spans(m)]
        assert i['status']==status(ms)
        if i['version_id']:assert vids[i['version_id']]['group_id']==i['group_id']
    for c in C:
        assert len(c['version_ids'])==1
        assert all(vids[v]['concept_id']==c['id'] for v in c['version_ids'])
        for a in c['aliases']:ev(a['evidence']);assert a['raw']==a['evidence']['quote']
    for v in V:
        ms=groups[v['group_id']];assert v['concept_id'] in cids and v['group_status']==status(ms)
        for e in [v['composition_evidence'],v['method_evidence']]:
            ev(e)
            if e:assert within(e,ms)
        assert v['dose_processing_raw']==v['composition_evidence']['quote']
        for a in v['ingredient_mentions']:ev(a['evidence']);assert a['raw']==a['evidence']['quote'] and within(a['evidence'],ms)
    for u in U:
        m=cases[u['case_id']];ev(u['evidence']);ev(u['context_evidence'])
        assert within(u['evidence'],[m]) and u['name']==u['evidence']['quote'] and u['status']==status([m])
        if u['context_evidence']:assert within(u['context_evidence'],[m])
        assert all(u[k] is None for k in ('version_id','composition','dose','method'))
    for r in R:
        assert r['from'] in cids and r['to'] in cids and r['status']=='candidate'
        for e in r['evidence']:ev(e)
    for t in json.loads((p/'tests.json').read_text()):
        if t['mode']=='case':assert any(u['case_id']==t['query'] and u['role']==t['expect_role'] for u in U);continue
        for g in t['expect_group_ids']:
            v=next(v for v in V if v['group_id']==g);c=cids[v['concept_id']]
            assert (v['name']==t['query'] if t['mode']=='name' else any(a['raw']==t['query'] for a in c['aliases'] if t['mode']=='local_alias') if t['mode']=='local_alias' else any(a['raw']==t['query'] for a in v['ingredient_mentions']))
    try:
        import jsonschema
    except ImportError:
        print('JSON Schema skipped: jsonschema not installed')
    else:
        for name,rows in [('formula_concept',C),('formula_version',V),('formula_usage',U),('formula_relation',R)]:
            schema=json.loads((p/'schema'/f'{name}.schema.json').read_text())
            for row in rows:jsonschema.validate(row,schema)
        print('JSON Schema PASS')
    print('PASS',len(inv),len(C),len(V),len(U),len(R))
if __name__=='__main__':main()
