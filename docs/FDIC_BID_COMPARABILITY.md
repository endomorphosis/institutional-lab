# More bids do not make a single public price ranking

The [earlier resolution-clock audit](FDIC_RESOLUTION_CLOCK.md) separated
closure from private succession. This audit asks a different question:
can one reconstruct the order of competing offers from the bid summary?
The [FDIC's Silicon Valley Bridge Bank summary](https://www.fdic.gov/bank-failures/bid-summary-silicon-valley-bridge-bank-santa-clara-ca)
shows the winning purchase-and-assumption bid and nine other itemized
offers in its first table. These are rows, not necessarily ten bidders
or the entire tender. Separate asset-pool and segment tables are outside
the audit.

## What the public table shows

The selected row reports a $16.5 billion negative asset discount on
$72 billion purchased (23% as printed). Four of the seven other rows
labeled “All Deposits” show smaller dollar discounts. Only two show
smaller single reported percentages, 19% each. The two sets differ
because the stated purchased assets differ. A wine-related offer and
another with a separate $16.8 billion deposit figure are also in the
first table but outside the all-deposits-labeled subset. One row has a
split asset discount percentage and no single percentage is imputed.

| Display-only filter | Rows including winner | Smaller dollar discount | Smaller single printed percentage |
|---|---:|---:|---:|
| Entire first P&A table | 10 | 6 | 2 |
| Label “All Deposits” | 8 | 4 | 2 |
| That label and the same single printed asset amount | 2 | 0 | 0 |
| That label and same printed premium, loss-share cells and flags | 2 | 0 | 0 |

The last two filters leave *different* offers. The other $72 billion
asset row shows a $19.1 billion discount, no shared loss and no equity
appreciation offer. The row with the same displayed premium and
loss-share/financing/equity fields shows a $19.4 billion discount and
$75 billion of assets. Neither filter shows that the specific assets,
liabilities, funding or contingencies were actually equal. There is
no other row satisfying both filters.

The phrase “All Deposits” is a table label, not a reconstruction of
contract scope. The [FDIC institution page](https://www.fdic.gov/resources/resolutions/bank-failures/failed-bank-list/silicon-valley.html)
explicitly excludes Cede & Co. deposits for the winning transaction.
The [signed agreement](https://www.fdic.gov/bank-failures/purchase-assumption-agreement-silicon-valley-bank-santa-clara-ca#page=14),
effective March 27, states in §2.1(a) that assumed deposits are subject
to listed exceptions. Its public Schedule 2.1(a) shows no readable
account entries; use the institution page, not that empty-looking
schedule, for the named exclusion. No losing bid is assigned the
winner's contract perimeter.

## A conditional comparison, not the FDIC cost test

Let g be a competing row's displayed discount magnitude minus the
winner's, and z a hypothetical omitted *relative* term in the same units.
In this toy comparison, the rival is cheaper when g+z<0. If every
relative term belongs to [−B,B], a rival is necessarily cheaper when
g+B<0 and can be cheaper when g−B<0. Equality is a possible tie, not
a strict change. With each rival's term freely assignable, the sharp
best/worst strict ranks for the winner follow by putting all terms
at +B/−B respectively. Strict rank is one plus the number cheaper;
it does not select among ties.

For the other $72 billion row, a relative offset of −$2.6 billion
gives equal cost, and only a more negative offset gives a strictly
smaller value. For the other row matching the printed terms, the
offset is −$2.9 billion. At B=$3 billion, each two-row filter permits
either strict rank, separately. In the full first table the nominal
strict rank is 7 of 10; the conditional range at B=$10 billion is
5–10. These are arithmetic sensitivities on printed terms, not
estimates of missing terms, evidence of a scoring mistake, or a
competing reconstruction of the agency's objective.

## Replay and limits

Six Lean declarations prove the conditional lower/tie predicates and
endpoint implications on integer millions; four examples check exact
cutoffs. Six Python tests and an independent table/interval replay
verify the recorded outputs. The [source manifest](../empirical/fdic_bid_comparability/sources.json)
pins the narrow projection and optional source representations.
The raw HTML relay bytes are not bundled; standard replay uses the
verified frozen projection, not a freshly fetched page. If the exact
pinned HTML snapshot is supplied, use the projection script to check it
byte for byte. The dates and values describe posted administrative
records. They do not measure comprehensive bid costs, net collections,
customer choice, selection effects, or the relative performance of
regimes.

```sh
python empirical/fdic_bid_comparability/replay.py > /tmp/fdic-bid-report.json
cmp /tmp/fdic-bid-report.json empirical/fdic_bid_comparability/report.json
python empirical/fdic_bid_comparability/independent.py
python -m unittest empirical.tests.test_fdic_bid_comparability -v
# With the exact pinned publisher representation on disk:
python empirical/fdic_bid_comparability/project.py /path/to/svb-official-render.html
```
