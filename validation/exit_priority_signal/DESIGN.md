# Run473 pre-result design: Admission priority observed imperfectly

Parent cd7ea276097431f7317fda10f96f20b500d3b939. Inherit the
published JOINT_ADMISSION_POLICIES expected_not_every_draw fixture:
one slot, two equally likely priorities, one completed move after
extraction, source losses 2 or 10, private gain 5, risk neutral.
Assume restraint has no extraction-triggered departure and payoff 0.
Freeze a pre-decision binary signal with sensitivity p for the low
loss draw and specificity q for the high loss draw. Condition action
on the signal but never on unobserved priority. Same rule/constraints
for all institutions. Enumerate all (p,q) on {0,1/8,...,1}² with
p+q>=1, including no-skill, perfect and rare/zero-mass signals.
Preplanned contrasts: constant or uninformative signal, perfect
signal, symmetric accuracy 5/8, and (1,1/4) versus (1/4,1) with
the same arithmetic correct-label rate as the symmetric case.
Evaluate every action map (each signal restrain or extract), exact
expected private payoff, action rate and observed realized exit
loss. Canonical choice restrains on tie but report all tied maps
and their exit-rate range; exclude undefined conditional means
when no extraction occurs. Link base fixture byte hashes and
compare an independent joint-cell enumeration. Lean proves
scaled payoff/selection identities, not the archive or simulator.

Strongest objection: this signal process and action timing are
stipulated. Receipt loss is an incumbent-payoff input, not a social
welfare measure. No accuracy or behavior is estimated. A field test
needs joint pre-decision signals, verified realized priority and
conditional completed moves (including non-extraction windows
for the counterfactual). No regime ranking, causal effect,
new worlds, or model/default change.
