# DSA1608 • Knowledge Engineering and Data Science
JAANA NITHISH | 192324275 | SIMATS | Assignment 1 (CO1)

Read **Assignment_1.pdf** for the complete report or open Task_01.pdf through Task_08.pdf individually. Extract Prototype.zip for an offline copy of the implementation and recorded outputs.

## Reproduce the experiment
Use Python 3.11+ in a fresh virtual environment. From the folder containing engine.py run

```sh
python -m pip install -r requirements.txt
python build.py
python evaluate.py
python engine.py HTN confirmed eligible preferred
python engine.py C05 confirmed eligible preferred candidate:levothyroxine allergy:levothyroxine
```

The first script converts concepts.txt (condition, review item, optional alias and ICD-10-CM code) and drugs.txt to clinic.ttl and rules.json. The second tests cases.csv and rewrites queries.json, results.json and metrics.json. Timing varies by machine. predictions.txt records prior expectations. For backward chaining call infer(['HTN','confirmed','eligible','preferred'], goal='Review preferred plan for Essential hypertension') in engine.py. Use forward inference for a complete safety pass. Goal search alone cannot clear a treatment.

## Synthetic policy v1
P1. A suspected condition opens its linked evidence review. Review items are illustrative prompts, never automatic test orders.
P2. Confirmed status creates a review fact. Only an independently screened eligible plan with explicit preference enters the preference list. The caller supplies eligibility and formulary clearance.
P3. A complex flag requests specialist review for a known condition.
P4. A proposed ingredient matching a recorded allergy blocks preferred plans. A missing match does not establish safety.
Unmatched cases go to manual review. Use exact case-sensitive tokens. This simulator cannot diagnose, prescribe or process real patient data. No clinical validation or professional interviews were performed.

## References
Course CO1 assignment brief (scope). Manually authored synthetic data. ICD-10-CM terminology reference https://icd10cmtool.cdc.gov/ (educational mappings, not a coding service). NICE NG136 §1.2.3 https://www.nice.org.uk/guidance/ng136 and CG183 §1.2.6 https://www.nice.org.uk/guidance/cg183 informed two examples only. RDFLib https://rdflib.readthedocs.io/ and OWL-RL https://owl-rl.readthedocs.io/ implement graph access and entailment. Reports produced with ReportLab and PyMuPDF.
