# Independent strategic-layer audit

Date: 2026-10-29. Scope: `strategic.py` with inherited conflict/resource engines,
independent mechanism tests, and the human-dynamics interpretation boundary.
This is not a full-program proof or an empirical validation certificate.

## Verified

- `tests/test_strategic_audit.py`: **26 tests pass**, both normal Python and
  `python -O`. Logs: `v06-independent-audit-tests.log` and
  `v06-independent-audit-optimized.log`.
- `python validation/v06_audit_fuzz.py`: **120 worlds / 5,400 ticks pass**.
  `v06-audit-fuzz.json` retains every configuration, source hashes and activation
  totals. The runner fails if audited sources change while it runs.
- Final audited `strategic.py` SHA-256:
  `9795d8a178a7729ef23e1f96cd0dea814404eb208259af392071a3f15a4d9309`.

Coverage includes disabled-layer physical/social-history parity, reproducible
events, pure diagnostic forecasts, information noise separated from actual battle
odds, unchanged assessment-draw consumption between noise settings, opportunity
costs, ancestry-renaming invariance, franchise and majority semantics, nonresident
owners, compulsory levies and unaffordable-funding atomicity, bilateral agreement
rejection, escrow conservation and one-time expiry, real treaty breach, unchanged
reputation on treaty signing, credit issuance/repayment/default/partial repayment,
debtor and creditor deaths, adult-only credit, disabled learning, newborn-safe
policy imitation, and the private/public incidence of foregone production.

The stress profiles include ordinary behavior, viable private production,
high-aggression/breach, unaffordable costs, and costless short-lived commitments
across three ecologies and eight seeds. They intentionally activate edge cases;
their frequencies are not estimates of human conflict or financial behavior.

## Issues resolved during review

- Disabled reports no longer add zero ledger keys that defeated exact parity.
- Foregone public production is not silently charged as the soldier's entire
  private lost wage. Private loss and an equal-resident public shadow claim are
  distinct; the latter remains an explicit approximate allocation expectation.
- Newborns without a first meal no longer depress the nutrition signal used for
  strategic policy copying.
- Hungry children are not automatically assigned credit contracts. Adult borrower
  acceptance remains assumed, and repayment is automatic from surplus.
- Experiment treatments no longer vary inactive raid-opportunity parameters.
  Noise-free-signal naming avoids falsely claiming perfect learned beliefs.
- Superseded v0.5 limitations are retained separately in active v0.6 reports rather
  than claiming that new treaties or ideological preferences do not exist.

## Important residual assumptions, not defects concealed by passing tests

No calendar or demographic calibration is established. Maturity, age-limit death,
starvation and reproduction use abstract tick rules; the behavioral allele is not
a human genome. There is one food/biomass commodity, no general market, and no
empirically estimated ideology or political utility model.

Public authorization is not unanimous consent: residents can be levied despite
not belonging to the voting franchise. Conversely, every selected soldier can
veto a raid, excluding conscription. Treasuries are protected from plunder;
deposits have an incorruptible custodian. Both matter for regime comparisons.
Private/social payoff, solidarity and public-allocation expectations are distinct
but stipulated. Exact current signals can still produce history-biased forecasts.

Credit default from poverty or death affects shared aid reputation despite
automatic repayment: this is a modeled stigma coupling, not evidence of deceit or
a solved strategic-default problem. Claims and collateral preserve accounting;
that does not make the credit or treaty design empirically realistic.

See `docs/HUMAN_DYNAMICS_VALIDATION.md` for checked primary sources, separate
evidence levels, a falsifiable stylized-pattern agenda and a held-out calibration
plan. Learning, finite-run survival, a plausible pattern, and internal political
rankings do not establish equilibrium, evolutionary stability, predictive realism
or historical causal superiority.
