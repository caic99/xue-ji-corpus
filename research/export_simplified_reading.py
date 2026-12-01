#!/usr/bin/env python3
"""Export a derived, traceable simplified-Chinese reading draft from the corpus."""

import argparse
import hashlib
from functools import lru_cache
from importlib.metadata import version
import json
import re
from pathlib import Path

from reproduce_sample import CORPUS, books, load


OPENCC_VERSION = "1.4.2"
MARKER = re.compile(r"&KR[0-9A-Za-z]+;")
REVIEW_GLYPHS = re.compile(
    r"[\u3400-\u4dbf\uf900-\ufaff\ufe00-\ufe0f"
    r"\U00020000-\U000323af\U000e0100-\U000e01ef]"
)
CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]")
# These forms are recorded in the corpus's witness comparisons. Apply them
# only to reader text; the source or witness recording remains authoritative.
READER_VARIANTS = str.maketrans({
    "栢": "柏", "黒": "黑", "脇": "胁", "澁": "涩", "濇": "涩",
    "揺": "摇", "髪": "发", "渇": "渴", "痩": "瘦", "乗": "乘",
    "穂": "穗", "痺": "痹", "浄": "净", "効": "效",
})
# These suggestions would change an already standard simplified form into a
# legacy glyph. Keep genuine competing readings (e.g. 著 / 着) in the queue.
LEGACY_SUGGESTIONS = {"研": "硏", "慎": "愼", "概": "槪", "翻": "飜",
                      "叙": "敍", "郎": "郞", "萌": "萠", "瓶": "甁"}


def convert_reading(text, convert):
    """Keep unresolved source identifiers intact even if a converter changes ASCII."""
    parts = re.split(r"(&KR[0-9A-Za-z]+;)", text)
    return "".join(
        part if MARKER.fullmatch(part) else convert(part.translate(READER_VARIANTS))
        for part in parts
    )


def build(scope, convert, suggest_variant):
    data = CORPUS.read_bytes()
    corpus = books(data.decode("utf-8"))
    titles = {book["meta"]["work_id"]: book["meta"]["work_title"] for book in corpus}
    section_title = "全部来源正文" if scope == "source" else "全部医案正文"
    lines = [
        f"# 薛己八书简体阅读稿 · {section_title}",
        "",
        "工作稿由冻结转录生成，逐字人工复核待完成。医案与方药为历史文献。",
        "条目 ID 可回查原文。〔缺字待辨：…〕保留缺字编号；〔来源待核〕沿用仓库标记。",
    ]
    audit = {
        "scope": scope, "source_sha256": hashlib.sha256(data).hexdigest(),
        "engine": f"OpenCC {OPENCC_VERSION} t2s",
        "review_status": "machine_draft_requires_contextual_review",
        "records": 0, "changed_records": 0, "source_needs_review": [],
        "unresolved_source_markers": [], "rare_or_variant_glyph_candidates": [],
        "regional_mapping_candidates": [],
    }

    if scope == "cases":
        _, cases = load()
        records = (
            (c["work_ref"], c["case_id"], c["body"],
             c["md"].get("retrieval_status") == "needs_review", c["segments"])
            for c in cases
        )
    else:
        records = (
            (book["meta"]["work_id"], row["meta"]["source_id"], row["body"],
             row["meta"].get("retrieval_status") == "needs_review", None)
            for book in corpus for row in book["rows"]
        )
    current_work = None
    for work, record_id, original, pending, spans in records:
        if work != current_work:
            lines += ["", f"## {convert_reading(titles[work], convert)}"]
            current_work = work
        reading = convert_reading(original, convert)
        audit["records"] += 1
        audit["changed_records"] += reading != original
        if pending:
            audit["source_needs_review"].append(record_id)
        reference = {"record_id": record_id}
        if spans is not None:
            reference["source_spans"] = spans
        for match in MARKER.finditer(original):
            audit["unresolved_source_markers"].append({
                **reference, "marker": match.group(), "original_record_offset": match.start(),
            })
        for match in REVIEW_GLYPHS.finditer(reading):
            audit["rare_or_variant_glyph_candidates"].append({
                **reference, "glyph": match.group(), "draft_offset": match.start(),
            })
        for match in CJK.finditer(reading):
            suggestions = suggest_variant(match.group())
            if suggestions:
                audit["regional_mapping_candidates"].append({
                    **reference, "glyph": match.group(), "draft_offset": match.start(),
                    "suggestions": suggestions,
                })
        display = MARKER.sub(lambda match: f"〔缺字待辨：{match.group()[1:-1]}〕", reading)
        lines += ["", f"### {record_id}" + ("〔来源待核〕" if pending else ""), "", display]
    expected = 5361 if scope == "source" else 1532
    if audit["records"] != expected:
        raise ValueError(f"Expected {expected} records, found {audit['records']}")
    return "\n".join(lines) + "\n", audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", choices=("cases", "source"), default="cases")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    paths = {args.output.resolve(), args.audit.resolve(), CORPUS.resolve()}
    if len(paths) != 3:
        parser.error("Output, audit and frozen source must be different files")
    from opencc import OpenCC

    actual = version("opencc")
    if actual != OPENCC_VERSION:
        parser.error(f"Install opencc=={OPENCC_VERSION}; found {actual}")
    t2s = OpenCC("t2s.json")
    tw2s = OpenCC("tw2s.json")
    jp2t = OpenCC("jp2t.json")

    @lru_cache(maxsize=None)
    def suggest_variant(glyph):
        choices = {tw2s.convert(glyph), t2s.convert(jp2t.convert(glyph))}
        return sorted(choices - {glyph, LEGACY_SUGGESTIONS.get(glyph)})

    markdown, audit = build(args.scope, t2s.convert, suggest_variant)
    args.output.write_text(markdown, encoding="utf-8")
    args.audit.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "records": audit["records"], "changed_records": audit["changed_records"],
        "source_needs_review": len(audit["source_needs_review"]),
        "unresolved_source_markers": len(audit["unresolved_source_markers"]),
        "rare_or_variant_glyph_candidates": len(audit["rare_or_variant_glyph_candidates"]),
        "regional_mapping_candidates": len(audit["regional_mapping_candidates"]),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
