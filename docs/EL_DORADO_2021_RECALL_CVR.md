# Same election, different overlap: El Dorado and San Francisco

The [2021 California recall ballot](https://www.sos.ca.gov/elections/prior-elections/statewide-election-results/2021-ca-gov-recall/newsom-recall-faqs)
allowed a No on removal and a vote for a potential successor on the same
ballot. The [San Francisco benchmark](SF2021_RECALL_CVR.md) found that most
valid replacement ballots also voted No. Can a calibrated model carry
that citywide share to another county under the same rules?

## Observed in El Dorado

From the [county elections archive](https://www.eldoradocounty.ca.gov/County-Government/Elections/Election-Results),
the published CSV has 98,558 counted rows. Both questions are on each
row. The export has one uniquely keyed row per ballot, including 2,279
rows flagged Modified; it does not contain paired original snapshots.
The counted flags reproduce turnout, Yes and No, and all 53 named totals
in the [official county final report](https://www.eldoradocounty.ca.gov/files/assets/county/v/1/documents/government/elections/results/2021/gubernatorial-recall/electionsummaryreportrpt_final.pdf).
Its 67 write-ins sum the qualified named choices, not the generic CSV
write-in column, which is zero. An independent replay checked the named
totals against the [state supplement](https://elections.cdn.sos.ca.gov/sov/2021-recall/ssov/recall-candidate-summary-by-county.pdf)
as well.

| Recall choice | Valid replacement | No valid replacement | Total |
| --- | ---: | ---: | ---: |
| Yes | 57,736 | 657 | 58,393 |
| No | 12,795 | 27,112 | 39,907 |
| No valid recall choice | 218 | 40 | 258 |
| Total | 70,749 | 27,809 | 98,558 |

Unlike San Francisco's export, El Dorado's binary counted-choice columns
do not identify undervote versus overvote jointly. The official report
splits the 258 invalid recall choices into 254 under and 4 over, and the
27,809 invalid replacement choices into 27,736 under and 73 over. The
CSV reconciles the combined totals; it does not recover the finer joint
cells. The common comparison therefore uses valid choices only and
keeps both invalid categories in the turnout envelope.

## Transfer check: specify the denominator

| Conditional share | San Francisco observed | El Dorado observed | El Dorado sharp margin-only interval |
| --- | ---: | ---: | ---: |
| No among valid replacement ballots | 64.38% | 18.09% | 17.10%–56.41% |
| Valid replacement among No ballots | 27.59% | 32.06% | 30.32%–100.00% |

For the first share, El Dorado's highest possible overlap is all 39,907
No ballots. Even that ceiling is below San Francisco's **61.49% floor**,
before either county's record pairs are opened. The margins alone thus
force the ordering by at least 5.08 percentage points, but do not alone
force an El Dorado minority. The linked records place it at 18.09%, an
observed 46.29-point gap. For the reverse conditional share, transferring
San Francisco's observed rate fails the El Dorado **floor** rather than
its ceiling. Distinguish the two rates: a county with fewer No ballots
among replacements can still have more replacement choices per No ballot.

The two candidate checks do *not* reverse: a majority of Paffrath's voters
also voted No in both counties (El Dorado 2,905/3,368, 86.25%; San Francisco
24,702/26,434, 93.45%). A minority of Elder's voters did so in both
(135/37,507, 0.36%; 567/26,285, 2.16%). Neither check implies that the
candidate-specific rates transport numerically or describes all candidates.

## Claim boundary

- **Formal:** Lean proves a conditional cross-multiplied separation of
  feasible intervals and checks the supplied counts, not ballots or Python.
  The intervals are exact pairwise feasibility bounds, not sampling intervals.
- **Empirical:** These are descriptive results for two counties in one
  election. They do not identify voter motives, rule effects, geography-
  caused differences, or a regime effect. The county was selected as a
  same-election comparison, not sampled for population inference.
- **Model:** This rules out a fixed transferred overlap rate for these two
  county envelopes. It is a check a future joint-choice module should
  respect, not a simulator run, fitted parameter, or change to defaults.

## Reproduce

Use the [source manifest](../empirical/eldorado2021_recall_cvr/sources.json).
Its SHA-256 values pin acquired bytes; they are not county-published digests.
The replay uses Python and Poppler's `pdftotext` and emits only countywide
aggregates. Do not commit the raw CSV, its keys, or smaller geographic cuts.

```sh
python3 -m empirical.eldorado2021_recall_cvr.benchmark --source-dir /path/to/official/files > /tmp/ed2021.json
cmp /tmp/ed2021.json empirical/eldorado2021_recall_cvr/report.json
python3 -m unittest discover -s empirical/tests -p test_eldorado2021_recall_cvr.py
```
