# A copper benchmark for circular-resource accounting

An economy can recover the same quantity of metal with very different
collection systems and processing burdens. This benchmark pairs two
published U.S. copper accounting frames with a controlled test of the
existing [circular resource kernel](CIRCULAR_RESOURCE_MODEL.md). It changes
no engine defaults and does not run a population world.

## Empirical: three different denominators

Amounts below are thousands of metric tons of **contained copper**, not
the gross weight of the scrap. The inputs are a frozen [transcription of
selected published rows](../empirical/copper_recycling/source_rows.json),
not a copy or byte freeze of the underlying PDFs.

| What is being measured? | Numerator and denominator | Ratio from the printed figures |
| --- | --- | ---: |
| 2004 domestic end-of-life generation recovered as scrap | 772 recovered / 1,920 estimated old scrap generated | 40.2% |
| 2004 USGS old-scrap recycling efficiency | (230 consumed + 633 exported) / (1,920 generated + 80 imported + 3 drawn from stock) | 43.1% |
| 2025 recycled copper share of reconstructed U.S. supply | (160 post-consumer + 760 manufacturing scrap) / 2,973 reconstructed supply | 30.9% |

The [2004 USGS flow study](https://pubs.usgs.gov/circ/circ1196x/pdf/circ1196X.pdf#page=25)
estimates generation from historic sector use and assumed product lives.
Figure 10 gives actual old-scrap supply as 855: recovered scrap, imports,
and stock draw. It allocates 633 to exports, 167 to domestic copper
producers and 54 to domestic noncopper producers. Thus exports were 74.0%
of reported actual old-scrap supply, not domestic recycled output.
Those destinations sum to 854. Keep that 1-unit printed residual rather
than assigning it to a sector. Keep the reported 1,150 unrecovered, a
balancing item that can include scrap left in place or landfilled. It
does not measure irreversible loss.

The [2004 efficiency equation](https://pubs.usgs.gov/circ/circ1196x/pdf/circ1196X.pdf#page=29)
uses its separately reported consumed-with-inventory-adjustment figure
230. It is 9 higher than the sum of the two domestic flows printed in
Figure 10; do not assign that difference to a processing loss or assume
it is just rounding. The 735 of new scrap is not in either old-scrap ratio.

The [February 2026 USGS copper chapter](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-copper.pdf)
reports about 30% of 2025 U.S. copper supply from scrap, including
manufacturing scrap. Manufacturing scrap is 760/920, or **82.6%** of
the estimated scrap-derived output. The replay reconstructs the supply
denominator from footnote 5: primary refined output 790, old and new
scrap output 920, net refined imports 1,590, and a signed refined stock
draw of −327 (year-end stocks rise from 123 to 450). Without new scrap,
the footnote 3 reconstruction is 2,213 versus 2,200 printed for apparent
consumption. Keep the −13 difference from the printed estimate and do not
claim access to underlying precision or unprinted adjustments. The
reconstruction excludes mine production, secondary refinery output as a
separate addend, and gross scrap exports. It is not a 2025 end-of-life
collection rate, a processor efficiency, or a trend comparison with 2004.

## Synthetic: equal return, different constraints

Retire one equipment item containing 100 model units, then recycle all
collected scrap at the next tick. Both fixtures use the same funding and
costs per recipe unit; neither hits its capacity or resource limit.

| Collection × processing yield | Collected | Not collected | Processing residue | Returned refined | Energy used |
| --- | ---: | ---: | ---: | ---: | ---: |
| 40% × 100% | 40 | 60 | 0 | 40 | 41 |
| 80% × 50% | 80 | 20 | 40 | 40 | 81 |

The two-stage [receipt](../empirical/copper_recycling/report.json) uses
the actual kernel transactions, including the material and energy ledger
checks. Equal refined output masks different energy use in this fixture
because the processing cost is charged per unit of feed. The chosen
arbitrary recipe costs supply no estimate of copper's real energy or
labor intensity. Both residues are booked to the model's inaccessible
stock by construction, which is not the interpretation of USGS's
unrecovered balancing item.

[Lean 4](../lean/CopperRecyclingFlow.lean) proves that for the closed,
single-pass integer ledger, every collection amount between returned and
retired mass is compatible with the two aggregates, total missing mass
is invariant, and no decoder of collection from those two aggregates
works for every valid ledger. That is a mathematical result about
accounting, not a proof about the source studies or a refinement proof
for the Python engine.

To distinguish constraints in a later experiment, log retirement,
collection, trade and inventory changes, plant feed, processed output,
and rejected processing orders separately. This benchmark does not
identify an energy coefficient, sustainable population, or regime effect.

Offline replay: `python3 -m empirical.copper_recycling.assay`.
