# Can an incomplete correction change the published rate?

The original query returned a pooled rate in five cases with incomplete keys. [The revised query](audit.sql) withholds all five and preserves the North result. This is a reporting safeguard on fictional data. It says nothing about clinical quality.

![Incorrect pooled reports fell from 5 of 10 to zero on the same synthetic cases.](finding.svg)

**Reproducible experiment.** Compare the [original SQL](baseline.sql) and revised query on ten independent additions to the same fictional fixture. Require the exact numerator, denominator, rounded percentage and status to match the hand-written expectation, and check North remains unchanged. The suite has three available and seven withheld outcomes.

**Measured failures.** A null revision disappears when compared with the maximum revision. An unversioned South correction left 20/160 visible. An unknown period instead inflated the total to 28/200. The original query incorrectly released 5/7 blocked reports and suppressed 0/3 valid ones. The revision reduces both to zero in these fixtures.

**Architectural decision.** Keep unknown revisions visible to validation. Block affected and pooled totals before returning counts. A downstream reporting tool must respect WITHHELD and route the submission to its owner for correction. No human review was performed. This assumes typed inputs, a reserved total label and mutually exclusive cohorts. Names containing only spaces fail the check. Other whitespace and source authentication need upstream controls.

**Next experiment.** Replay independent corrections across multiple periods in shuffled order. Require exact agreement with a separate reference ledger, including which wards remain visible.

## Reproduce locally

From the repository root with Python 3.12, run the following offline checks. The new study uses only the standard library.

```sh
python3 -B evidence.py
python3 -B -m unittest -v test_evidence
python3 -B figure.py > reproduced.svg
cmp reproduced.svg finding.svg
```

[Source code](evidence.py) · [Saved results](evidence.json) · [Chart generator](figure.py) · [Tests](test_evidence.py)

**Deployment evidence.** Local in-memory SQLite replay. The regression suite uses deterministic graders to compare regenerated outputs with the recorded results and chart. A failed comparison requires investigation before replacing either artifact. This AI-assisted follow-up tests the published example. It involves no live patient system, model judge or clinical deployment.
