# A scheduled voucher fee is not a payment or a processing cost

The [recurring voucher payer fixture](RECURRING_VOUCHER_PAYER.md)
tracks the rent subsidy only. The origin may reimburse a host for
administration as well. That transfer changes each jurisdiction's
ledger without changing the paired operating cost. For a test of
whether exit disciplines an incumbent, record who provides the
service, who bears the expense, and who actually pays separately.

## What the sources establish

[24 CFR §982.355(e)(3), 2025 edition](https://www.govinfo.gov/content/pkg/CFR-2025-title24-vol4/xhtml/CFR-2025-title24-vol4-part982-subpartH.html)
sets the default limit for a billed unit under a housing assistance
payments (HAP) contract on the first day of the billed month. It also
allows the agencies to agree to a different amount. The
[October CY 2026 HUD guidance, pp. 1–2](https://www.hud.gov/sites/default/files/PIH/documents/CY2026-HCV-PortabilityAFDescription.pdf)
uses the lower of 80% of the originating agency's Column B rate and
100% of the receiving agency's Column B rate, then applies the national
proration. Its table gives 88.634% for January–March, 85.634% for
April–June, and labels July–December's 85% as estimated. HUD recommends
prospective billing based on when the agency gets the new notice.
A reference factor month does not identify a particular agency's
implementation or settlement date. The example uses illustrative
rates, not a sampled agency pair.

## What the model shows

With HUD's illustrative $60.59 origin and $42.05 host rates, the host
cap binds. Hold the placement and rent subsidy fixed. Assume for this
example only that the host spends $36 to administer the unit-month and
then receives the full projected fee. Exact arithmetic rounded once
half up to cents gives:

| Reference factor | Default projected fee | Host fee less assumed expense |
| --- | ---: | ---: |
| January, 88.634% | $37.27 | +$1.27 |
| April, 85.634% | $36.01 | +$0.01 |
| December, estimated 85% | $35.74 | −$0.26 |

The last fee reproduces the printed HUD example. The other rows apply
the published factors to the same rates as scenarios, not measurements
of billings. The combined fee and processing lines stay at −$36 in all
three rows: the origin's fee outflow is the host's fee inflow. In the
same December scenario, a verified zero credit by the cutoff gives a
−$36 isolated host line. Missing credit evidence gives no result, not
−$36 or −$0.26. The example does not model either desk's whole budget.

The checker keeps separate fields for the illustrative quote, the
applicable default schedule, and recorded credit. It refuses to infer
a default schedule from incomplete eligibility or unknown agreements.
A documented absorbed unit has no default inter-agency bill here; that
is not an estimate of its HUD funding. The stipulated processing
expense, actual credit input, first-day contract status, scope of any
agreement, and usable agency cash are all separate. Later accounting
should obtain matched unit-month status, notice version and local date,
inter-agency invoice and reconciled payment, and independent comparable
administrative expenses. Neither HUD's factors nor this model identify
actual costs, treasury capacity, take-up, or any effect of a regime.

**Lean** proves both scaled caps and transfer cancellation, and checks
the first-day gate, the distinction between absent and zero receipt,
and the numerical examples in the specified arithmetic. It does not
certify the PDF, Python refinement, or the real-world assumptions.

The optional raw-source test takes the official PDF via
`PORTABILITY_ADMIN_FEE_PDF`; its SHA-256 is pinned in the report.

```sh
python3 -m empirical.voucher_portability.admin_fee > /tmp/portability-admin-fee.json
cmp /tmp/portability-admin-fee.json validation/portability_admin_fee/report.json
python3 -m unittest discover -s empirical/tests -p test_portability_admin_fee.py -v
```
