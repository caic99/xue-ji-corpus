#!/usr/bin/env python3
"""KE01 v0.2 independent read-only source/span and inventory checks; MIT."""
import sys, json
from pathlib import Path
P=Path(__file__).resolve().parent
R=P.parent.parent
sys.path.insert(0,str(R/'work'))
from audit_corpus import books, CORPUS
def load(p):
    return json.loads((P/p).read_text(encoding='utf-8'))
old=load('pilot_v0_1.json')
e=load('raw_evidence_v0_2.json')
new=load('pilot_batch_02_v0_2.json')
inventory=[json.loads(l) for l in (P/'inventory_case_quotes_v0_2.jsonl').read_text(encoding='utf-8').splitlines()]
src={r['meta']['source_id']:r['body'] for b in books(CORPUS.read_text(encoding='utf-8')) for r in b['rows']}
assert len(src)==5361 and len(inventory)==1533
ids={m['id'] for m in old['mappings']+new['mappings']}
assert len(ids)==len(old['mappings'])+len(new['mappings'])==77
def verify(spans):
    assert spans
    for s in spans:
        assert 0 <= s['start'] < s['end_exclusive'] <= len(src[s['source_id']])
        assert src[s['source_id']][s['start']:s['end_exclusive']]==s['quote']
    return ''.join(s['quote'] for s in spans)
for r in e['evidence']:
    assert r['mapping_id'] in ids and r['default_retrieval'] is False
    assert verify(r['raw_term_spans'])==r['raw_attested']
for m in new['mappings']:
    assert m['default_retrieval'] is False and m['clinical_use_eligible'] is False
    assert verify(m['evidence']['raw_term_spans'])==m['ancient_term']['traditional_attested']
    e2=m['evidence']; s=e2['simplified_body_span']
    md=(R/e2['simplified_source_path']).read_text(encoding='utf-8')
    body=md.split('## 简体正文\n\n',1)[1].split('\n\n## 底本与书影定位',1)[0].split('\n\n> 待核',1)[0]
    assert body[s['start']:s['end_exclusive']]==s['quote']
for row in inventory[1:]:
    if row['quote_status']=='exact_in_case':
        whole='\n\n'.join(src[s['source_id']][s['start']:s['end_exclusive']] for s in row['source_spans'])
        assert row['symptoms_quote'] in whole
assert len({row['case_id'] for row in inventory[1:]})==1532
print('OK: 77 raw term spans; 1532 case inventory; 30 new simplified spans')
