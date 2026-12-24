"""Keep the variants worth reporting; count the benign ones."""
REPORTABLE_CLASSES = {"pathogenic", "likely pathogenic", "uncertain significance", "vus"}


def summarize_variants(variants: list[dict], min_acmg_score: float = 3) -> dict:
    """Each variant: {"gene", "variant", "acmg_class", "acmg_score" (optional), "inheritance"}.

    A variant is reportable if its ACMG score is at least `min_acmg_score`, or, when there is
    no score, if its class is pathogenic, likely pathogenic or uncertain significance.
    """
    reportable, benign, likely_benign = [], 0, 0
    for v in variants:
        cls = str(v.get("acmg_class", "")).strip().lower()
        score = v.get("acmg_score")
        keep = float(score) >= min_acmg_score if score is not None else cls in REPORTABLE_CLASSES
        if keep:
            reportable.append(v)
        elif cls == "benign":
            benign += 1
        elif cls == "likely benign":
            likely_benign += 1
    return {"reportable": reportable, "benign_count": benign, "likely_benign_count": likely_benign}
