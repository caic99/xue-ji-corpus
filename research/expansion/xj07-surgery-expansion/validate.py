"""Read-only validator. python validate.py /path/to/KR3e0070_074.txt"""
import json,sys,pathlib,hashlib
p=pathlib.Path(__file__).parent
rows=[json.loads(l) for l in (p/"case_candidates.jsonl").read_text(encoding="utf-8").splitlines()]
assert len(rows)==22 and len({r["candidate_id"] for r in rows})==22
raw=pathlib.Path(sys.argv[1]).read_bytes()
s=raw.decode("utf-8")
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()==rows[0]["source_blob_sha"]
prev=0
for r in sorted(rows,key=lambda x:x["source_start_char"]):
    a,b=r["source_start_char"],r["source_end_char_exclusive"]
    assert prev<=a<b<=len(s)
    assert s[a:b].startswith(r["start_anchor"]) and s[a:b].endswith(r["end_anchor"])
    assert r["retrieval_status"]=="needs_review" and r["expert_status"]=="not_reviewed"
    prev=b
print("22 candidate spans verified; source SHA-256:",hashlib.sha256(raw).hexdigest())
