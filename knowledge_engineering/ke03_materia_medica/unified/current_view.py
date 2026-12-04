"""Current KE03 v0.4.2 research bundle, composing immutable baseline and reviewed sidecars.
No default retrieval, clinical use, automatic drug identity or formulation recommendation.
"""
import argparse
import json
from pathlib import Path
from collections import Counter
from literal_view import LiteralResearchView, validate as validate_literals
from loader import ROOT, git_blob, read_json, validate as validate_base

class CurrentResearchView(LiteralResearchView):
    def __init__(self, *, research_only=False):
        super().__init__(research_only=research_only)
        acq=self.acquisition_status()
        chp=acq["pharmacopoeia"]["definition_evidence"]
        hist=acq["historical_visual_evidence"]
        for e in (chp,hist):
            f=(ROOT/e["file"]).resolve()
            if not f.is_relative_to(ROOT) or git_blob(f)!=e["blob"]:
                raise ValueError("unverified evidence sidecar")
        self.chp=read_json(ROOT/chp["file"])
        self.historical=read_json(ROOT/hist["file"])
        for d in (self.chp,self.historical):
            if d["policy"]["clinical_use"] is not False or d["policy"]["default_reasoning"] is not False:
                raise ValueError("invalid evidence policy")

    def get(self, concept_id):
        r=super().get(concept_id)
        fids={x["id"] for x in r["qualified_forms"]}
        r["legacy_ke02_crosswalk_candidates"]=r.pop("ke02_crosswalk_candidates")
        r["current_ke02_crosswalk_candidates"]=[x for x in self.ke02_candidates()
            if concept_id in x["concept_candidates"] or fids.intersection(x["form_candidates"])]
        r["chp2025_definition_fact_candidates"]=[x for x in self.chp["records"] if x["concept_id"]==concept_id]
        r["historical_original_image_anchors"]=[x for x in self.historical["records"]
            if concept_id in x["concept_refs"] or fids.intersection(x["form_refs"])]
        r["current_literal_candidate_count"]=sum(concept_id in x["concept_candidates"] or bool(fids.intersection(x["form_candidates"])) for x in self.rows)
        r["current_literal_scope"]=self.reindex["policy"]["scope"]
        return r

def validate(ke02_root):
    validate_base()
    validate_literals(ke02_root)
    v=CurrentResearchView(research_only=True)
    acq=v.acquisition_status()
    chp=v.chp
    hist=v.historical
    assert len(chp["records"])==7 and len(hist["records"])==4
    assert len({x["id"] for x in chp["records"]})==7
    assert len({x["url"] for x in chp["records"]})==7
    raw={x["name"]:x for x in chp["raw_extraction_report"]["entries"]}
    ids=set(v.cards)
    forms={x["id"] for x in v.docs["round3/candidate_batch01.json"]["forms"]}
    for x in chp["records"]:
        a=raw[x["modern_name"]]
        assert x["concept_id"] in ids and x["url"]==a["url"]
        assert a["status"]=="official_definition_factual_tokens_extracted"
        assert x["family_as_extracted"]==a["family_tokens"][0].removeprefix("本品为")
        assert x["part_tokens"]==a["part_tokens"] and x["processing_or_specification_tokens"]==a["qualifier_tokens"]
        assert x["scientific_name_as_printed"] is None and x["historical_identity"]=="unconfirmed"
        assert x["clinical_use"] is False and x["default_reasoning"] is False
        if x["modern_name"]=="南五味子":
            assert x["relation_to_historical_concept"]=="differential_comparator_only" and x["concept_id"]=="KE03-H-0042"
        else: assert x["relation_to_historical_concept"]=="exact_modern_name_only"
    assert len({x["concept_id"] for x in chp["records"]})==6
    assert hist["actual_readback"]["archive_sha256_matched"] is True
    assert hist["actual_readback"]["kyushu_jpegs_verified"]==13
    assert hist["actual_readback"]["nlc_pdf_sha256_matched"] is True
    assert hist["actual_readback"]["nlc_pdf_pages"]==33
    assert len({x["id"] for x in hist["records"]})==4
    assert len({x["page"] for x in hist["records"]})==2
    for x in hist["records"]:
        assert x["witness_id"]=="KE03-W-NLC12210-V1"
        assert x["source_sha256"]==hist["retrieval_report"]["nlc12210"]["sha256"]
        assert set(x["concept_refs"])<=ids and set(x["form_refs"])<=forms
        assert x["review"]=="model_visual_checked_original_pdf_render_pending_human_expert"
        assert x["page"] in (25,27) and x["anchor"] and x["columns_from_right"]
        assert x["clinical_use"] is False and x["default_reasoning"] is False and x["historical_identity"]=="unconfirmed"
    assert acq["verified_scan_spans"]==len(hist["records"])
    seen_chp=set();seen_hist=set();seen_ke02=set()
    for cid in ids:
        r=v.get(cid)
        assert r["clinical_use"] is False and r["default_reasoning"] is False
        seen_chp.update(x["id"] for x in r["chp2025_definition_fact_candidates"])
        seen_hist.update(x["id"] for x in r["historical_original_image_anchors"])
        seen_ke02.update(x["ke02_id"] for x in r["current_ke02_crosswalk_candidates"])
    assert len(seen_chp)==7 and len(seen_hist)==4 and len(seen_ke02)==287
    try:CurrentResearchView()
    except PermissionError:pass
    else:raise AssertionError("default retrieval admitted")
    print("PASS current research view: 47 cards, 8158 literal candidates, 307 KE02 rows, 7 CHP fact candidates, 4 original-image anchors")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--ke02-root",required=True,type=Path)
    validate(parser.parse_args().ke02_root)
