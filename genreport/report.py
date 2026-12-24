"""Draft a genetic consultation report, and suggest genes to test, from clinical data with an LLM."""
from __future__ import annotations

import json
import re

from .variants import summarize_variants

REPORT_SECTIONS = [
    "Genetic Insights and Variant Analysis",
    "Pathophysiology",
    "Clinical Correlation",
    "Management Recommendations",
    "Prognosis and Follow-Up",
    "Notes and Additional Comments",
]

REPORT_SYSTEM = """You draft genetic consultation reports for a clinician to review.
Return ONLY a JSON object with exactly these top-level keys:
{sections}

- "Genetic Insights and Variant Analysis": inheritance, risk to offspring, a summary by pathogenicity
  (pathogenic, likely pathogenic, uncertain significance), and recommendations for family members.
- "Pathophysiology": for each reported gene, how the variant can cause disease.
- "Clinical Correlation": the patient's findings that match each gene, findings that remain unexplained,
  and suggested further tests.
- "Management Recommendations": grouped by specialty or need (genetic counselling, the patient's
  existing conditions, lifestyle).
- "Prognosis and Follow-Up": prognosis and a follow-up plan by specialty.
- "Notes and Additional Comments": anything the clinician should know.

Use only the data given. Do not invent results, diagnoses or medications."""

GENES_SYSTEM = """You suggest genetic tests from a patient's clinical data, for a clinician to review.
Return ONLY a JSON array. Each item:
{"gene": str, "conditions": [{"condition": str, "trigger_points": [{"type": "ICD code" | "Medication" | "Lab" | "Vital" | "Problem", "value": str}]}]}

- Use only abnormal or clearly relevant findings as trigger points.
- Merge items for the same gene.
- Return [] if nothing in the data points to a genetic cause."""


def _parse(reply: str):
    block = re.search(r"```(?:json)?\s*(.*?)```", reply, re.S | re.I)
    return json.loads(block.group(1) if block else reply)


def _ask(llm, system: str, user: str, check, retries: int):
    last = None
    for _ in range(retries + 1):
        reply = llm(system, user)
        try:
            data = _parse(reply)
            check(data)
            return data
        except (ValueError, KeyError, TypeError) as exc:
            last = exc
            user += f"\n\nYour previous answer was not valid ({exc}). Return valid JSON only."
    raise ValueError(f"No valid answer after {retries + 1} tries: {last}")


def _default_llm(llm):
    if llm is None:
        from .llm import OpenAIChat
        llm = OpenAIChat()
    return llm


def generate_report(patient: dict, variants: list[dict], llm=None, retries: int = 2,
                    min_acmg_score: float = 3) -> dict:
    variant_summary = summarize_variants(variants, min_acmg_score)

    def check(data):
        missing = [s for s in REPORT_SECTIONS if s not in data]
        if missing:
            raise KeyError(f"missing sections: {missing}")

    user = (f"Patient data:\n{json.dumps(patient, indent=2, default=str)}\n\n"
            f"Variants:\n{json.dumps(variant_summary, indent=2, default=str)}")
    system = REPORT_SYSTEM.format(sections="\n".join(f'- "{s}"' for s in REPORT_SECTIONS))
    return _ask(_default_llm(llm), system, user, check, retries)


def recommend_genes(patient: dict, llm=None, retries: int = 2) -> list[dict]:
    def check(data):
        if not isinstance(data, list) or any("gene" not in g for g in data):
            raise TypeError("expected a list of objects with a 'gene' field")

    user = f"Patient data:\n{json.dumps(patient, indent=2, default=str)}"
    return _ask(_default_llm(llm), GENES_SYSTEM, user, check, retries)
