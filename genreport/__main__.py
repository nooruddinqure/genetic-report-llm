"""python -m genreport examples/patient.json examples/variants.json
   python -m genreport examples/patient.json --recommend"""
import argparse
import json

from .report import generate_report, recommend_genes


def main() -> None:
    p = argparse.ArgumentParser(description="Draft a genetic report or suggest genes to test.")
    p.add_argument("patient", help="patient JSON file")
    p.add_argument("variants", nargs="?", help="variants JSON file (for a report)")
    p.add_argument("--recommend", action="store_true", help="suggest genes to test instead")
    args = p.parse_args()

    patient = json.load(open(args.patient, encoding="utf-8"))
    if args.recommend:
        out = recommend_genes(patient)
    else:
        if not args.variants:
            p.error("give a variants file, or use --recommend")
        out = generate_report(patient, json.load(open(args.variants, encoding="utf-8")))
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
