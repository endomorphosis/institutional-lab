# Filer net migration and migrant income can move in opposite directions

Competitive exit can affect both how many filing units move and the income
composition of movers. A count of entering versus leaving residents is not a
sufficient statistic for the fiscal side of an institutional comparison.
This benchmark uses the IRS Statistics of Income [2022–2023](https://www.irs.gov/statistics/soi-tax-stats-migration-data)
and [2023–2024](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024)
domestic interstate tax-return address-change releases, both in the enhanced
matching series. It keeps all 50 states plus DC and uses the **published
domestic interstate margins**, explicitly excluding foreign migration, same-state
moves and non-migrants. The same-state summary also uses identifier 97;
the parser requires the domestic interstate record label as well.

Compare net matched returns (in minus out) against net **year-two reported
AGI attached to the matched moves**. Both are based on the same frame.
AGI is in thousands of dollars in the [IRS layout](https://www.irs.gov/pub/irs-soi/2324inpublicmigdoc.pdf),
and can include returns with deficits. This is not tax revenue, wealth, an
estimate of income caused by moving, or a population count. Matched returns
are not necessarily unique households across two waves.

| Wave | Named routes from both files | Positive returns, negative AGI | Negative returns, positive AGI |
| --- | ---: | --- | --- |
| 2022–23 | 2,544 | DC, KY, MO, VA, WA, WI | RI, VT |
| 2023–24 | 2,547 | DC, IN, MN, ND, OR, VA, WA | MS, RI, VT |

The two file views agree for every published named route in both periods.
Unlisted routes are not zero-filled; the results use the official margins,
not sums of named routes. National domestic in/out return and individual
counts agree separately in each wave. The 2022–23 aggregate in-minus-out
income difference is −$2,000 in the published margins and is not corrected;
the 2023–24 difference is zero.

Five endpoints have opposite signs in **both** periods: DC, RI, VA, VT
and WA. For example, WA in 2023–24 had **+8,282 matched returns but
−$184.7 million in net migrant AGI**. Its positive filing-unit volume term
was +$799.5 million, outweighed by a −$984.2 million AGI-per-return term.
These are arithmetic contributions, not behavioral effects. In particular
the data cannot say whether taxes, governance, housing, jobs, family or
any other factor caused the moves.

## Accounting and formal scope

Let Ni and No be in/out matched returns, and Ai and Ao be year-two AGI
per matching return. Midpoint decomposition expresses Ni·Ai − No·Ao as
the sum of a volume term (Ni − No)·(Ai + Ao)/2 and an income-per-return
term (Ai − Ao)·(Ni + No)/2. It uses both directions symmetrically; it
does not simulate a constant-tax-base counterfactual or fit a revenue model.
Lean 4 proves the doubled accounting equality in common integer-scaled
units and the sign implication for a negative total. It does not prove
the data extraction, representativeness or behavioral interpretation.

For simulated exit comparisons, keep directed counts and the resources carried
by movers separate, and compare only like-for-like filing-unit to model maps.
This is a new observational target, not a simulator default or evidence
for a regime. No simulator run is needed to compute the table.

Download the four linked IRS state inflow/outflow CSVs into one folder,
using the published filenames. Source bytes are pinned. Replay:

    python3 -m empirical.irs_state_income_mix.assay /path/to/csvs

See the [frozen route-income holdout](IRS_ROUTE_INCOME_HOLDOUT.md) for an out-of-time common-support benchmark conditional on observed mobility counts.
