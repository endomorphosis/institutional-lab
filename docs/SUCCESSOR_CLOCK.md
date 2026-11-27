# What if the retained stake ends with the next ruler?

The [previous replay](SUCCESSION_STAKE_REPLAY.md) allowed a family stake
to survive to the model's fiscal horizon, regardless of who governed
after the first succession. Limit it instead to the tenure of one
immediate successor. This narrows the modeled case for dynastic
discipline without assuming that succession erases every stake.

## A conservative successor clock

Use the same 716 accession-cohort observations in the
[historical archive](https://www.journals.uchicago.edu/doi/abs/10.1086/715065)
and the existing [terminal-family codes](../empirical/succession/NATURAL_ENDS.md).
For observed close-family endings before the model cap, link only the
next numbered reign in the same polity, observed from accession.
The main screen requires its first year to be the outgoing ruler's
last recorded year or the next year. A stricter screen accepts only
the same year. A shared calendar year counts once: additional exposure
begins in the first new bin. The equation for this count is verified
in Lean. The archive records calendar years, not dates of handover.

At cap 45, 444 accession reigns have an observed close-family ending
and room before the cap. The main screen links 438 of them (428 in
the same year and 10 in the next); 428 linked successors have an
observed terminal row. With no qualified link, allow anywhere from
zero to the full remainder. A linked but unfinished successor gives
an observed minimum and can run to the cap. Do not treat failure to
link as no handover. Missing outgoing endings keep the same bounds
as before. These are conservative completion scenarios, not a
reconstruction of joint historical timelines.

## What happens to the $1.6M deviation?

The numbers use the same [hypothetical fiscal loss](LEVY_DISCIPLINE_HORIZON.md),
risk-neutral payoff and assumed retained fraction as the preceding
test. Neither the archive nor the link screen measures a transferred
financial stake or uniquely identifies the person who inherited it.

| Hypothetical exposure rule, cap 45 and discount .99 | Added modeled loss per fully retained share | Retention above which all completions favor restraint |
| --- | ---: | ---: |
| Continues to the fiscal cap | $867,152 | 6.50% |
| Ends with one successor, same or next year | $484,180 to $501,817 | 11.64% |
| Ends with one successor, same year only | $473,951 to $509,460 | 11.89% |

The former **7%** witness is no longer robust: with the main screen,
loss spans $1,577,538 to $1,617,786. At **12%**, even the lower bound is
$1,601,747, restoring restraint. Under the main screen below about
3.46% all completions favor deviation. The rounded threshold values
are approximate; exact break-even points, which allow ties, are in
the report. At cap 89 and discount .99, 7% again favors uniform
restraint. At cap 45 and discount .95, even 100% is insufficient.

Lean proves that nonnegative retained exposure cannot add more cost
when it ends earlier, and checks the 7% and 12% comparisons using
supplied integer period counts. Independent SQL counts each eligible
reign in each exposure bin. These checks verify the arithmetic of the
assumption. They do not establish that the original decision-maker
cares about the next reign, how a dynasty values later rulers, or how
the same stakes would work in a nonhereditary regime.

[Exact report](../empirical/succession/successor_clock_report.json):
`python -m empirical.succession.successor_clock`.
