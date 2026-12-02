#!/usr/bin/env python3
"""Validate the scan index against local Git files. Optional Pillow verifies decoding."""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "research/scan_images"
ALLOWED = {"public_domain_commons", "public_domain_institution_terms", "licensed"}
STATUSES = {"archived", "awaiting_source_bytes", "rights_unresolved"}


def sha256(blob):
    return hashlib.sha256(blob).hexdigest()


def verify_file(path, digest, directory, size, decoder, checked):
    relative = Path(path)
    local = ROOT / relative
    expected = ARCHIVE / directory
    if relative.is_absolute() or not local.resolve().is_relative_to(expected):
        raise ValueError(f"Unexpected image path: {path}")
    signature = (digest, size)
    if local in checked:
        if checked[local] != signature:
            raise ValueError(f"Inconsistent metadata for shared image: {path}")
        return
    blob = local.read_bytes()
    if sha256(blob) != digest or not blob.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")):
        raise ValueError(f"Image hash or signature mismatch: {path}")
    if decoder:
        with decoder.open(local) as image:
            image.load()
            if image.size != size:
                raise ValueError(f"Image dimensions mismatch: {path}")
    checked[local] = signature


def validate(decode):
    decoder = None
    if decode:
        from PIL import Image
        decoder = Image
    with (ROOT / "research/samples/manifest_160_v1.csv").open(encoding="utf-8", newline="") as source:
        fixed = {row["case_id"] for row in csv.DictReader(source)}
    rows = [json.loads(line) for line in (ARCHIVE / "manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    checked = {}
    cases = defaultdict(list)
    pages = {}
    reverse_pages = {}
    for row in rows:
        case = row["case_id"]
        if case not in fixed or row["work_id"] != case.split("-")[1]:
            raise ValueError(f"Unknown case or work: {case}")
        key = (case, row["witness_id"], row["source_part"])
        cases[key].append(row)
        parsed_source = urlparse(row["source_url"])
        if not parsed_source.netloc or parsed_source.scheme not in {"http", "https"}:
            raise ValueError(f"Missing source URL: {key}")
        if row.get("existing_review_commit"):
            if not row.get("existing_review_repository") or len(row["existing_review_commit"]) != 40:
                raise ValueError(f"Unpinned external review: {key}")
        elif not (ROOT / row["existing_review_ref"]).is_file():
            raise ValueError(f"Missing review: {key}")
        if row["image_status"] not in STATUSES:
            raise ValueError(f"Invalid image status: {key}")
        image_fields = ("image_path", "image_sha256", "image_width", "image_height")
        crop_fields = ("crop_path", "crop_bbox", "crop_sha256")
        if row["image_status"] != "archived":
            if any(row[field] is not None for field in image_fields + crop_fields) or not row["status_reason"]:
                raise ValueError(f"Unresolved image fields: {key}")
            continue
        if row["rights_status"] not in ALLOWED or not row["rights_url"]:
            raise ValueError(f"Missing reuse basis: {key}")
        if not row.get("attribution") or not row.get("page_identity_verification"):
            raise ValueError(f"Missing attribution or page verification: {key}")
        path, digest, width, height = (row[field] for field in image_fields)
        if not isinstance(width, int) or not isinstance(height, int) or min(width, height) <= 0:
            raise ValueError(f"Invalid dimensions: {key}")
        page = (row["work_id"], row["witness_id"], row["source_part"], row["source_page"])
        if pages.setdefault(page, path) != path or reverse_pages.setdefault(path, page) != page:
            raise ValueError(f"Non-unique page mapping: {page}")
        verify_file(path, digest, "pages", (width, height), decoder, checked)
        if row["crop_path"]:
            x, y, crop_width, crop_height = row["crop_bbox"]
            if min(x, y) < 0 or min(crop_width, crop_height) <= 0 or x + crop_width > width or y + crop_height > height:
                raise ValueError(f"Crop outside full page: {key}")
            if case not in Path(row["crop_path"]).parts:
                raise ValueError(f"Crop path is not keyed by case: {key}")
            verify_file(row["crop_path"], row["crop_sha256"], "crops", (crop_width, crop_height), decoder, checked)
        elif any(row[field] is not None for field in crop_fields):
            raise ValueError(f"Incomplete crop fields: {key}")

    complete = set()
    for key, group in cases.items():
        ordered = sorted(group, key=lambda row: row["reading_order"])
        if [r["reading_order"] for r in ordered] != list(range(1, len(group) + 1)):
            raise ValueError(f"Nonconsecutive reading order: {key}")
        if any(r["page_count_for_case"] != len(group) for r in group):
            raise ValueError(f"Missing case pages: {key}")
        page_numbers = [r["source_page"] for r in ordered]
        if page_numbers != sorted(set(page_numbers)):
            raise ValueError(f"Repeated or unordered source pages: {key}")
        if all(r["image_status"] == "archived" for r in group):
            complete.add(key[0])
    stored = {path for directory in ("pages", "crops") for path in (ARCHIVE / directory).rglob("*") if path.is_file()}
    if stored != checked.keys():
        raise ValueError(f"Unindexed images: {sorted(stored - checked.keys())}")
    print(f"{len(rows)} rows, {len(complete)} complete cases, {len(pages)} full-page images, {len(checked) - len(pages)} crops")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decode", action="store_true", help="also decode pixels and compare dimensions (requires Pillow)")
    validate(parser.parse_args().decode)
