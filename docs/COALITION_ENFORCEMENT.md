# v26: voluntary security coalitions, bounded equilibrium and integrated controls

## What is solved—and what is not

The opt-in coalition extension replaces a single designated executor with **two or three existing security actors**, each simultaneously choosing `stand_down`, `support_order`, or `support_capture`. It enumerates every feasible pure-action continuation Nash equilibrium using exact rational payoff comparisons. It does not prescribe participation. The standalone finite game additionally enumerates complete contingent-plan Nash and subgame-perfect profiles; the integrated world selects **only a conditional continuation equilibrium**, not a whole-world SPE.

Incumbent defense is stipulated available ruler force, not a solved mobilization or counteroffer decision. The incumbent, roster, force technology, successor, capture nominee, outcome utilities, observations and equilibrium-selection convention are scenario inputs. Utilities are synthetic noncash outcome increments, not measured preferences or treasury balances. No inference to empirically calibrated politics, coalition-proof equilibrium, long-run stability, evolutionary invasion resistance or ESS follows.

Each actor's cost is paid from its own accessible food surplus, up front even on failure. There is no common coalition wallet, borrowed or promised payroll, or seizure-funded participation. Nonparticipants receive the same stipulated outcome utility without paying the participation cost: free riding is explicitly available. Every supporter contributes its force only when available and personally able to afford participation. A bloc wins only when its force is **strictly greater than incumbent force plus rival-bloc force**; ties retain the incumbent. Capture additionally requires the designated captor to support capture personally. The lawful nominee must be outside the security roster.

Joint-deviation diagnostics ask whether every member of a feasible deviating subset strictly improves, with no transfers or commitment. They are not recursive coalition-proofness. A unanimous refusal can be Nash yet vulnerable to a jointly beneficial coordinated deviation.

## Runtime interface and observation boundary

```python
w = build_integrated_world(seed=5, endogenous_enforcement=True)
w.configure_security_coalition(
    0,
    actors=[
        dict(actor_id=a, force=1, operation_cost=1,
             lawful_value_after_comply=-4, lawful_value_after_harm=4,
             capture_value_after_comply=-5, capture_value_after_harm=-5),
        dict(actor_id=b, force=1, operation_cost=1,
             lawful_value_after_comply=-4, lawful_value_after_harm=4,
             capture_value_after_comply=-5, capture_value_after_harm=-5),
    ],
    successor=lawful_nominee, capture_candidate=b, ruler_force=1,
    selection='least_participation', seized_amount=0,
)
```

IDs must be actual world people. Force/cost inputs are nonnegative integers; utility inputs accept exact integers, rational strings or `Fraction`. `seized_amount` must be zero in coalition mode. Existing single-executor calls retain their v25 semantics; groups without configured coalitions are not silently converted.

`harm` in integrated reports means a detected audit claim is due. `comply` means no due signal—not verified innocence. The world still produces, consumes, taxes, distributes, migrates and audits in its full tick order. Detection, tax collectability and ordinary custody remain conditional institutional technologies, not equilibria solved by this game.

Both histories' full pure-equilibrium sets are recorded. `least_participation` minimizes supporter count; `most_participation` maximizes it. Remaining ties use action order stand-down, lawful support, capture support in roster order. This is a disclosed coordination convention, **not endogenous bargaining**. With no pure equilibrium, `selected` and payoffs are null, costs are zero and the round is explicitly unplayed. The unchanged controller is not relabeled a status-quo equilibrium; mixed equilibria are not computed.

## Reproducible four-tick trajectories

Run from the repository root (standard library only):

```sh
python validation/v26_coalition/run_integrated.py
```

From a non-Git copy, use the current script while identifying the checkout containing the historical commit:

```sh
python /path/to/copy/validation/v26_coalition/run_integrated.py \
  --source-repo /path/to/git-checkout \
  --baseline-revision 371db6fe525fb0ac72d76f7437afb62421b08488
```

Results are written beside the runner to `integrated_trajectories.json`. They bind SHA-256 hashes of the coalition game, coalition bridge, legacy bridge, integrated configuration/runtime, runner and this document, and record complete world/scenario parameters. No output hashes itself. Seed 5 is fixed from the inherited protocol, not selected by a seed search. Baseline code is safely extracted from `git archive` into a temporary directory. Baseline and current comparisons each use `python -I`, explicit checkout imports and verified module origins, so an installed package cannot silently substitute for either implementation. Complete canonical reports, with no excluded fields, match v25 for seeds 0, 4 and 18 over eight ticks in both disabled mode and configured single-executor mode.

All six coalition cases use seed 5 and four **full world ticks**, call `w.check()` after every step, and assert

`inventory + sum(outflows) == initial_inventory + cumulative_growth`.

Initialization redistributes two existing food units from each non-roster adult to alternating roster members. Every transfer has a tick-zero ledger entry; initial inventory is asserted unchanged. There is no created money or post-initialization subsidy. Rows retain full group-zero mechanism events, whole-world adapter journals, phase events, private accounts, treasury, pending audits, state, inventory, growth and outflows. Individual political expenditures are journaled to the enforcement sink, never paid from a common treasury.

