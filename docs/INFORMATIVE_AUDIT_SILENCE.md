# When no audit report becomes a warning

A favorable public report is not the same as no report.
The [procurement exit assay](PROCUREMENT_EXIT_DISCLOSURE.md) gave
households a fixed response to an adverse disclosure. This extension
holds the underlying audit and the receiving places fixed, but lets
households interpret what did and did not get released under a known
public rule.

## Same audit, same average publication rate

A's incumbent can use lawful procurement or split a contract for a
private gain of 0.8. The audit produces an adverse finding with 5%
probability for lawful procurement and 40% for splitting. A finding
that is not adverse is called favorable here; it is not proof of lawful
conduct. An institution commits to a publication rule before the
incumbent acts. The published content is truthful when released.

Households' reference probability of splitting is 1/2. They update
it when they see a favorable report, an adverse report, or no report
at a known deadline, using the public release rule. All three apply
if the resulting probability is strictly above 55%, otherwise none
do. B and C have one place each; ranked fallback is unchanged, so
two household moves shift four units of receipts. No separate fine
is levied in this matched comparison.

| Reporting rule | Adverse / favorable release probabilities | Posterior on adverse | Posterior on favorable | Posterior on silence | Split advantage |
| --- | ---: | ---: | ---: | ---: | ---: |
| Uniform | 1/2, 1/2 | 8/9 | 12/31 | 1/2 | +0.100 |
| Favorable only | 0, 20/31 | Impossible | 12/31 | 19/31 | −0.103 |

Both rules publish a report 50% of the time **averaged over the same
reference prior**. They need not publish at the same rate conditional
on each action. Uniform publication induces applications only on an
adverse report. Under favorable-only publication, silence is more likely
after splitting, so households apply on silence. That change makes the
exit loss large enough to overturn the incumbent's private gain.
This advantage is not robust to how much evidence households require: at a 65% threshold, the favorable-only
rule generates no exits and the uniform rule still imposes some loss
(neither strictly deters with the same gain).

In the matched case, favorable-only publication also raises expected
receipt losses on **lawful** procurement from 0.10 to 48/31, about
1.55. Deterrence is not a welfare ranking. There is no extra loss if
all destinations are full, even when residents attempt to leave.
Treating silence as no update removes the selective-release result
as well. At an exact tie with the threshold households do not apply.

## What the checks cover

Lean encodes posterior threshold comparisons as cross products, shows
that the same positive silence likelihood under both actions preserves
the reference belief, and proves the gap in silence likelihoods:
the gap in adverse rates times the extra release probability of
favorable over adverse findings. It verifies the matched threshold
band and the exact reversal at the stipulated gain and realized stake.
Python reuses the existing settlement traces and checks mass, ledger
conservation and the payoff contrast over exact fractions.

This is a counterfactual at a fixed reference belief. It does not
solve for a self-confirming distribution of actions, residents'
incentives to learn the release rule, or an institution's choice of
what to suppress. The [Brazil reelection benchmark](BRAZIL_ELECTION_DISCLOSURE.md)
separately motivates keeping favorable and adverse information apart;
it provides no migration calibration or evidence on suppressed
reports. The modeled risk threshold, private gain and cost are synthetic.

```sh
python -m validation.informative_audit_silence.assay
python -m unittest empirical.tests.test_informative_audit_silence -v
bash lean/check.sh
```

The [endogenous-belief follow-up](AUDIT_BELIEF_EQUILIBRIUM.md) checks what happens when the prior equals the ruler’s actual splitting probability.

The [partial-attention follow-up](AUDIT_SILENCE_ATTENTION.md) varies the response to silence and separates synthetic thresholds from published disclosure-game evidence.
