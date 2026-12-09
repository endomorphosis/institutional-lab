# The same bill passed, became law, and paid on different clocks

The [House cohort](HOUSE_DISCHARGE_COHORT.md) tracked H.R. 82 to
suspension passage, not through the discharge petition's own rule. This
audit follows that same 118th-Congress measure into the Social Security
Fairness Act ([Public Law 118-273][law]) and then to reported Social
Security Administration implementation. It does not assume that one step
caused the next, or that a public announcement is a bank receipt.

| Stage | Date or period | What the record supports |
| --- | --- | --- |
| First benefit month covered by the amendments | January 2024 | Section 4 applies to monthly benefits payable for months after December 2023. This is a month, not an individual eligibility or cash date. |
| House passage through suspension | November 12, 2024 | Roll 456, same H.R. 82 as petition 16; not passage through its own discharge rule. |
| Senate passage | December 20, 2024 | Legislative history in the enacted-law record. |
| Approval | January 5, 2025 | The law was approved 54 civil days after House passage. |
| Retroactive-payment launch announcement | February 25, 2025 | SSA announced that it was beginning to pay, 51 civil days after approval. No individual first payment is pinned. [Launch][launch] |
| Retroactive payments reported to people | March 4, 2025 | SSA reported 1,127,723 people paid more than $7.5 billion in total. The same release discusses the separate March monthly benefit paid in April. [Report][paid] |
| Agency dispatch milestone | July 7, 2025 | SSA reported completion of over 3.1 million payments, 183 civil days from approval. Its July 10 follow-up characterized them as sent and gave a $17 billion total. [Milestone][sent] · [Follow-up][followup] |

The follow-up said action on the records of about 2.8 million current
beneficiaries had been completed by July 7. It separately reported over
278,000 new claims and 92% processed as of the follow-up, and said some
applications might still be processing. The count of **people** in March
and the count of **payments** in July are different units without a
verified shared counting frame. They do not identify a March completion
share, number of individual July recipients, or a lag distribution. July
dispatch and action on records do not establish universal receipt,
spendability, current coverage, or the end of new claims.

## Evidence, model, and proof

- The [five exact source pins](../empirical/hr82_payment_delivery/sources.json)
  support an aggregate administrative report and the statute's month,
  beyond the separately audited House route. The date gaps are civil
  intervals between named records, not estimates of application, individual
  receipt, legal default, or a causal treatment effect.
- The [fixed observation](../empirical/hr82_payment_delivery/observed.json)
  and [replayed report](../empirical/hr82_payment_delivery/report.json)
  add a calibration constraint: distinguish legislative procedure,
  enactment, applicable period, dispatch, and eventual receipt.
  The [synthetic agenda assay](MATCHED_AGENDA_OVERRIDE.md) is not
  recalibrated from these single-case gaps.
- Lean 4 audits typed count comparability and arithmetic on the recorded
  relative day marks. It does not validate HTML, infer payment through a
  petition, or attest to payments in individual accounts. No regime
  ranking, welfare estimate, or simulated parameter result follows.

The source replay expects five local HTML filenames from the manifest
and checks bytes as well as identifying phrases. Current webpage drift
is rejected instead of silently changing the historical fixture.

```sh
python -m empirical.hr82_payment_delivery.replay /path/to/originals | cmp empirical/hr82_payment_delivery/report.json -
HR82_PAYMENT_DELIVERY_SOURCE_DIR=/path/to/originals python -m unittest discover -s empirical/tests -p test_hr82_payment_delivery.py -v
bash lean/check.sh
```

[law]: https://www.govinfo.gov/content/pkg/PLAW-118publ273/html/PLAW-118publ273.htm
[launch]: https://www.ssa.gov/news/en/press/releases/2025-02-25-a.html
[paid]: https://www.ssa.gov/news/en/press/releases/2025-03-04.html
[sent]: https://www.ssa.gov/news/en/press/releases/2025-07-07.html
[followup]: https://www.ssa.gov/blog/en/posts/2025-07-10.html
