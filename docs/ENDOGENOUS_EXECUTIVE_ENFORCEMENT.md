# Executive enforcement without automatic obedience (v0.25)

**A detected violation is information, not a punishment. A legal successor is a claim, not actual control.** This opt-in integrated bridge replaces automatic executive sanctions with a resource-constrained executor decision. It is a narrow mechanism experiment, not a validated simulation of real societies.

## Run the integrated controls

```sh
python validation/v25_enforcement/run_integrated.py
python -m unittest tests.test_enforcement_bridge tests.test_enforcement_game -v
```

The runner saves `validation/v25_enforcement/integrated_trajectories.json`: six seeded **four-full-tick** trajectories, real account/journal records, legal claims, actual controller, treasury custody, all-history executor best responses, and food conservation. It also compares complete disabled-mode reports against repository revision `977beb2716659e236f3f4354164b15d157da8bc4` for seeds 0, 4, and 18 over eight ticks. No report fields are excluded. Imports use isolated Python processes and verified checkout module paths. From a non-git validation copy, pass `--source-repo /path/to/the/git/checkout` for the baseline archive. The runner uses Python 3.10-compatible validated archive extraction.

For a read-only reanalysis of the saved trajectories, see the [enforcement trace audit](ENFORCEMENT_TRACE.md). It separates due audit episodes, observed execution, and follow-up of the named successor’s actual office and treasury custody.

The cases are:

| Case | Deliberate condition | Expected outcome |
|---|---|---|
| No executor | Audit exists but nobody can implement it | Incumbent remains; dispute persists |
| No accessible budget | Named executor cannot finance the operation | Incumbent remains despite nominal superior force |
| Funded refusal | Executor has funds and force but dislikes enforcement | Incumbent remains |
| Lawful transfer | Funded, superior-force executor prefers installation over capture | Designated successor actually takes office |
| Actual diversion | Explicit funded diversion generates its own audit, then a willing executor acts | Successor takes office after detection delay |
| Successor capture | Same initial transfer; subsequent explicit preference stress favors capture | Executor captures the successor's office; control persists |

Five trajectory cases explicitly initialize a detected-audit claim; they test enforcement and persistence, not generation of the original violation/detection. The sixth configures actual explicit diversion → detected pending claim → funded transfer, with no injected audit. A separate integration test covers actual diversion without an executor and verifies that detection alone does not remove the incumbent.

Funding is an explicitly declared initial transfer of existing resident food, not newly created assets. The capture stress changes scenario preferences; it does not claim that this preference change evolved or was measured. Capabilities, costs and preferences in every case are synthetic assumptions.

## What actually changes in the integrated engine

Enable `IntegratedConfig(endogenous_enforcement=True)` or pass that argument to `build_integrated_world`. Configure a jurisdiction with `world.configure_enforcement(...)`. The pivotal executor is **selected by scenario**, not derived from a solved coalition-formation model.

The bridge intercepts both automatic executive-sanction paths:

1. Inherited ordinary-governance diversion/fine/removal is disabled through an overridable accountability hook. Explicit integrated diversion actions become the only modeled executive diversion action in this mode.
2. An integrated detected diversion creates a pending claim. It no longer directly removes the executive or imposes an enforceable office ban.

Inherited paid-resistance responses, mobilization/replacement and automatic institutional-copy appointments are disabled in this mode, avoiding two competing authority engines. Legacy extraction, grievance learning and other explicitly listed mechanisms remain.

Once per jurisdiction per tick, at cash closeout, a living capable resident executor chooses **stand down, execute the order, or capture office**. Both coercive actions are possible after either information history. `harm` here means a **due detected audit, potentially lagged**; `comply` means **no due signal**, not omniscient knowledge of actual innocence. Executing an order with no due signal is reported as coercive installation, not proof of legal authorization.

- Costs must be affordable from the executor's current personal surplus, preserving a two-food buffer. Neither future fines nor the opposing incumbent's treasury can finance the operation.
- Optional sponsor payments are actual transfers before the decision. A recipient can keep payment and refuse: payment is not a magically enforceable loyalty contract. Sponsor choice itself remains stipulated.
- Success requires strictly greater usable force than the incumbent's. Ties preserve incumbency. This deterministic comparison is a declared physical resolver, **not a calibrated battle model**.
- Actual force depends on an available living capable actor, not an institutional label. A current conflict-displaced actor cannot also supply executive-enforcement capacity. Committed actors cannot supply a second enforcement contest that tick.
- This uses the engine's separately declared bounded political round, not a second production shift or calibrated human time budget.
- Actual seizures are capped by accessible ruler surplus. A successful lawful-installation action requires a living adult resident successor distinct from the executor and incumbent. Capture installs the executor. No subsequent successor immunity is granted.
- Actual office and treasury custody change only after successful coercion in this slice. Unresolved legal claims persist; vacancies after death/exit remain unresolved because succession bargaining is not implemented.

All tied best responses at **both** information histories are logged. The simulator chooses `stand_down`, then `execute_order`, then `capture_office` among ties; this disclosed selection is not evidence of a unique or robust equilibrium.

## What is and is not established

The exact standalone game enumerates pure Nash and subgame-perfect profiles for its declared small action/strategy space. The bridge evaluates executor best responses conditional on an externally supplied executive action and current state. It **does not make the entire demographic economy a solved Nash or subgame-perfect equilibrium**. In particular, actor selection, sponsor decisions and scenario preferences are not optimized jointly.

Repeated trajectories establish only what happens under these inputs and this decision rule. Political durability can coexist with oppression or low welfare. Neither four-tick survival nor favorable one-shot incentives establish social stability generally. An ESS claim would require a specified population, fitness/transmission process and invasion test or proof; none is supplied here.

Remaining conditional mechanisms include ordinary treasury distributions/property custody, taxation, opening finance, extraction, border restrictions, admission and resource regulation. Closing taxes explicitly report assessed amounts, collectible surplus and collected amounts as an **automatic conditional collection assumption**, not solved coercive tax capacity. Other omissions include counteroffers, multi-executor coalition coordination, voluntary resignation, endogenous weapons/training, and contested vacancy succession. These omissions prevent calling the opt-in mode fully endogenous enforcement or a realistic calibrated society.

Nothing here proves that every monarchy or plutocracy fails. It makes successful constraint, costly refusal and capture different possible outcomes of explicit conditions rather than properties assigned by institutional names.
