# A fixed regional tax pool can transmit an exit shock

[Levy apportionment](REGIONAL_LEVY_APPORTIONMENT.md) separates a municipality's
certified levy from its areawide component. Under [Minnesota Statutes §473F.08
subds. 5–6](https://www.revisor.mn.gov/statutes/2026/cite/473F.08), the regional
rate raises the sum of areawide levies from the pooled tax capacity. It is
applied to the shared slice of eligible commercial-industrial tax capacity;
the local rate is applied to the remainder.

## Controlled three-locality comparison

Keep pooled capacity P fixed and move x units of **distribution** capacity from
A to B, holding lagged local rates fixed. This is a stylized change in the
allocation following recertification, not a derivation of the shift from a
particular relocation. The aggregate levy changes by x × (B's rate − A's rate);
dividing by P gives the regional rate change. A third locality then faces
that new rate even if its own distribution and contribution capacities have
not changed.

With 400 units pooled, move 20 from A to B. At rates of 35%, 60%, and 45% for
A, B, and C, the aggregate areawide levy increases from 172.5 to 177.5, the
regional rate goes from 43.125% to 44.375%, and the regional charge on C's
unchanged 40 units of **contribution** capacity rises by 0.5. If A and B have
equal rates, the same move produces no such spillover. Neither result
models changes in local rates, certified levies, or receipts.

Lean checks the exact change in the levy numerator, its sign when rates rise
in the direction of reassignment, the equal-rate null, and the change from
charging the shared parcel slice at a different rate. The replay divides
by the fixed positive pool and keeps all calculations exact.

## Two checks on the tax calculation

- [House Research's hypothetical Pleasantville, steps 9 and 11](https://www.house.mn.gov/hrd/pubs/fiscaldis.pdf#page=12):
  $400m divided by $300m gives a regional rate of 4/3. With the printed
  1.333 rate, a 25% shared slice of $5,250 yields $1,750 rounded. The remaining
  75% at 1.100 yields $4,331 rounded, before the separate state levy.
- [Anoka County's proposed payable-2027 rates, PDF page 2](https://www.anokacountymn.gov/DocumentCenter/View/44104/Combined-Tax-Rates-by-Unique-Taxing-Areapdf#page=2):
  the proposed regional rate of 138.273% lies above Ham Lake UTA 54011U's
  local combined tax-capacity rate and below Hilltop UTA 33013I's. Applying
  the published ratios and rates to a hypothetical $1,000 net tax capacity
  gives about $260 more in Ham Lake and $117 less in Hilltop **relative to
  applying the same published local rate to the whole capacity**.

The Anoka comparison is an illustration with proposed inputs, not actual
bills or a comparison with the program abolished. Without the program,
local rates and taxable bases could change too. State charges, separate
market-value levies, classification, credits, and receipts are outside
this comparison. The result identifies a spillover the exit experiment
should distinguish from shifts in the fiscal resources of the origin and
destination; it does not establish how taxpayers or rulers respond.

Replay: `python -m empirical.regional_tax_base.rate_spillover`.

For the next-period effect when local rates are recalculated, see
[lagged local-rate feedback](LAGGED_LOCAL_RATE.md).
