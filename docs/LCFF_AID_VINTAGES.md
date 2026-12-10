# Certified state aid is not a proxy for changes in funded attendance

The [attendance-funding experiment](ATTENDANCE_FUNDING_EXIT.md) asks
when easier exit can affect an authority's funding basis. To calibrate
it, the direction of a change has to be attributed to the right
quantity. A district's net state aid is not total funding, and a
certification revision is not a new resident departure.

## Administrative evidence

The California Department of Education's [2025–26 LCFF Summary Data
workbook](https://www.cde.ca.gov/fg/aa/pa/documents/lcffsummary2526.xlsx)
publishes the First (P-1) and Second (P-2) Principal Apportionment
certifications for the **same fiscal year**. Each worksheet provides
funded average daily attendance (ADA) and separate certified lines
for LCFF entitlement, local revenue, Education Protection Account
(EPA) entitlement, net state aid and additional minimum state aid.
The [workbook listing](https://www.cde.ca.gov/fg/aa/pa/lcffsumdata.asp)
calls these point-in-time funding amounts. As the
[certified P-2 guide](https://www.cde.ca.gov/fg/aa/pa/calc25p2.asp)
explains, increased EPA allocations can reduce ordinary state aid
and the two amounts can follow different payment routes.

The extraction keeps noncharter, district-coded records with all
four grade-span values numeric (including zero) and the target
funding rows populated. Each sheet lists 2,247 LEA records. Of 994
zero-school-code noncharter records per sheet, 58 lack numeric
grade-span values and are screened out. All **936** complete records
match by 14-digit county/district/school identifier, regardless of
row position. No unmatched complete records or name changes.
See the [CDE code definition](https://www.cde.ca.gov/ds/si/ds/fspubschls.asp)
and the [frozen scope and source receipt](../validation/lcff_aid_vintages/source.json).
These are the complete qualifying workbook rows, not a population
estimate for charters, all local agencies, or individual residents.

| P-2 minus P-1 | Net state aid up | Net state aid unchanged | Net state aid down |
| --- | ---: | ---: | ---: |
| Funded ADA up | 68 | 34 | 184 |
| Funded ADA unchanged | 7 | 34 | 45 |
| Funded ADA down | 34 | 68 | 462 |

In **158** of the 936 matched records, funded ADA and total entitlement
both increased while net state aid decreased. Total entitlement rose
while net state aid fell in **208** records, including those 158. In all
**1,872** retained rows, net aid reconciles exactly to
`max(0, entitlement − local revenue − EPA entitlement)`.
The floor in this formula is the zero lower bound on **net aid**,
not the rolling ADA funding floor or the minimum state aid guarantee.
The unclipped amount was strictly negative for 134 P-1 and 133 P-2
records. Additional minimum state aid is kept separate and changed
for 32 records.

**Worked example.** Fresno Unified has the largest net-aid
reduction among the 158 records specified above (P-1 row 203, P-2
row 146). Its funded ADA increases from **62,027.87 to 62,034.63**,
and total entitlement rises by **$109,166**. Reported local revenue
falls by $948,131. EPA entitlement rises by $120,453,734. Both
ordinary net-aid values are above zero, so the exact change is
`109,166 + 948,131 − 120,453,734 = −119,396,437 dollars`.
This is a redistribution across certified lines, **not** a
$119 million reduction in total entitlement or a bank receipt.

## What changes in the model

No default simulator behavior or parameters change. This audit
rules out using the **direction of a net-state-aid certification
revision** as a general stand-in for funded attendance or total
entitlement, much less as the incumbent's loss per departure.
The source supplies funded ADA, not the underlying current,
prior and three-year average inputs by cohort. It cannot say which
attendance buffer actually bound, link fiscal revisions to moves,
measure when cash settled, or tell who privately bears a loss.
The [P-2 funding exhibits](https://ias.cde.ca.gov/apportionment/PrincipalApportionmentWebExhibit?SchoolYear=2025&ReportType=P2&CertificationType=Non)
are the next source for year inputs; a distinct remittance source
is needed for spendability. No regime ranking follows.

**Lean 4** verifies six statements about integer reconciliation,
the zero floor, offset arithmetic and the worked numbers, with
three regression examples. It does not verify the workbook,
sampling, parser, or a California causal model. **Data replay**
checks the signed revisions and joins separately. The repository
includes only the two normalized field projections, coverage, and
the [exact report](../validation/lcff_aid_vintages/report.json), not
a copy of the binary workbook.

```sh
python3 -m institutional_lab.lcff_aid_vintages
python3 -m institutional_lab.lcff_aid_vintages --workbook /path/to/lcffsummary2526.xlsx
CA_LCFF_WORKBOOK=/path/to/lcffsummary2526.xlsx \
  python3 -m unittest discover -s tests -p test_lcff_aid_vintages.py -v
```
