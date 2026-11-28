# Restatement recovery: what was disclosed, and when?

[The Wells Fargo event-clock pilot](CLAIM_EVENT_CLOCKS.md) records known
compensation actions. That selection cannot tell us how often covered
compensation survives review. Before fitting a loss process, an evidence
ledger must represent review pending, explicit no recovery required,
positive excess without documented collection, and reported recovery
without converting any of the first three into another.

This separate pilot manually codes four purposively selected disclosures
under Item 402(w). A case is keyed by SEC CIK and restatement determination
date in this fixture. The filing date controls public visibility; a
retrospective as-of date does not. A case is an issuer event, not an
executive, award, legal entitlement, or sovereign ownership claim.

| Issuer and determination | Filing date | Most recent observation in this fixture | Excess | Reported recovered |
| --- | --- | --- | ---: | ---: |
| [N-able](https://www.sec.gov/Archives/edgar/data/1834488/000183448826000046/R28.htm), Aug 10, 2026 | Aug 10, 2026 | No recovery required | $0 | Not applicable |
| [BuzzFeed](https://www.sec.gov/Archives/edgar/data/1828972/000182897226000045/R2.htm), Dec 31, 2025 | Apr 23, 2026 | Review pending; no recovery expected | Unknown | Not documented |
| [TruBridge](https://www.sec.gov/Archives/edgar/data/1169445/000119312526194311/d12986d10ka.htm), Mar 17, 2025 | Apr 30, 2026 | Full recovery reported for this case | $162,621 | $162,621 |
| TruBridge, Mar 28, 2026 | Apr 30, 2026 | Excess quantified; collection not documented in its section | $28,988 | Not documented |

The TruBridge amendment covers both cases on one date. Its older-case
statement cannot establish collection for the newer case. The amendment
also explains that the newer-case excess amount had not been determined
as of Dec 31, 2025. This is a retrospective amount statement, not a public
pending observation on that date. Neither the filing date nor the excess
determination is a recovery date. A null recovered amount means no
affirmative amount in the fixture; the separate determination field
distinguishes no recovery required from uncertainty. The fixture omits
dates of cash transfer, and does not model partial recovery. A separate
[partial-recovery companion](PARTIAL_RECOVERY.md) tests a dated balance
with positive collection and positive outstanding amounts.

The assay filters by inclusive filing cutoff, then selects the last
observed row within each case. It rejects same-day duplicates for a single
case rather than choosing an arbitrary order. Silence adds no
observation. The [SEC staff's Q104.23](https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations/exchange-act-forms)
gives an example where unchanged no-recovery disclosure does not have to
be repeated under the stated circumstances. Results never assert the
last filed state still holds or exclude a different fuller record.

**Formal versus empirical.** Lean checks that a visible observation has
the requested case key and is no later than the filing cutoff, that adding
a different-case or future filing cannot change the visible list, and that
a reported full recovery has a matching positive excess in this evidence
type. The Python implementation's latest-row behavior and date offsets
are checked independently with SQLite. These checks do not verify the
filings' underlying claims. The four examples are not a cohort or a rate,
do not identify the size or timing of economic loss, and are not
evidence for or against neomonarchy. No simulation parameters change.

A next step is to define a sampling frame before looking at outcomes:
enumerate covered restatement reviews for a fixed issuer universe and
filing window, trace amendments and incorporated compensation
disclosures, and retain censored and explicit-zero cases. Audit how
coverage varies by filing route before fitting any transition weights.
The [fixed February filing frame](RESTATEMENT_FILING_FRAME.md) starts
that work by separating the filing count from the recovery denominator.

```sh
python -m empirical.restatement_recovery.assay
python -m unittest discover -s empirical/tests -p test_restatement_recovery.py -v
```
