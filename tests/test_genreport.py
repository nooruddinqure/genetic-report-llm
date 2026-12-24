import json
from pathlib import Path

import pytest

from genreport import generate_report, recommend_genes, summarize_variants
from genreport.report import REPORT_SECTIONS

ROOT = Path(__file__).resolve().parents[1]
PATIENT = json.loads((ROOT / "examples" / "patient.json").read_text())
VARIANTS = json.loads((ROOT / "examples" / "variants.json").read_text())


class FakeLLM:
    def __init__(self, *answers):
        self.answers, self.prompts = list(answers), []

    def __call__(self, system, user):
        self.prompts.append(user)
        return self.answers.pop(0)


def test_variant_filter_and_counts():
    s = summarize_variants(VARIANTS)
    assert [v["gene"] for v in s["reportable"]] == ["CFTR", "CFTR", "SERPINA1"]
    assert (s["benign_count"], s["likely_benign_count"]) == (1, 1)


def test_class_is_used_when_score_is_missing():
    s = summarize_variants([{"gene": "BRCA1", "acmg_class": "Likely pathogenic"},
                            {"gene": "X", "acmg_class": "Benign"}])
    assert [v["gene"] for v in s["reportable"]] == ["BRCA1"] and s["benign_count"] == 1


def test_report_has_all_sections_and_only_reportable_variants_are_sent():
    full = {s: {} for s in REPORT_SECTIONS}
    llm = FakeLLM(json.dumps({"Pathophysiology": {}}), "```json\n" + json.dumps(full) + "\n```")
    assert generate_report(PATIENT, VARIANTS, llm=llm) == full
    assert "TTN" not in llm.prompts[0] and "missing sections" in llm.prompts[1]


def test_gene_recommendations():
    answer = [{"gene": "CFTR", "conditions": [{"condition": "Cystic fibrosis",
               "trigger_points": [{"type": "Lab", "value": "Sweat chloride 68 mmol/L"}]}]}]
    assert recommend_genes(PATIENT, llm=FakeLLM(json.dumps(answer))) == answer


def test_gives_up_on_bad_output():
    with pytest.raises(ValueError):
        recommend_genes(PATIENT, llm=FakeLLM("no", "no", "no"), retries=2)
