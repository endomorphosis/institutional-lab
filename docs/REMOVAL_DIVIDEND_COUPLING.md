# A removal rate does not identify the value of a retained claim

The [retained-claim assay](REMOVAL_RETAINED_CLAIM.md) varies the chance of
realized replacement while holding each branch payoff fixed. Here the
replacement probability **does not change**. We ask whether knowing it and the
marginal distribution of successor dividends identifies the former executive's
incentive. It does not, unless those inputs also determine which dividend
states coincide with actual replacement.

## Stipulated decision

The executive is risk-neutral and compares diversion with restraint. The
immediate private gain from diversion is 3. Restraint preserves office and
pays continuation value 12. Diversion without replacement pays continuation
value 10. Diversion with actual lawful replacement pays no office return and
pays only share r of the successor dividend. Each amount is in the same
continuation-value unit. Varying r only changes the post-replacement share;
the premise holds the stay and restraint returns fixed, not a comparison
of complete ownership packages.

Under diversion let R be actual replacement and H the **potential** high
successor dividend. The potential dividend can be 16 (H) or 4 (not H), with
probability 1/2 of each. This potential outcome exists by stipulation even
in a state where no replacement occurs; it is not a dividend anyone receives
in that state. Replacement has marginal probability 1/2. The table below
does not vary the legal right, who decides to enforce it, or the enforcement
rate. It varies only the statistical association of R and H.

Write x for the probability of both R and H. With four nonnegative joint
cells, x ranges from 0 to 1/2. Every point in this interval is feasible:
the cells for (R,H), (R,not H), (not R,H), (not R,not H) are
x, 1/2 − x, 1/2 − x, x. The expected diversion-minus-restraint gap is
−4 + r × (2 + 12x). A negative gap strictly favors restraint; zero is a tie.

| Post-replacement share | Lowest gap | Gap if independent | Highest gap | Tie |
| --- | ---: | ---: | ---: | --- |
| None | −4 | −4 | −4 | None |
| Half | −3 | −1.5 | 0 | x = 1/2 only |
| Full | −2 | +1 | +4 | x = 1/6 |

With full retention, the same marginal rates can favor restraint or
diversion. Independence yields the positive gap of 1 but is an extra
assumption, not a neutral default. The latent mean dividend is 10 in every
case; the mean **among actual replacements** ranges from 4 to 16. If the
replacement rate and the correctly linked conditional dividend mean for
these episodes were known in this one-period decision, the retained
component could be computed directly as their product times r. The
unconditional latent mean cannot substitute for that linked mean without a
justifying assumption. If replacement never occurs, the retained component
is zero and that conditional mean is undefined.

## Proof, model, evidence

**Lean 4** proves the integer-scaled joint cell bounds and attainment of
both endpoints, monotonicity of the gap for a nonnegative dividend premium,
and the scaled full-retention payoff identity. The Python assay computes
the same fixture using exact fractions and records feasible joint tables.
Neither checks a real institution, causally estimates successor quality,
or proves an equilibrium of a dynamic economy.

**Empirical boundary:** No rates or dividends are estimated. Calibration
would require episode-level linkage of the original action, realized
transfer of control, the former executive's claim, and what was paid over a
common horizon. Potential dividends in states without replacement are not
identified by records of actual replacements. The law of replacement and
the payoff relation are not derived from regime labels. No new worlds were
run, and no simulator defaults changed.

```sh
python3 -m validation.removal_dividend_coupling.assay
python3 -m unittest discover -s empirical/tests -p test_removal_dividend_coupling.py -v
```
