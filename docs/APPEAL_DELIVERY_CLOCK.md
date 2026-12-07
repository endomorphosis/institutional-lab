# A favorable order and a usable remedy are separate events

Exit and internal correction may compete to address the same harm. This
isolated assay holds the appeal outcome, outside option, and potential
delivery probability fixed. It changes only whether the person learns
the delivery outcome while the outside offer is still open. It does not
make any claim that a real appeal, executive, or jurisdiction behaves
like the fixture.

## Matched timing and incentives

If the incumbent extracts, a resident receives a favorable order at
tick 0. An outside jurisdiction offers four utility units through tick 1.
Actual local service is worth ten; staying without service is worth
zero. A Bernoulli draw of probability p governs potential implementation,
at tick 1 before the exit choice or at tick 2 afterward. The same draw
is used conceptually in both arms. Exiting foregoes the local-only
remedy; the incumbent does not pay to deliver it after exit. There is
no independent appeal cost, uncertainty over the favorable ruling,
risk aversion, waiting cost, or discounting. Under restraint none of
these events occurs and incremental payoffs are zero.

With early implementation, success induces staying and failure induces
exit. If implementation is late, exit beats waiting when 4 > 10p.
At equality the two resident tie conventions are reported separately.
In the late-wait branch there is no fallback after tick 1; unsuccessful
residents remain without the service. Zero-probability branches remain
in the report to make the decision tree reviewable.

Let R be the incumbent's resource outlay for an implemented remedy and
L its signed net loss on departure. Neither is the resident's utility.
The early private cost of extraction is pR+(1−p)L. If the person instead
exits when implementation is late, early timing changes this cost by
p(R−L), which can have either sign. If the person plans to wait in the
late arm, both arms deliver with probability p, but the early arm lets
people exit on failure. The owner's cost then changes by (1−p)L. This
second comparison can also go either way if departure relieves a net
liability. The incumbent chooses in advance by comparing those costs
with the same private gain G; an exact tie has no selected action.

## Worked conditional results

At p=1/3 and L=6, the favorable ruling is certain following extraction
in both arms. Late residents always take the outside offer. Early
residents receive the service in one-third of draws and exit in
two-thirds; their conditional expected value rises from four to six.

| Remedy outlay R; extraction gain G | Late extraction margin | Early extraction margin |
| --- | ---: | ---: |
| 2; 5 | −1 (restrain) | +1/3 (extract) |
| 10; 7 | +1 (extract) | −1/3 (restrain) |

Each row holds R and G fixed between arms. Better options conditional on
extraction do not establish greater welfare along the incumbent's actual
decision path. In the first row the early system makes the incumbent
more willing to extract, despite a more useful remedy. In the second
it deters extraction, so its early remedy and exit rates in the table
would not be realized along the strictly optimal path.

At p=2/5, a late resident can take four for certain or wait for equal
expected value. The late exit probability is respectively one or zero;
the implementation probability is respectively zero or two-fifths.
A ruling counter alone cannot distinguish these actions. In all 720
declared matched grid rows, 21 have a strict change from extract to
restrain and nine the reverse; these are row counts on a stipulated
grid with both tie policies, not frequencies of actual behavior.

## Proof, model, and evidence

**Formal:** Seven Lean declarations and four numeric examples check
exclusive terminal mass accounting, the resident's two option
comparisons, the late tie, both private cost identities, and when
strict reversals occur, on a common integer scale. This is not a
refinement proof linking Python to Lean or a welfare theorem.

**Model:** The [locked design](../validation/appeal_delivery_clock/design.md),
[full exact report](../validation/appeal_delivery_clock/report.json.gz),
and [independent event replay](../validation/appeal_delivery_clock/independent.py)
record all 720 matched rows. Reproduce from repository root:

```sh
python -m validation.appeal_delivery_clock.assay > /tmp/appeal-delivery.json
gzip -dc validation/appeal_delivery_clock/report.json.gz | cmp /tmp/appeal-delivery.json -
python validation/appeal_delivery_clock/independent.py
python -m unittest tests.test_appeal_delivery_clock -v
```

**Empirical:** No new evidence or calibration. The [CMS appeal audit](MEDICAID_APPEAL_REMEDY.md)
illustrates why published decision counts do not record actual delivery.
A benchmark needs linked order, potential delivery or cancellation
status, actual delivery and outside offer dates, whether leaving
forfeits relief, and separately estimated private costs. Observed
delivery can change because people leave before implementation, even
when potential delivery is unchanged. For testing Yarvin's proposed
mechanism, compare credible internal correction and exit at equivalent
rights and costs, rather than counting a favorable order as successful
oversight or every forgone exit as weaker discipline. No world,
regime, engine default, or empirical parameter changed.
