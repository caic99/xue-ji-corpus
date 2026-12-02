#!/usr/bin/env python3
"""Read-only checks for v0.2 additive layer."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent
root=p.parents[2]
sys.path.insert(0,str(root/'work'))
from audit_corpus import books,BLOCK_RE,parse_metadata

def read(n):return [json.loads(l) for l in (p/n).read_text(encoding='utf-8').splitlines() if l.strip()]
def main():
    t=(root/'outputs/薛己核心医案_结构化样本.md').read_text(encoding='utf-8')
    src={r['meta']['source_id']:r['body'] for b in books(t) for r in b['rows']}
    groups={}
    for m in BLOCK_RE.finditer(t):
        d=parse_metadata(m.group(1))[0]
        if d.get('formula_id'):groups.setdefault(d['formula_id'],[]).append(d)
    def ev(e):
        a,b,c=e['source_id'],e['start'],e['end'];assert 0<=b<c<=len(src[a]);assert src[a][b:c]==e['quote']
    A=read('group_audit.jsonl');V=read('formula_version_candidates.jsonl');C=read('formula_concept_candidates.jsonl');R=read('formula_relation_candidates.jsonl');X=read('reference_candidates.jsonl');D=read('composition_clauses.jsonl');Q=read('witness_queue.jsonl')
    assert len(A)==122 and len({a['group_id'] for a in A})==122
    assert all(r['default_retrieval'] is False for r in A+V+C+R+X+D+Q)
    for a in A:
        assert groups[a['group_id']][0]['formula_name']==a['name']
        for e in a['evidence']:ev(e)
    for v in V:
        assert any(c['id']==v['concept_id'] for c in C)
        for e in v['composition_evidence']+v['all_group_evidence']:ev(e)
        for a in v['ingredient_mentions']:ev(a['evidence']);assert a['raw']==a['evidence']['quote']
    for r in R+X:
        for e in r.get('evidence',[])+r.get('source_evidence',[])+r.get('target_evidence',[]):ev(e)
    for d in D:
        for c in d['clauses']:ev(c['evidence'])
    for q in Q:ev(q['evidence'])
    try:import jsonschema
    except ImportError:print('JSON Schema skipped')
    else:
        schema=json.loads((p/'formula_version_candidates.schema.json').read_text())
        for v in V:jsonschema.validate(v,schema)
    print('PASS',len(A),len(V),len(X),len(D),len(Q))
if __name__=='__main__':main()