| Case | First relevant observed continuation | Controller path, ticks 1–4 | Expenditure path |
|---|---|---|---|
| `paired_refusal` | Tick 3: stand/stand; 2 pure equilibria | 0, 0, 0, 0 | 0, 0, 0, 0 |
| `paired_removal` | Tick 3: lawful/lawful; same 2 equilibria | 0, 0, 3, 3 | 0, 0, 2, 0 |
| `free_rider` | Tick 1: stand/lawful/lawful; 4 equilibria | 4, 4, 4, 4 | 2, 0, 0, 0 |
| `costly_standoff` | Tick 1: lawful/capture; unique equilibrium | 0, 0, 0, 2 | 2, 2, 2, 1 |
| `capture` | Tick 1: capture/capture; 2 equilibria | 2, 2, 2, 2 | 2, 0, 0, 0 |
| `no_pure` | Ticks 1–3: no pure equilibrium, unplayed | 0, 0, 0, 3 | 0, 0, 0, 3 |

### Paired material conditions: refusal versus actual removal

The pair differs **only in equilibrium selection**. Both retain identical initial transfers and utilities, identical private accounts through tick 2, and identical actor capabilities, budgets and complete equilibrium sets at tick 3. Two actors each have force 1 and cost 1 against incumbent force 1. Their harm-state lawful value is 4 and capture value −5.

Tick 1 governance is unfunded, so there is no invented initial audit. Tick 2 funded settlement actually transfers one food unit from bank 0 to ruler 0 as `executive_diversion`, schedules the detected audit for tick 3, and journals that cash movement. At tick 3 both actors are available with budgets 4 and 1. Stand/stand gives (0,0); either unilateral lawful challenge fails and costs 1, so refusal is Nash. Joint lawful participation wins and gives (3,3), also Nash. Least participation leaves the incumbent; most participation transfers actual office and treasury custody to outsider 3. The runner asserts the actual diversion/detection chain and the matching decision-time material conditions.

“Stable refusal” here means no profitable unilateral deviation **in that continuation**, not stability against joint deviations or indefinitely changing resources. At tick 4 resource depletion further changes feasibility. Lawful nominee 3 remains outside the security roster, but once installed cannot be installed against itself; the observed no-signal stand-down is not a fresh test of replacement accountability.

### Free rider and minimum winning coalition

Three force-1 actors face incumbent force 1, each with cost 1 and harm lawful value 4. A pair is minimally sufficient; a singleton ties and fails. All-three support is not Nash because any member can free ride while the remaining pair wins. The recorded four equilibria are unanimous refusal and the three two-supporter coalitions. The selected pair pays 1 each, receiving payoff 3 each; the nonparticipant receives 4 without paying. Physical affordability alone does not force participation.

### Costly standoff and depletion

With incumbent force 0 and rival supporters of force 1 each, actor 1 values lawful/capture outcomes at (+2,−3), while actor 2 values them at (−3,+2). Each pays cost 1. Lawful/capture ties and retains the incumbent, giving (−1,−1). Dropping support lets the disliked rival win and gives −3; switching sides gives −4. Thus the costly failed challenge is a genuine continuation Nash equilibrium, not an imposed fight or free stand-down. It persists for three ticks. At tick 4 actor 1 has no accessible budget; actor 2 captures alone. This is an observed resource-dependent transition, not an indefinite-standoff result.

### Capture and roster exhaustion

The capture control makes both actors prefer capture after harm. They jointly install actor 2 at tick 1. Thereafter that same person is incumbent and unavailable as a security challenger. No roster replacement, recruitment or reconfiguration is inserted. Subsequent tenure therefore does **not** establish the new ruler's stable accountability or general immunity to capture.

### No pure equilibrium is not a fabricated equilibrium

Two force-3, cost-3 actors face incumbent force 2. Harm-state lawful/capture values are (−4,+2) for actor 1 and (+5,+3) for actor 2. With both actors funded the pure solution set is empty, and ticks 1–3 leave the political round unplayed with no costs or synthetic payoff. At tick 4 actor 1's budget is 2 and cannot fund participation; actor 2's budget is 6 and lawful support becomes a pure equilibrium, costing 3 and installing outsider 3. Whole-world production still ran during the unresolved political rounds.

## Remaining boundaries

This extension solves a bounded participation problem, not formation of arbitrary organizations. It excludes actor recruitment, weapons production, force investment, side payments, binding future promises, mixed-equilibrium selection, bargaining over nominees, endogenous information and endogenous tax collection. It retains scenario-selected combat technology and preferences. A selected pure equilibrium is not necessarily unique, coalition-proof, efficient, democratically legitimate, empirically likely or evolutionarily stable. These controls establish executable conditional possibilities and resource-accounted transitions—not a universal verdict on real institutional arrangements.
