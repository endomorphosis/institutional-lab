# Locked design: can exits-only logging identify restraint under forced extraction?

Source: exact previous model report validation/exit_priority_signal/report.json,
SHA-256 21135cdaf2a6d8ffc0521fa7ea2c30a3e9c8dbf87287526a43e727f80baa4c09.
Use the p=1/4, q=1 example to specify a 32-window integer fixture.
Hold gain 5, low/high receipt losses 2/10, one completed move whenever
extraction occurs, no move under restraint, and a signal available before
action. Like the fixture, extract after low warning and restrain after
high warning. Observer retains signal, action and realized exit loss:
four low-warning extractions each with loss 2, 28 high-warning restraint
windows without exit labels. Do not retain or assume latent 50/50 prior
for the completions; recover it only as a control. No dynamic equilibrium.

Let m be the unknown count of low-loss priority in restraint windows.
For each audit of a selected subset, record exact counts L,H of verified
low/high priority in restraint windows, independent of the action. No
representativeness assumption is needed for worst-case bounds. Require
all compatible integer m, and compare three restrictions: unrestricted
actions, weakly optimal signal-specific actions, strictly optimal actions.
Ruler rationality if imposed is a maintained assumption, not data. Audit
labels truly reveal the priority that would have governed a move, without
changing information, the priority, or the action. No empirical proxy
for these labels is validated. Bound the total and average net gain if
extraction were forced on every window of the same fixture; also retain
the selected-map payoff and unobserved-priority compositions. Use fixed
audit budgets 0 through 28 with all possible outcome pairs, preserve all
infeasible cases and ties explicitly, and report rationality sensitivity
and cheapest existential / worst-case audit count for exact sign.
No frequency interpretation for completions, no actual forced action,
no data collection or engine/parameter/world changes. Lean proves
integer sharp bounds and payoff cutoff; the fixture is synthetic.
