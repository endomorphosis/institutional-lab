# Opt-in personal incumbent defense in society paths

The one-shot strategic defense kernel now has an optional full-world bridge.
Existing pivotal-executor and fixed-defense coalition scenarios retain their
behavior unless `configure_strategic_defense` is called. This adds **conditional
simultaneous pure Nash choices**, not a solution to the prior harm choice,
finite-horizon SPE, evolutionary stability, or empirical political calibration.

## Configure

First configure a security coalition as described in `COALITION_ENFORCEMENT.md`.
Then declare personal incumbent capabilities:

```python
world.configure_strategic_defense(0, incumbents={
    incumbent_person_id: {
        'force': 1, 'mobilization_cost': 1, 'office_value': 5,
    },
})
```

The mapping may include several existing people who could later hold office.
Force and mobilization cost must be nonnegative integers; office value is an
exact nonnegative rational utility, not money. These are structural scenario
inputs, not inferred weapons, personnel, wages, or calibrated preferences.
Reconfiguring the coalition resets its defense opt-in, so configure defense
again after changing that coalition. Invalid defense configuration is atomic.

## Physical and strategic semantics

- The actual current controller chooses stand-down or mobilization simultaneously
  with the existing two or three guards' stand-down/order/capture decisions.
- Mobilization is available only to a listed, living, mature, resident,
  non-displaced, not-too-hungry incumbent who has not already committed in the
  political shift and can pay from personal food above the two-unit reserve.
  There is no treasury credit, reimbursement, promised fine, or asset seizure.
- Listed force contributes only after choosing mobilization. An unlisted new
  incumbent cannot mobilize: capabilities do not transfer with the office.
  The old scenario `ruler_force` is ignored in this opt-in mode.
- Both the incumbent and guards enter every unilateral-deviation test. The
  incumbent values retaining office minus mobilization cost. Guards retain
  history-conditioned noncash outcome utilities minus individual costs.
- Utilities are role-dependent, not a unified persistent person-level objective.
  If a roster guard becomes incumbent, its guard action is disabled and the
  incumbent decision uses its separately configured office utility. The old
  guard-slot outcome payoff may remain in diagnostic output but is not added
  to incumbent utility and must not be interpreted as an additional personal
  payoff. This bridge does not reconcile guard preferences with office-holder
  preferences across roles or solve forward-looking incentives to obtain office.
- Every participant pays even when its side loses. Payments are journaled from
  actual personal accounts to the enforcement sink. Standing down does not
  consume a political commitment, including for the incumbent.
- Force ties retain the incumbent. Lawful/capture victory requires strictly
  more force than the incumbent **plus** the rival bloc; capture also requires
  personal support from the capture nominee. An unavailable lawful nominee
  removes lawful-support actions.
- Audit history supplies information and a pending legal claim, not automatic
  obedience. Successful installation changes actual controller/custody. An
  unsuccessful or unplayed round does not enforce a pending audit.

## Selection, replay, and unresolved cases

The same `least_participation` / `most_participation` conventions apply to the
whole profile, now counting incumbent mobilization too. Profiles list the
incumbent first, followed by guards in configured roster order. Ties use this
order and stand-down before mobilize/order/capture. Selection is an explicit
convention, not bargaining or a uniqueness result.

`enumerate_equilibrium_paths` and `replay_equilibrium_path` include every pure
incumbent/guard profile, bind it to the actual decision context, and recompute
availability and affordability each tick. They preserve distinct paths even
when controllers match, use isolated world/RNG copies, and retain exact
resource-conservation checks. No probability measure is assigned.

An empty pure set is unresolved. Ordinary execution leaves that security round
unplayed, recording zero spending and no selected equilibrium; it does not
claim the unchanged controller is an equilibrium. Exhaustive path exploration
stops that branch at an unresolved partial tick with no final world report.
No mixed-strategy fallback is implemented. Joint coalition-deviation checks
are not evaluated in defense mode and are reported as such, not as empty
successful robustness checks.

Focused verification: `python -m unittest tests.test_strategic_defense_game
tests.test_strategic_defense_bridge tests.test_coalition_enforcement_bridge
tests.test_coalition_paths`.
