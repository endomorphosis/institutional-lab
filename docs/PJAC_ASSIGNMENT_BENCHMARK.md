# Randomized assignment to procedural review is not assignment to a filing

The [arrears benchmark](OCSS_ARREARS_REACH.md) separates case reach from payment amounts in national administrative data. This companion pins a different kind of evidence: [MDRC's randomized evaluation of Procedural Justice-Informed Alternatives to Contempt (PJAC), Table ES.1](https://www.mdrc.org/sites/default/files/PJAC_Impact_Report_Exec_Sum_2023.pdf#page=13). It gives a study-specific contrast for an assigned procedure, not an estimate of sanctions alone.

## Empirical evidence

Table ES.1 reports one-year results from six sites for 5,628 noncustodial parents enrolled from February 1, 2018 through April 30, 2019 (3,650 assigned to PJAC services and 1,978 to business as usual). This is the early-enrollment analysis, not the full demonstration. Agencies had determined at referral that participants could pay. That screening decision is not observation of the cash on hand at every deadline, nor a measure of willingness.

The comparison is assignment to enhanced case review and engagement with diversion from the usual contempt process versus business as usual. The reported differences are adjusted for baseline characteristics. Use the printed estimates, not a subtraction of rounded levels. For example, the displayed filing levels, 20.9% and 80.0%, differ by −59.1 percentage points, while the table reports **−59.0**. Similarly, subtracting displayed debt means gives +$61 rather than the reported +$60.

| Outcome | Reported difference | Published marginal 90% interval |
|---|---:|---:|
| Obligations paid, share (confirmatory) | −2.3 pp | [−3.7, −0.9] pp |
| Open-case months with any payment, share (confirmatory) | −0.8 pp | [−2.0, +0.4] pp |
| Civil contempt filing (confirmatory) | −59.0 pp | [−60.9, −57.2] pp |
| At least one payment over follow-up (secondary) | −2.2 pp | [−4.3, −0.1] pp |
| Total amount paid (secondary) | −$159 | [−$256, −$62] |
| Debt in the final follow-up month (secondary) | +$60 | [−$485, +$605] |

Fewer filings came with lower dollars paid and a lower share of obligations paid, not an increase in either. The interval for months with any payment crosses zero; that does not establish equivalence. The any-payment-in-period result reaches the study's reported 10% significance threshold. The six intervals are separate, not a joint confidence region or an estimate of outcome covariance.

### Measurement and implementation boundaries

The first row aggregates each parent's annual payments and obligations across cases, not payment by each monthly deadline. The study notes that a lump sum and a sequence of installments can therefore yield the same fraction. The denominator for the regularity outcome is the follow-up months in which the parent had an open case, not necessarily twelve; making some payment is not the same as paying on time or in full. For the obligation calculation, the evaluation used a $50 debt-order proxy for Arizona positive-debt months, enrollment and adjacent-month information for California gaps, and a $65 proxy in Virginia debt cases. The authors report sensitivity checks. This replay verifies the published numbers, not the raw study records.

## What the Lab can test

A model of this **specific bundle** should report distinct changes in filing, payments and outstanding debt. A model matching the first alone has not matched the trial's collection outcomes. The retained table gives comparators, not fitted parameters or a score that combines unlike outcomes. The assignment effect neither isolates the effect of a filing nor determines whether a parent had funds at a particular deadline. It says nothing directly about neomonarchy, punitive effectiveness in other settings, or overall household welfare.

[Lean](../lean/MediatorAssignment.lean) verifies a separate synthetic nonidentification witness. Two outcome tables yield identical observed mediator and outcome pairs under both assignments, but holding assignment fixed and changing only the mediator produces opposite signs. No coefficient in the trial is used as a premise. The proof explains why the unobserved component contrast cannot be read off the bundle contrast without extra assumptions; it does not prove anything about the actual trial's component effects.

## Reproduce

Install Poppler's `pdftotext` and download the original [executive summary PDF](https://www.mdrc.org/sites/default/files/PJAC_Impact_Report_Exec_Sum_2023.pdf). From the repository root:

```sh
python3 -m empirical.pjac_assignment.build_benchmark /path/to/PJAC_Impact_Report_Exec_Sum_2023.pdf \
  | diff -u empirical/pjac_assignment/benchmark.json -
python3 -m unittest discover -s empirical/tests -p test_pjac_assignment.py -v
```
