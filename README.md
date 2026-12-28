# Auditing a readmission rate after a cohort correction

North reports 12 readmissions. South reports eight. South has the higher rate because its latest submission corrects the eligible count from 100 to 40. A duplicate copy of that correction must not double the cohort.

<img src="ward.jpg" width="390" alt="Empty patient room at the NIH Clinical Research Center">

[Patient room with hospital bed](https://commons.wikimedia.org/wiki/File:Patient_room_with_hospital_bed.jpg) by Diane A. Reid, National Cancer Institute, public domain. The audit uses fictional counts unrelated to the photograph.

![North 10 percent, South 20 percent, combined 12.5 percent](preview.png)

## Can an incomplete correction change the published rate?

The original query returned a pooled rate in five cases with incomplete keys. [The revised query](audit.sql) withholds all five and preserves the North result. This is a reporting safeguard on fictional data. It says nothing about clinical quality.

[![Incorrect pooled reports fell from 5 of 10 to zero on the same synthetic cases.](finding.svg)](RESEARCH.md)

[Source code](evidence.py) · [Results](evidence.json) · [Regression tests](test_evidence.py) · [Reproduce the experiment](RESEARCH.md)

## My engineering decisions

- **Design** — I designed a check for when a corrected ward count should block a combined readmission rate.
- **Implementation** — I implemented [revision and duplicate checks in SQL](audit.sql) and tested the numerator, denominator and reporting status together.
- **AI assistance** — I used AI to help implement the audit on fictional cohorts.
- **What failed** — The original query published five of seven reports it should have withheld. The [revised query](RESEARCH.md) withheld all seven and kept all three valid reports.
- **Before production** — I’d reconcile cohort membership across wards and have the reporting owner sign off on corrected totals before publication.

## Reproduce the result

Paste [audit.sql](audit.sql) into an approved Snowsight worksheet. This single SELECT uses fictional counts and creates no objects. Warehouse compute may incur charges. For a local check with Python 3.10+ and SQLite, run

    python3 test_audit.py
    python3 -m unittest -v

| Cohort | Readmissions | Eligible | Rate |
| --- | ---: | ---: | ---: |
| North | 12 | 120 | 10% |
| South | 8 | 40 | 20% |
| West | 0 | 0 | Undefined |
| All wards | 20 | 160 | 12.5% |

The simple mean of the two available percentages is 15%. Pooling the actual counts gives 12.5%. West has no denominator. Showing zero would imply an observed rate.

## Break the example

Add `UNION ALL SELECT 'South', 1, 2, 40, 9` at the end of the submissions CTE. Two different payloads now claim the latest revision. South and the pooled result become WITHHELD. North remains available. Add a third revision with 80 eligible and eight readmitted to resolve the conflict. The pooled rate changes to 10%.

The [tests](test_audit.py) exercise repeated deliveries, stale revisions, conflicting latest counts, missing values and impossible totals. A downstream reporting agent should quote numerator, denominator and status together and withhold unavailable rates.

## Assumptions and origin

The audit blocks missing ward, period and revision keys. It assumes integer periods and revisions for populated keys, and mutually exclusive 30-day follow-up cohorts. The fixture contains no patient identifiers or real outcomes. It cannot establish eligibility, risk adjustment or quality of care. This is an aggregate data engineering exercise, unsuitable for clinical decisions.

I extended my earlier synthetic cohort example after reviewing the [Snowflake Labs clinical quality accelerator](https://github.com/Snowflake-Labs/sf-hcls-solutions/tree/main/solutions/clinical-quality-agent). This independent, AI-assisted implementation focuses on denominator corrections. It does not include the accelerator code or require Cortex.
