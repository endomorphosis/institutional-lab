# Exact endogenous enforcement game

Run `python -m validation.enforcement_game.run_validation` from the repository root.
Run `python -m unittest discover -s tests -p test_enforcement_game.py -v`.

## Scope and protocol

These are deliberately constructed structural regression examples, not a randomized
study, independently held-out prediction, calibrated political model, or evidence
that any real institution satisfies the favorable parameters. A binary prototype
was implemented and tested first. After identifying the missing capture alternative,
the final three-action protocol was revised and its inputs fixed before executing
that version. The generator pins the revised input SHA256 and requires an explicit
revision if inputs change. No empirical source registry is modified.

The ruler chooses comply/harm. The executor chooses a complete contingent plan:
stand down, execute an order, or capture office, at EACH history. Thus nine plans
and eighteen pure profiles exist when the executor can finance an attempt; otherwise
only stand-down plans are feasible. Both coercive actions remain physically available
after compliance. Legality and authentication do not force behavior. Execute-order
success gives the designated successor control; capture success gives the executor
control. They have identical physical costs/force requirements but different utility.

An attempt requires **upfront executor funds >= operation cost**. Expected seizure
cannot fund it. Every attempted operation spends that cost even if it fails. Success
requires **strictly greater executor force**; equal force, including zero/zero,
leaves the incumbent. Seizure is capped by actual ruler assets and is collected only
on success. The exact cash identity at every terminal history is:

`initial ruler assets + initial executor budget = final ruler assets + final executor budget + operation spent`.

Harm gain, office values, and history-specific intrinsic values are NONCASH utility
primitives. They cannot finance operations. Harm gain is not a newly minted material
transfer. External integration must perform any real diversion transfer before
passing the resulting current assets. Values may encode loyalty/social valuation,
but are unmeasured structural assumptions, not promised future wages. Capture
utility adds executor office value and the signed history-specific capture increment
to the execute-order utility, only when successful.

The solver exhaustively checks normal-form unilateral deviations and independently
uses backward induction at BOTH executor histories for subgame perfection. Ties are
included, never silently resolved in favor of lawful enforcement. Only PURE
equilibria are enumerated; mixed continua at indifference are outside this API.
The test oracle independently constructs payoff tables over 432 parameter games.

## Expected qualitative distinctions

* Favorable strict case: lawful conditional enforcement supports compliance.
* Noncredible threat: compliance can be Nash but not SPE because the executor
  would not actually execute the off-path threat.
* Insufficient force or upfront budget: deterrence fails.
* Profitable abuse after compliance: physically possible and not prohibited by law.
* Supported entrenchment: executor loyalty/disvalue can block replacement.
* Profitable capture: the executor takes office rather than installing the nominee.
* Full indifference: all eighteen profiles are retained as equilibria.

This is still one pivotal executor, deterministic force, complete information,
exogenous resources/preferences, and one replacement event. It does not solve
security-coalition formation, successor conduct, repeated coercion, hidden actions,
contract credibility, or the political production of executor loyalty. The integrated
world adapter is a separate boundary, not a consequence of the solver alone.

## Stability labels

Pure normal-form Nash and pure SPE are established only for the full listed action
set of this finite game. Mixed strategies are not enumerated. Full-society
equilibrium is not established. Evolutionary fitness, transmission, and mutation
are absent: **ESS is not assessed**. Intrinsic values are unmeasured preferences,
not a proof that guard norms evolve or remain stable.
