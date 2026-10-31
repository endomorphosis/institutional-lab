# Operational governance mechanisms (v0.2)

`governance.py` provides four finite decision procedures over the **same supplied
policy menu and utility reports**. There are no regime-specific productivity,
reproductive or welfare bonuses. These procedures are working mechanisms, not
faithful complete models of four political systems.

- `shareholder`: each positive registered holding weights that owner's first-choice
  ballot; largest total weight wins. An owner can be nonresident, and reported
  utility may include cross-jurisdictional holdings. No requirement that owners
  share policy preferences is imposed.
- `resident_vote`: one first-choice ballot per registered resident.
- `technocratic`: maximizes the declared integer objective. The objective must be
  supplied explicitly; it is neither inferred expertise nor a proven social good.
  Resident preferences are recorded for auditing but do not determine selection.
- `voluntary`: unanimous resident first choice adopts that proposal; otherwise an
  explicitly supplied default applies. This limited unanimity model must not be
  equated with all anarchist institutions or costless contractual bargaining.

Every rule breaks policy-score ties lexicographically by policy ID. The same rule
breaks individual indifference when constructing ballots. Results are independent
of menu/constituent ordering. Strict dissent is recorded separately: an indifferent
voter is not labeled a dissenter. Empty electorates use the explicit default;
`technocratic` still evaluates its objective. Plurality is not strategy-proof.

## Command, removal and succession

`ExecutiveAuthority` records a controller, the jurisdiction's sites, registered
constituents and governance labor per site. Only its currently living controller
may submit or execute a policy. The actual `Population.individuals` records filter
living electors and eligible successor candidates. Dead controllers cannot execute.
Out-of-jurisdiction orders, foreign consumption, altered decisions, replaced
franchises and stale approvals are rejected. The corresponding `World.control`
record must agree with the incumbent. Submission requires `world=world` and binds
the approval to that exact World object and its complete state (tick, stocks,
ownership, control, accounting totals, transit and event log). Any intervening
world change requires a fresh decision; an identical but separate World is not
authorized by that approval.

An enfranchised living petitioner can invoke `replace_executive`; the same
constitutional decision rule selects among the supplied, distinct living eligible
candidates. A vacancy requires an explicit eligible default. The procedure changes
control records, preserves ownership and every physical stock, and invalidates old
approvals. Perfect compliance with the resulting command is an explicit favorable
assumption. This is not a model of coups, cryptographic enforcement, coalition
support or the cost of removing a resistant incumbent. Succession itself does not
advance physical time; separate governance orders charge the modeled recurring
administrative labor. Election/removal-specific costs are not yet calibrated.

The shareholder mechanism is distinguished from hereditary monarchy: the latter
is not implemented here. Yarvin's sovereign-corporation model must not be tested
by silently substituting an incompetent hereditary heir or breaking perfect
shareholder control when it was granted as an assumption. See the source ledger
and [Patchwork, part 1](https://www.unqualified-reservations.org/2008/11/patchwork-positive-vision-part-1/).
The portfolio-alignment diagnostic relates to the broad interpretation recorded
for [Killing the ghosts](https://graymirror.substack.com/p/killing-the-ghosts), not
a claim that all interests in the same share diverge with everything else fixed.

## Whole-world atomic composition

Do **not** call `execute` independently for each society in a shared world: that
would advance the physical model multiple times. A whole-world orchestrator must:

1. Copy its simulation and authorities together.
2. Finish all pre-decision changes to the copied world. Call `submit(...,
   world=copied_world)` on copied authorities, retaining returned Decision objects.
3. Obtain `approved_orders`, which validate command/franchise and add governance
   labor but neither step the world nor consume approval.
4. Commit a single shared physical/demographic transaction.
5. On success, `acknowledge` each approval and commit the surrounding copied state.
   On failure, discard the entire copy. Never acknowledge a rejected transaction.

`execute` is a convenience for one authority driving a full world tick. A physical
rejection leaves its approved decision available for retry only in the unchanged
world context; changing resources or advancing time requires resubmission. This is Python-level
simulation enforcement, **not** a sandbox against malicious callers editing
objects or bypassing this API and invoking `World.step` directly. Utility reports,
share ledgers, franchise enrollment, objective design and the successor candidate
set are declared inputs, not authenticated or endogenously derived political facts.
Economic/property-rights enforcement, voting-strategy learning and eligibility
contestation remain separate research work.

## Tests

Run `python -m unittest discover -s tests -p test_governance.py -v` from the project
root. Tests cover weighted versus resident outcomes, nonresident owners, objective
selection, unanimity/defaults, deterministic ties, minority records, validation,
command rejection, actor death, removal, vacancy, stock preservation, changed
franchise, foreign-world rejection, intervening tick/state changes, replay
rejection and physically infeasible proposal rollback.
