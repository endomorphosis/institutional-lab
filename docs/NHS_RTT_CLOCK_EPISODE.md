# NHS referral-to-treatment: a clock can restart before a slot exists

Run523 adds a dated observation model, not a new estimate of waiting
time. [Run522](OREGON_LOTTERY_ED.md) distinguishes actual use from
coverage; [Run471](NHS_RTT_AGE_BANDS.md) distinguishes a national
snapshot of incomplete pathways from eligibility for transfers. Here
the same referral-to-treatment history can receive different recorded
ages, even when appointment and treatment dates are held fixed. This is
a way to test reporting choices in jurisdiction comparisons without
equating a smaller recorded backlog with better service.

## Official rule scope

The historical [NHS England RTT guidance v5.0, February 2025](https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2025/02/Recording-and-reporting-RTT-waiting-times-guidance-v5.0-Feb25.pdf)
distinguishes these events in the cited sections:

- A missed first appointment after the original referral can nullify
  the reporting clock if the provider can demonstrate it clearly
  communicated the appointment. Only in that scoped case does the
  old period leave the numerator and denominator. An undocumented
  communication input does not establish that the patient was never
  told. A later missed appointment does not by itself stop the
  clock; qualified discharge is a separate branch (§4.4.1.3).
- In the modeled nullified case, the patient's contact to rebook, or
  the clinician's earlier decision to offer the first appointment again,
  starts a new reporting period (§3.4.5). In the provider-decision
  branch an unavailable slot does not delay the clock start; actual
  slot booking is a separate event. The model accepts one explicit
  restart trigger and does not backdate the clock.
- Provider- or patient-initiated cancellation or rearrangement alone
  does not stop the clock (§4.4.2). This implementation does not
  infer discharge, patient preference, or active monitoring from it.
  The modeled attended first appointment is non-definitive;
  treatment stops that clock only when first definitive treatment
  starts. Other allowed treatments and non-treatment stops are not
  implemented.
- Part 2 is the incomplete-pathway stock at the end of the reporting
  month, not completed care or a census of unique patients (§10.1).
  In the fixture each referral has one same-condition path, and
  exactly 126 days counts as within 18 weeks (p. 46). Simulated
  observation days are stipulated, not NHS reporting month ends.

This is a fixed historical version, not a current-policy checker or
an implementation of all clinical and reporting rules. The replay
pins and checks the official PDF. No NHS patient or booking data is used.

## Model result: one clock moves, nobody gets treated earlier

A was referred on day 0 and misses the first booked appointment on day
130. The new-clinic-offer decision is made on day 135 with no slot
booked. B was referred on day 80 and is still waiting. For A, hold the
miss, contact/decision date, first attendance (165), and definitive
treatment (180) fixed; vary only whether clear communication of the
missed first slot is demonstrated. Two cases are enough to illustrate
different reporting numerators and denominators:

| Stipulated snapshot | Demonstrated first miss | Communication not demonstrated | Same cohort not yet treated |
| --- | --- | --- | ---: |
| Day 132, before restart | A absent from incomplete RTT; 1/1 within 18 weeks | A's day-0 clock active; 1/2 within 18 weeks | 2 |
| Day 140, no new slot for A | A's age is 5 days; 2/2 within 18 weeks | A's age is 140 days; 1/2 within 18 weeks | 2 |
| A receives first definitive treatment on day 180 | Completed treatment clock is 45 days | Completed treatment clock is 180 days | 1 |

A's time from initial referral to definitive treatment is **180 days
in both**. Day-165 attendance is not the day-180 treatment. The count of
initially referred identities not yet treated is a deliberately held
synthetic cohort measure, not a claim that everybody excluded from
the official denominator is medically waiting or unresolved.

The exact replay contains 34 traces across documented/undemonstrated
first misses, cancellations, triggers and held completion profiles.
A documented miss without a restart can stay out of the denominator
without treatment; no later treatment is fabricated. A waiting
restart can be measured with no available booking. For an empty
reporting denominator the toy share is undefined, not 100%. The
fixtures also preserve entry to the incomplete group when a clock
restarts. Nothing here changes capacity, treatment selection,
provider behavior or simulator defaults.

## Formal and reproducible scope

Lean verifies the age arithmetic, the inclusive threshold, and the
effect on the reported share of removing or resetting a single older
period, given fixed other counts. It does not verify the clinical facts,
prove that the event engine implements all NHS rules, or demonstrate
any regime effect. The Python event ledger is tested and replayed
separately. Do not equate shorter official clocks with improved
referral-to-treatment elapsed time or patient welfare without linked
attendance and definitive-treatment records.

```sh
python -m empirical.nhs_rtt_episode.replay --source-dir /path/to/original
NHS_RTT_EPISODE_SOURCE_DIR=/path/to/original python -m unittest discover -s empirical/tests -p test_nhs_rtt_episode.py -v
```

[Official PDF pin](../empirical/nhs_rtt_episode/sources.json) ·
[Frozen synthetic replay](../empirical/nhs_rtt_episode/report.json) ·
[Lean statements](../lean/NhsRttEpisode.lean).
