# Integer household templates from the PUMS joint composition

## Calibration gap addressed

The existing household-joint interface supplies fractional expected masses for
640 type × reported size (NP 1–20) × income-bin cells. A finite agent model needs
whole households, but independently rounding each cell need not preserve the
requested household count. Collapsing to size-bin midpoints would also discard
observed large-household structure.

`institutional_lab.integer_households.allocate(profile, households)` now produces
a deterministic **integer household template** with an exact household-count
control. It uses the existing validated 2024 PUMS occupied-housing joint profile,
not a new assumption that the three marginals are independent. It does not modify
the integrated engine or pretend that household descriptors alone supply people,
ages, kinship, labor status, genomes, actual income amounts or migration behavior.

## Exact allocation rule

For requested household count N, source cell weight w_i and total W, the exact
quota is q_i = N w_i / W. Allocate floor(q_i) first, then give the remaining units
to the largest fractional remainders. Exact ties follow canonical household-type,
size, then income-bin order. Input row order cannot change the allocation.

This is Hamilton/largest-remainder apportionment, not a random survey draw:

- All cell allocations are nonnegative integers summing exactly to N.
- Every cell has absolute quota error strictly below one household.
- Source-zero cells remain zero, including one-person family structural zeros.
- Reported sizes stay integers, and each cell's resident slots equal its allocated
  households times that size. No 7+ bin midpoint is invented.
- Marginal type/size/income totals and the total number of resident slots generally
  differ from their fractional targets. All these errors are explicitly reported.

The method does **not** simultaneously fit a person-count control or all marginal
controls. It is not guaranteed to preserve each cell's count as N increases
(Hamilton's house-size monotonicity limitation), nor is it a longitudinal process
for adding households. A larger template should be treated as a new allocation,
not an extension that preserves the smaller template's synthetic IDs.

`iter_households(profile, households)` lazily emits one descriptor per allocated
household, with a fresh synthetic integer ID, exact reported size, type and income
bin bounds. These are not reidentified or resampled PUMS households. Income bounds
are retained, including open-ended bounds; no income midpoint, purchasing power
or individual attributes are inferred. The requested count is capped at one
million; the compressed allocation itself always has 640 cells.

## Retained finite-size diagnostics

`empirical.v21.integer_households.evaluate()` verifies the existing local source
artifacts, then checks the exact bytes supplying the allocation against their
manifest before recording their hash. It evaluates four declared template sizes
and retains the complete 1,000-household template. No raw national ZIP download,
re-extraction or Census authentication is claimed.

The source has 132,737,145 weighted occupied households, 325,953,443 reported NP
roster slots and 377 positive joint cells. Below, TV is half the absolute
household-share discrepancy across all 640 cells. Omitted mass is the source
household-weight share of positive cells allocated zero, **not** a count of
missing real people.

| Requested households | Integer resident slots | Expected slots | Represented / 377 supported cells | Joint TV | Omitted source household mass |
|---:|---:|---:|---:|---:|---:|
| 30 | 63 | 73.67 | 30 | 0.35181 | 33.46% |
| 100 | 228 | 245.56 | 61 | 0.13964 | 10.85% |
| 1,000 | 2,412 | 2,455.63 | 121 | 0.02225 | 1.41% |
| 10,000 | 24,508 | 24,556.31 | 195 | 0.00315 | 0.15% |

Exact rational quantities and every marginal error are in
`validation/integer_households/report.json`. Even 10,000 households omit many
low-weight cells, while their combined mass is small. The 30-household template
loses a material part of the measured joint distribution; using such a tiny
population is not enough to represent this empirical heterogeneity faithfully.
These are discretization errors, not confidence intervals or predictive errors.

An empty target yields zero allocations and undefined share discrepancy (`null`).
An empty source cannot generate a positive target. The zero-source/zero-target
case is allowed without inventing a distribution.

## Verification and limits

Run `python3 -m empirical.v21.integer_households`. Tests cover quota bounds, total
conservation, structural zeros, exact source-scale recovery, finite-size slot
mismatch, deterministic ties, input-order invariance, descriptor expansion,
malformed controls, empty cases, all marginal identities and retained reproduction.

Arithmetic validation and local hashes are not independent verification of the
original microdata extraction. Housing weights and NP do not provide a linked
person survey, individual ages or group-quarters coverage. This is a useful finite
household-composition input, not household formation/dissolution, an empirical
institutional effect, survey uncertainty or a calibrated whole-society model.

## Optional resident-slot control

[Controlled household templates](CONTROLLED_HOUSEHOLD_TEMPLATES.md) add an exact
resident-slot total inside declared household-size quota bounds, then allocate
conditional type/income counts. They expose infeasibility and the extra joint-fit
distortion rather than treating an additional population control as free.
