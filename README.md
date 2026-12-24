# Genetic Report LLM

Draft a **genetic consultation report** from a patient's clinical data and their sequencing variants, and suggest **which genes to test**. Works with any lab or EHR: the input is plain JSON.

```bash
python -m genreport examples/patient.json examples/variants.json     # draft a report
python -m genreport examples/patient.json --recommend                # suggest genes to test
```

## How it works

1. **Filter the variants.** Keep those with an ACMG score of 3 or more (or, without a score, those classed pathogenic, likely pathogenic or uncertain significance). Benign and likely benign variants are only counted, so the report stays focused.
2. **Draft the report.** The LLM gets the patient data and the kept variants, and fills six sections: variant analysis and inheritance, pathophysiology, clinical correlation, management, follow-up, and notes.
3. **Check the output.** It must be valid JSON with every section. If not, it is sent back with the problem (up to 3 tries).

**Gene suggestions** use the same patient data. Each suggested gene lists the condition and the findings that point to it (ICD codes, medications, labs, vitals).

## Input

`patient.json`: any clinical fields you have (problems, diagnoses with ICD-10, medications, vitals, labs).
`variants.json`: a list of `{"gene", "variant", "acmg_class", "acmg_score", "inheritance"}`.

See `examples/` for a full synthetic case.

## In Python

```python
from genreport import generate_report, recommend_genes

report = generate_report(patient, variants)
genes = recommend_genes(patient)
```

**Any LLM.** The default uses the OpenAI API. Set `OPENAI_BASE_URL` to use a local model (vLLM, Ollama, LM Studio), or pass your own function: `generate_report(patient, variants, llm=lambda system, user: ...)`.

## Try it

```bash
pip install -r requirements.txt
export OPENAI_API_KEY=...                 # Windows: set OPENAI_API_KEY=...
python -m genreport examples/patient.json examples/variants.json
pytest -q                                 # tests use a fake LLM, no key needed
```

**Important:** the output is a draft for a qualified clinician or genetic counsellor to review. It is not medical advice. Send only de-identified data to a hosted LLM.
