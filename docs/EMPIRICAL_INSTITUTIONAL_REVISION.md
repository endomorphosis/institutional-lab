# Empirical conditional payoff environments → institutional strategy revision

This opt-in bridge connects the labor/exit actual-support assay to the existing
exact constant-N Moran strategy model, without changing either historical model.
It is not an empirical or causal ranking of institutional regimes.

## Mapping, timing and units

`DirectPVGame(exit_loss_pv, g=1, L=10, B=1, S=0, fitness_offset=20)`
uses row/column order H (honor-service), D (extract). Its payoff matrix is
`[[L,L+B],[L+g-S-exit_loss_pv,L+g-S]]`. The signed loss is already a
risk-neutral discounted owner PV: do not multiply by discount/survival/stake again.
Negative losses are preserved. The D-versus-H-only penalty is a stipulated
outside-option proxy, not identified from CPS or SHED.

The demonstration divides **both** aggregate loss and extraction gain by the same
1,000 adult-equivalent mass. Units are stipulated currency per adult-equivalent;
there is no conversion to food, wages or household consumption. All payoff terms
are stipulated decision-date PVs. A revision step is not a CPS calendar month;
repeated payoffs are selection scores, not a cash ledger repeatedly charging the
same finite-horizon loss. Conditional CPS
transition transport, SHED emergency-capacity-to-relocation transport, fiscal net
reward assumptions and joint demand/affordability/priority uncertainty remain as
in `FINITE_SUPPORT_EXIT.md` and the preceding labor bridge.

`revision_assessment(game, n=4, mutation=Fraction(1,100))` reuses unchanged
`transitions`, `stationary` and `fixation`. Pairwise matching excludes self;
affine-fitness reproduction chooses a strategy, offspring flips with probability
mutation, and a random incumbent is replaced. N counts institutional **strategy
revision units**, not the 1,000 resident-equivalent mass. The payoff environment is
held fixed and repeated indefinitely. This is a new scenario mapping, not a
simulation of actual resident migration or evolving fiscal stocks. Destination
slots remain an external payoff constraint: capacity is not jointly cleared
across the N owners, and destination occupancy does not evolve in this chain.

All twelve method × exit-environment × loss-endpoint cases share L=10, B=1,
S=0, offset=20, N=4, mutation=1/100. The positive offset and baseline L are
**substantive selection assumptions**, not innocuous numerical translations:
changing them changes Moran dynamics. No per-case offset adjustment is made.
All affine payoff entries must be strictly positive. No second discount occurs.

## Output and interpretation

Each case retains transition rows, stationary distribution, mean H strategy
fraction and zero-mutation fixation probabilities from every state. Source,
upstream-assay and attainable endpoint witness hashes connect it to the exact
finite-support calculation. The mutation-positive stationary chain and
zero-mutation absorbing fixation calculation are distinct.

These are **endpoint stress scenarios, not stationary uncertainty bounds**.
No monotonicity envelope, ESS conclusion, empirically observed equilibrium or
causal regime superiority is claimed. Opposite endpoints can require different
unobserved associations. Attainability belongs to the divisible-mass upstream
assay under its assumptions, not a finite-person or observed-world claim.

## Exact arithmetic and reproduction

Inputs are integers or Fractions, not booleans/floats/strings; numerator and
denominator lengths are capped at 1024 bits. N is bounded to 2..4; mutation is
strictly between 0 and 1. All result fractions are checked against 12000 bits
before decimal serialization, below the default Python 4300-digit limit. No
rounding or global conversion-limit override is used. Bounded input sizes/N
bound intermediate work; excessive results fail rather than being truncated.

```
python -m empirical.v24.institutional_revision --output /tmp/revision.json
python -m unittest discover -s tests -p test_empirical_institutional_revision.py
```

The runner verifies retained CPS and SHED source hashes, fits only January 2022 through
December 2023 as before, refuses overwrite and output inside the empirical input tree.
Retained report: `validation/empirical_institutional_revision/stress_assessment.json`.
Exact checks cover normalization, detailed balance, pi P = pi, fixation harmonic
identities, signed-loss parity, neutral symmetry, source/witness linkage and CLI
protection. No new observed rewards, source refresh, default changes or Lean
proof are introduced.
