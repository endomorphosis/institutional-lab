# Office, employment and compensation actions can have different clocks

[The claim-timing assay](CLAIM_LOSS_TIMING.md) showed why a model needs to
link losses to their timing. This is a small **primary-source coding
pilot**, not another pressure test with invented dates. It records four
combined compensation actions for two Wells Fargo executives during one
sales-practices investigation. The two executives and known actions
were selected for their disclosed chronology, not sampled from a
defined risk set. The coding unit is a reported action, not an executive,
person-year, grant, or dollar. Simulated institutions are unchanged.

| Executive and action | Decision | Documented implementation day or interval | Days from end of office | Days from end of employment |
| --- | --- | --- | ---: | ---: |
| John Stumpf: unvested awards forfeited | Sep 25, 2016 | Sep 27, 2016 | −15 | −15 |
| John Stumpf: previously distributed compensation recovered | Apr 7, 2017 | Apr 7–30, 2017 | 177–200 | 177–200 |
| Carrie Tolstedt: unvested awards forfeited | Sep 25, 2016 | Sep 27, 2016 | 58 | 0 |
| Carrie Tolstedt: outstanding options forfeited | Apr 7, 2017 | Apr 7–30, 2017 | 250–273 | 192–215 |

The [filed independent-directors report](https://www.sec.gov/Archives/edgar/data/72971/000119312517118654/d375947ddefa14a.htm)
supplies the decision and office chronology, including Tolstedt
leaving the Community Bank on July 31 and Stumpf resigning as CEO and
chairman on October 12. The [2017 proxy](https://www.sec.gov/Archives/edgar/data/72971/000119312517083591/d305364ddef14a.htm)
supplies the September 27 effective date for both unvested forfeitures.
It also records Tolstedt leaving the company September 27, when a
[separate agreement](https://www.sec.gov/Archives/edgar/data/72971/000119312516722259/d266244dex10a.htm)
restricted the ability to exercise outstanding options pending investigation.
That restriction is neither continued full exercisability nor the
recorded final forfeiture.

The [April-action 8-K](https://www.sec.gov/Archives/edgar/data/72971/000119312517119979/d376276d8k.htm)
records an April 7 decision, phrased prospectively. The
[2018 proxy, page 71](https://www.sec.gov/Archives/edgar/data/72971/000119312518082312/d522023ddef14a.htm)
describes both actions as carried out under its account of April 2017
actions. The [SEC's later Stumpf order](https://www.sec.gov/files/litigation/admin/2020/33-10887.pdf)
also places that recovery in April. The coding uses April as the reported implementation month
and clips the lower date to the authorizing decision. It does not
treat the April 7 valuation reference as a transfer date, infer how
recovery was executed, or assert that recovery occurred on a specific day.
These dates describe contractual or recovery actions, not necessarily
the date a claim lost economic or market value. Dollar figures use
different valuation bases and are deliberately not pooled.

**What breaks.** Setting every claim action to the day office ends
would misdate all four of these recorded actions. Using employment
instead would produce one same-day match, not four. Even for the same
executive and the same investigation, an unvested forfeiture took effect
before office ended while recovery of previously distributed
compensation was recorded much later. A model that moves all claim
changes when office changes cannot represent this evidence. This pilot
does not estimate how often such differences occur, what caused the
actions, or whether they deterred misconduct.

**Lean and replay.** Lean proves the signed clock-shift identity and
when the full nonempty date interval lies strictly before or after an
origin. It checks the shifted same-day and opposite-order examples.
Python parses the dated fixture; an independent SQLite test computes
every endpoint and ordering from the raw dates. The formal statements
do not prove the source coding. Future empirical work needs a defined
cohort including unchanged and unresolved awards. A separate
[restatement-recovery disclosure pilot](RESTATEMENT_RECOVERY.md) tests how
to preserve these distinctions before defining such a cohort. Dates of decision,
restriction, legal implementation, market repricing and observed
delivery should not silently substitute for each other. This corporate
episode is not evidence about any political regime.

```sh
python -m empirical.claim_event_clocks.assay
python -m unittest discover -s empirical/tests -p test_claim_event_clocks.py -v
```
