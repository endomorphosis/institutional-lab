# A partial clawback is a balance, not one dated loss

The [restatement recovery pilot](RESTATEMENT_RECOVERY.md) distinguished
a quantified claim from collection. This companion adds a missing state:
a positive recovery with a known positive balance outstanding. It tracks
the measurement date separately from the filing date on which the
measurement becomes visible.

[Solésence's August 19 Form 10-Q](https://www.sec.gov/Archives/edgar/data/883107/000199937126018231/slsn-10q_063026.htm)
identifies August 17, 2026 as the restatement determination date. The
[FY2024 amendment](https://www.sec.gov/Archives/edgar/data/883107/000199937126025091/solesence-10ka_123124.htm)
and [FY2025 amendment](https://www.sec.gov/Archives/edgar/data/883107/000199937126025093/solesence-10ka_123125.htm),
both filed November 10, report the same October 9 snapshot:

| Reported amount in USD | Amount |
| --- | ---: |
| Gross subject to recovery | $252,785 |
| Recovered by the snapshot | $94,338 |
| Outstanding at the snapshot | $158,447 |

The October 9 measurement is 53 calendar days after the restatement
determination and 32 days before those filings. The
[November 16 proxy](https://www.sec.gov/Archives/edgar/data/883107/000199937126025533/slsn-def14a_121626.htm)
repeats it; it neither updates the measurement date nor adds recovery
proceeds. Summing the repeats would produce $283,014, more than the gross
claim. The $111,000 probable-recovery receivable reported by the
amendments is a different accounting quantity, not payment. No exact
transfer date or final collection total is documented in this fixture.

**Replay.** Publication cutoffs control which accessions are visible. At
November 9 there is no partial balance from these sources. At November
10 there is one balance supported by two accessions. At November 16 there
is still one balance, now supported by three. Equivalent amounts at the
same issuer, determination and measurement date only add provenance.
Conflicting amount triples are preserved separately and no point valuation
is emitted for that snapshot. Earliest refers to the pinned sources,
not a claim of first-ever disclosure.

**Conditional model sensitivity.** Assume, for illustration only, that
the reported $94,338 was realized in nonnegative tranches between the
restatement determination and the measurement date, at whole-day
offsets 0 to 53. Give each tranche synthetic weight `(1000 - offset)/1000`.
Then the weighted reported recovery lies between exactly $89,338.086
and $94,338, attainable at the last and first dates respectively. The
outstanding balance is not assigned any settlement date or added to
this value. The end of the interval is a balance snapshot; the start and
weights are assumptions, not inferred transfer times or a market
discount curve. No simulator parameters change.

**Formal and empirical limits.** Lean proves that a reconciled partial
balance has two positive parts strictly smaller than gross and that
nonnegative weighted tranches lie within the endpoint weights, with
attainable endpoints. The Python result and independent exact arithmetic
check the particular illustrative range. These proofs do not verify the
issuer's disclosures. This is a selected example, not a recovery
frequency, a causal estimate, or evidence for or against a political
regime.

```sh
python -m empirical.partial_recovery.assay
python -m empirical.partial_recovery.assay 2026-11-09
python -m unittest discover -s empirical/tests -p test_partial_recovery.py -v
```
