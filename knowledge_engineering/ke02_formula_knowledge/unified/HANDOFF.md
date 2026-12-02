# KE-02 B03 / v0.3.0

Parent e07acaa6d5cf262a0d9b121edd3bb533b0d36756; source 0b6208d000c0ef2823456a970f60b14782183dfa. The unified directory adds a generated group index (all 1,242 groups), common version view schema, and read-only loader. No source or v0.1/v0.2 record changed. A group with a cross-reference or name-only remains without a version; 57 candidate targets are not identity links. XJ-LZWKFH-F-V3-P012 has no resolved candidate target.

Run from repo root:

```sh
python3 knowledge_engineering/ke02_formula_knowledge/unified/loader.py --research-only --validate
python3 knowledge_engineering/ke02_formula_knowledge/validate.py
python3 knowledge_engineering/ke02_formula_knowledge/round2/validate_round2.py
```

Install jsonschema in an approved environment. The first command fails if absent; it does not silently skip. The fixed source is required for old validators. A full Python run was not possible in this session (container GitHub DNS unavailable). The prior scripts were not modified. JS readback validation checked 971 legacy records against the existing schema keywords, 1,300 new view rows, 6 negative tests, and 1,921 evidence span checks, with zero failures. This is not an official Python/jsonschema or upstream CI result; new Python loader still requires execution. See validation.json.

Next B04: check the eight witness issues against actual scans (do not reuse old image reading as new evidence); review the 58 versions in small batches, retaining group dose scope and preparation wording, resolving only source-supported details; use separate amendment files. Resolve the one unlinked reference only with evidence. Then extend the 50-name priority queue in batches of ten. All records remain research only; no dose conversion, treatment logic, clinical access, expert approval, identity merge, or cross-specialty modification.
