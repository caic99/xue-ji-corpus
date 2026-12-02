#!/usr/bin/env python3
"""KE01 consolidated v0.3, standard-library read-only checks. MIT."""
import hashlib, json, re, sys
from pathlib import Path
P=Path(__file__).resolve().parent
R=P.parent.parent
sys.path.insert(0,str(R/'work'))
from audit_corpus import books, CORPUS
def load(name):
    return json.loads((P/name).read_text(encoding='utf-8'))
def lines(name):
    return [json.loads(l) for l in (P/name).read_text(encoding='utf-8').splitlines()]
def blob(path):
    b=path.read_bytes()
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def index(rows,key):
    d={r[key]:r for r in rows}
    assert len(d)==len(rows),key
    return d
d=load('consolidated_v0_3.json')
assert d['version']=='0.3.0' and d['authoritative'] is True
assert blob(CORPUS)==d['source_blob'], 'frozen corpus blob mismatch'
src={r['meta']['source_id']:r['body'] for b in books(CORPUS.read_text(encoding='utf-8')) for r in b['rows']}
assert len(src)==5361
concepts=index(d['concepts'],'id')
terms=index(d['ancient_terms'],'id')
variants=index(d['modern_variants'],'id')
maps=index(d['mappings'],'id')
assert len(maps)==109 and len(concepts)==104
assert len(terms)==109 and len(variants)==109
for v in variants.values():
    assert v['concept_id'] in concepts and v['origin']=='synthetic_ai_not_patient'
def verify(spans):
    assert spans
    for s in spans:
        assert 0<=s['start']<s['end_exclusive']<=len(src[s['source_id']])
        assert src[s['source_id']][s['start']:s['end_exclusive']]==s['quote'],s
    return ''.join(s['quote'] for s in spans)
for m in maps.values():
    assert m['concept_id'] in concepts and m['ancient_id'] in terms
    assert concepts[m['concept_id']]['kind']=='symptom_or_sign'
    assert all(m[k] is False for k in ('default_retrieval','research_candidate','clinical_use_eligible'))
    assert m['review_status']=='model_draft_pending_expert'
    assert m['context']['subject']=='case_patient'
    assert m['context']['phase'] in ('pre_intervention','during_intervention','post_intervention','unknown')
    assert m['context']['assertion'] in ('present','absent','uncertain','hypothetical','resolved','unrecorded','unknown')
    assert m['scope'] and m['counterevidence']
    assert not any(k in m for k in ('syndrome_id','mechanism_id','formula_id','treatment_id'))
    e=m['evidence']
    assert e['source_blob']==d['source_blob']
    assert verify(e['raw_term_spans'])==terms[m['ancient_id']]['traditional_attested'],m['id']
    assert all(any(s['source_id']==c['source_id'] and c['start']<=s['start']<s['end_exclusive']<=c['end_exclusive'] for c in e['source_case_spans']) for s in e['raw_term_spans'])
    path=R/e['simplified_source_path']
    assert blob(path)==e['simplified_blob'],m['id']
    md=path.read_text(encoding='utf-8')
    body=md.split('## 简体正文\n\n',1)[1].split('\n\n## 底本与书影定位',1)[0].split('\n\n> 待核',1)[0]
    s=e['simplified_body_span']
    assert body[s['start']:s['end_exclusive']]==s['quote'],m['id']
    assert e['scan_and_alignment_links']
inventory=lines('inventory_case_quotes_v0_2.jsonl')
assert len(inventory)==1533
case_index=index(inventory[1:],'case_id')
missing={c['case_id'] for c in case_index.values() if c['quote_status']=='field_missing'}
assert len(missing)==244
candidates=lines('missing_field_literal_candidates_v0_3.jsonl')
assert set(index(candidates[1:],'case_id'))==missing
hits=0
for c in candidates[1:]:
    for m in c['mentions']:
        hits+=1
        assert verify(m['source_spans'])==m['term']
        assert m['default_retrieval'] is False and m['assertion']=='unknown'
        assert all(k in maps for k in m['mapping_candidates'])
        assert all(any(s['source_id']==v['source_id'] and v['start']<=s['start']<s['end_exclusive']<=v['end_exclusive'] for v in case_index[c['case_id']]['source_spans']) for s in m['source_spans'])
assert hits==565
print('KE01 v0.3 OK: 109 unique mappings, 104 concepts, 109 frozen + simplified evidence spans, 244 missing-field cases, 565 literal candidates, zero admissions')
