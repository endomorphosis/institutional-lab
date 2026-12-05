# Prospective fixed-total receiving-policy experiment

**Prospective design and measurement harness.** This page records the
pre-execution design. See the separate
[one-shot simulation results](REGIME_DESTINATION_ADMISSION_RESULTS.md);
they are not empirical calibration. The earlier
[admission-only panel](REGIME_ADMISSION_EXIT_RESULTS.md) varied one ceiling
at all three sites together. This experiment instead moves admission
headroom across sites while keeping both total policy ceilings and every
physical cap fixed. It tests a narrower issue for the neomonarchist exit
mechanism: do equivalent pooled limits deliver the same usable outside
options when the locations of those limits differ?

## Frozen assignments

- Physical capacity is 36 **at each site**. The receiving-policy vectors
  are uniform (32,32,32) and (36,30,30), (30,36,30), (30,30,36),
  in physical site order. Sum 96 in every world; mean 32 at every site
  across the three concentrated vectors. These are caps, not transferable
  empty seats or comparable realized admissions.
- Cross every vector and both household exit settings with all six initial
  placements of neomonarchy, resident voting and hereditary rule. The regime
  and policy assignments are independent by design.
- Two ecologies, four new deterministic seeds reused across arms and
  ecologies, eight ticks. **384 worlds**, 48 per ecology–seed block.
  Conflict is off and other settings match the prior admission-only design.
  The exact seeds are disjoint from the five explicitly pinned reference
  panels, not claimed fresh relative to every exploratory run ever made.
- Ten opening founders per site per world. For a regime in a vector and
  gate arm there are 60 opening founders per block, 240 by ecology and
  480 pooled; each concentrated vector is scored with the same denominator
  before averaging. No survival selection and no reroll.

[Design](../validation/regime_destination_admission_prospective/design.json)
and [preflight](../validation/regime_destination_admission_prospective/preflight.json)
pin the ordered keys, seed checks, request types and engine sources.
The preflight reads files and computes hashes; it neither imports the
engine nor constructs any worlds.

## Comparisons and measurement

Primary: founder alive at a **different closing site** after tick eight
per opening founder in the origin regime. Retain actual closing site from
the live engine at each tick for those alive (explicit missing sentinel
for deaths); compare it with the crossing path reconstructed from the
ordered native journal. Reject lineage, origin/path or live-site mismatch.
A deceased founder is not counted as away or as a home stayer, even if
their last known location is available.

For each of the two comparators, score Neo minus comparator by vector
and exit flag, then subtract the exit-off from the exit-on difference.
The main contrast is the equally weighted mean across three concentrated
vectors minus the uniform-vector contrast. Positive means a larger
Neo-relative exit response on this endpoint; zero is reported exactly.
No directional prediction, favored comparator, or welfare interpretation
is assumed. Report absolute levels, each vector, both comparators,
pooled plus each ecology and each of the eight blocks. Treat reused
seeds and repeated placements as matched design factors, not independent
samples or an empirical interval.

Secondary opening-cohort outcomes: cumulative recorded meal units, closing
survival, distinct movers, moving then closing alive at home, and movers
not alive at close. Retain the opening-roster/dash/recorded-zero distinctions
from the prior experiment. World metrics: household commits, person
crossings, actual transport food, separate native physical and policy
denials, and commits after at least one same-tick policy denial at another
destination. Count that last event once per commit with the same exact
ordered household and origin, even if there were several prior denials.
This is observed within-path fallback, not an identified number of
counterfactual moves, or proof the rejected destination would admit later.

## Verification before execution

1. Verify the published design and immutable source hashes. Independently
   review the **exact** runner and scorer against the freeze before any
   planned arm runs. Require complete planned arm/key coverage, input schema
   and provenance checks, fail-closed malformed fixtures, and no overwriting.
2. Verify each opening treatment assignment before masking only the ordered
   vector, exit flag and the two regime labels. Keep the hard cap, the
   remaining configuration, founder roster, groups/resources, claims/office,
   political state, RNG, and trait hashes. Openings must match across the
   comparably masked arms in an ecology–seed block.
3. Retain founder tick observations, alive bits and explicit closing site
   digits, ordered native commits and both capacity denial reasons, transport
   outflow increments and trace and closing RNG digests. The policy reject
   payload must agree with the destination component, physical capacity,
   household size and occupied + incoming beyond the policy ceiling but at
   most 36. Native reasons remain distinct. Reconcile journal fees with
   actual outflows, and disallow movement events or charges when exit is off.
4. Within the same placement, check exit-off retained tick and closing RNG
   parity against the uniform vector for each rotation (144 pairs). This
   is equality of projections, not a claim about every internal state.
   Preserve full trace and checks, report failures without replacement or
   execution under a new arm specification.

[Lean 4](../lean/DestinationAdmissionDesign.lean) proves equal totals
and per-site mean under the rotations, and the contrast cancellation
assuming the same exit-off effect. It does not prove that any simulated
paths are identical, that people are better off, or that this design
calibrates political exit in the world. Even if the result differs across
vectors, the design gives no permanent migration, causal welfare or
real-world institutional verdict.

```sh
python3 -m validation.regime_destination_admission_prospective.protocol --check
python3 -m unittest discover -s empirical/tests -p test_regime_destination_admission_design.py -v
```

## Auditing the harness without running the experiment

```sh
python3 -m unittest discover -s empirical/tests -p test_regime_destination_admission_harness.py -v
```

The fixture assembles all 384 keys from artificial tick records. It checks a
known nonzero contrast, fallback, death/return, fee reconciliation, malformed
input, and one-shot archive behavior. It does not instantiate any planned world.

The runner records live-site digits directly from the current living population.
The scorer has no engine import and reconstructs sites from a different record,
the movement journal. This cross-check cannot detect a defect shared by both
engine outputs. The opening digest and closing RNG digest are receipts, not
raw state, and scorer validation is not authentication.

Before any planned world runs, record independent review of the exact runner
and scorer digests. Keep the same durable checkout for the single attempt.
If the run stops, preserve the attempt marker and any candidate archive. Do
not rerun by deleting the marker, moving to a fresh checkout, changing seeds,
or replacing a malformed result. A completed candidate is written without
overwrite before scoring; the final archive is linked only after validation.
