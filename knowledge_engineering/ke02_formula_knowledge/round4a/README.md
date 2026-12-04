# B04a — textual dose-scope review (not a historical edition adjudication)

Fixed corpus 0b6208d000c0ef2823456a970f60b14782183dfa. First ten existing v0.1 version records, reviewed against the full fixed source. All candidate scopes retain exact code-point evidence and raw historical quantities, without modern conversion. Anomalous punctuation and suspected dosage variants remain unresolved. Relative composition operations do not expand, infer dose, or resolve identities. All sidecars are research-only; they are not automatically loaded into clinical retrieval.

- text_scope_review.jsonl: ten reviewed versions, 19 grouped dose-scope candidates, 21 processing candidates, 11 relative operation tokens.
- witness_recheck_queue.jsonl: eight open issues; no new image pixels obtained. Five have inherited physical page/image locators. NCL NKCZ catalog verified via Commons; Q004/Q005 add Tokyo V11:1104 parallel catalog pointers, with volume/page mapping and image reading unverified. No edition identity merge.
- unresolved_reference.json: full working-transcription written-name search, including the sections labelled 潰瘍. No matching independent heading; do not redirect to 瘰癧 or presume a printing error. Search not exhaustive across historical editions or variant spellings.
- validation.json: generated assertion counts, not Python execution. Independent Python CI branch exists, not included in PR #8; inspect run 46920661429 for actual result.

Next: finish Python acceptance evidence; extend textual scope review of remaining 48 versions in batches of 10; acquire actual target page pixels before closing witness issues. Do not overwrite old records or upgrade default_retrieval.
