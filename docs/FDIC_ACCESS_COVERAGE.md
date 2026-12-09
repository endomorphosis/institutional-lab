# A published access target is not a linked balance-by-deadline file

Fast access to insured funds is evidence of institutional continuity,
not something a model should erase because ultimate receivership
recoveries can be slow. The two mechanisms concern different balances.
Conversely, an achieved target does not supply linked beneficiary-level
clearance dates or a new numerical calibration of all protected balances.

## Documentary observations: same agency, different records

- The FDIC's [2009 Annual Report, printed p. 45](https://archive.fdic.gov/view/fdic/215/fdic_215_DS1.pdf#page=47)
  records 140 institutional failures and reports that insured funds were
  made available to all depositors within one business day. The report's
  [performance table, printed p. 60](https://archive.fdic.gov/view/fdic/215/fdic_215_DS1.pdf#page=62)
  separately marks both weekday targets achieved: one business day for
  Friday failures and two for other closing days. The table counts access
  through successor transfer or deposit payout. Keep both statements;
  the first is an affirmative agency summary, not an announcement alone.
- The [2025 Annual Performance Plan and 2024 report, printed p. 6](https://www.fdic.gov/strategic-plans/fdic-2025-performance-plan-and-2024-annual-performance-report.pdf#page=8)
  retains the weekday distinction and clarifies that the first-access
  targets apply to the extent electronic records suffice to confirm
  insurance coverage. The table marks the 2024 Friday target achieved and
  the other-day target not applicable because all 2024 failures were on
  Fridays. This is the plan's documented wording, not a reconstruction of
  earlier practice. Do not apply the 2025 clarification retroactively or
  assume accounts lacking sufficient records were late.
- At [1st Centennial's 2009 closing](https://archive.fdic.gov/view/fdic/3856/fdic_3856_DS1.pdf#page=1)
  the FDIC announced insured fund transfer to the successor; it excluded
  brokered deposits from the transaction and described payment of their
  insured amounts to brokers. The announcement does not verify each
  broker's pass-through or a customer's first spendable day. The
  [separate receivership curve](FDIC_DIVIDEND_DEADLINE.md) cannot be
  used as an insured depositor's distribution or as contrary evidence to
  the FDIC's broad insured-access report.

The cited pages do not give a linked count and amount of coverage that
could not be confirmed electronically, complete spendability dates, or
microdata on partial access. The 140 institutions are not 140 beneficiaries.
These are evidence about the administrative summary, timetable and
measurement scope, not a derived timeliness rate by person or dollar.

## Synthetic test: count and balance coverage can point opposite ways

Use 105 distinct fictional beneficiaries, each with a single disjoint
covered balance that eventually becomes fully spendable. At the same
day-1 cutoff, 100 balances of $100 are verified timely, one $10,000
balance is verified first spendable later, and four initially unknown
dates attach to $2,000, $3,000, $5,000 and $20,000. The cutoff here is
a modeled day and not a conversion of FDIC business-day targets.
A payment posting without verified first full access is not a late row.
Unknowns may be timely or late with no extra constraints.

The bounds use verified timely mass as the lower endpoint, and add
unknown mass for the upper endpoint. The same completion attains both
lower endpoints and another attains both upper endpoints:

| Measure | Denominator | Lower | Upper |
|---|---:|---:|---:|
| Beneficiaries with full access by cutoff | 105 | 100 (95.24%) | 104 (99.05%) |
| Covered balances associated with those beneficiaries | $50,000 | $10,000 (20%) | $40,000 (80%) |

If only the three smaller unknowns are timely, the result is 103
beneficiaries and $20,000. If only the largest unknown is timely,
the result is 101 and $30,000. Ranking by beneficiaries then
reverses ranking by balance even though both worlds match the same
known records and eventual balances. The report enumerates all 16
completions and retains the distinct joint pairs. Do not take a Cartesian
product of the two marginal intervals. The dollar statistic weights
people by covered balances; it isn't a measure of how much partially
spendable cash was available when partial releases are possible.

## Formal result and applicability

Lean bounds the timely mass of any completion for arbitrary natural
weights, shows the aligned extremes are attained, and checks the
stipulated example. It does not formalize insurance eligibility or prove
that a public target was either met or missed. In a jurisdictional exit
experiment, this suggests reporting how many residents can finance a
move and how much eligible balance those residents represent, without
using one to stand in for the other. It is not evidence that balance-
weighted readiness predicts migration, or a regime-performance verdict.
No default transition or liquidity rate is fitted from the agency reports.

## Replay

From the repository root:

```sh
python3 -m empirical.fdic_access_coverage.replay > /tmp/fdic-access.json
cmp /tmp/fdic-access.json empirical/fdic_access_coverage/report.json
python3 -m unittest empirical.tests.test_fdic_access_coverage
```

The documentary projection is pinned byte-for-byte, and
`sources.json` distinguishes the raw 2009 PDF from the 2025 plan
read via published indexed text (direct PDF fetch returned HTTP 403).
Set `FDIC_ACCESS_2009_PDF` to the archived PDF to repeat its optional
hash and text checks. Neither the file checks nor the synthetic oracle
verify beneficiary-level data.
