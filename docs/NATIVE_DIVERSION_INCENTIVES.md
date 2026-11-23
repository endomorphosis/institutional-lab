# Does a ruler gain from diverting one unit?

The [native block-protection experiment](NATIVE_BLOCK_PROTECTION.md)
tested payout priority with no diversion request. Here both priority
rules are exposed to the **same one-unit diversion request at tick 1**.
The later path is fully rerun: three jurisdictions, seven ticks,
four matched seeds in each of two environments, open/closed resident
mobility, ceilings 5/6/7, and audit off. Both arms keep the focal
one-unit rebate request throughout. Priority is either unchanged
or protects one complete four-unit claim block after the stipend.
The incumbent is fixed by identity at the first settlement,
before the request, and is followed even after leaving office or town.

The unit captured is not the incumbent's net gain. For the fixed
person, we add their stipend, diversion, resident rebate and cash
dividends from the **focal issuer**, less their explicit private tax
actually paid to that issuer. This measures selected cash flows,
not personal total food or utility. It omits other issuers, escrow
releases, movement fees, consumption, productive income, continuation
value and undistributed treasury. No results are conditioned on whether
diversion was paid or whether the incumbent moved. Journal events
and settlement markers reconcile, and an independent first-stage
calculation checks whether a request pays at all.

The numbers below sum request-minus-no-request contrasts for
the same eight seeds in each cell. Positive means the request
increases the stated outcome.

| Ceiling | Block protected? | Diversion paid (each gate) | Incumbent selected net, closed | Incumbent selected net, open |
|---:|:---|---:|---:|---:|
| 5 | No | +8 | +8 | −22 |
| 5 | Yes | 0 | 0 | 0 |
| 6 | No | +8 | 0 | +1 |
| 6 | Yes | +8 | +4 | 0 |
| 7 | No or yes | +8 | +8 | +6 |

At 5 with no protection, mobility flips the seven-tick sampled
cash contrast even though the one-unit initial diversion pays in
every arm. More tax collected from the fixed incumbent under open
mobility is the largest measured component; the focal jurisdiction
also records 14 additional gross departures across the eight pairs.
This is not a proof that exits caused that tax change independently
of the other model feedbacks. At 5 protection prevents the cash
first stage; it is institutional priority, not mobility discipline.

At 6 with mobility closed, protection does **not** stop diversion.
Without protection the request displaces the four-unit dividends,
including one unit of the incumbent's own title income, so the
incumbent's captured unit nets to zero. Protection keeps the
dividends but displaces the rebate. The incumbent loses some rebates
but not all, yielding +4 overall. Here a rule that protects
claimholders strengthens the measured private incentive to divert
relative to the unprotected rule, at residents' expense. At 7 the
priority rules have the same contrasts in these arms, not
necessarily in other openings or over a longer horizon.

Lean checks the signed gain inequality: losses in own title and
rebates and increases in taxes can offset captured funds and added
stipend. The [paired report](../validation/native_diversion_incentives/report.json)
retains the fiscal decomposition and gate interaction. The result
concerns a fixed request in this simulation, not a strategic
equilibrium, real migration, or a verified real-world incentive.

```sh
python -m validation.native_diversion_incentives.assay
python -m unittest discover -s empirical/tests -p test_native_diversion_incentives.py -v
```

**Follow-up:** The [fixed-incumbent stock audit](NATIVE_INCUMBENT_STOCK.md)
replays these same matched paths. Focal cash is not the incumbent's full food
balance: the cap-5 open-exit fiscal loss coexists with higher terminal private
food after other journal flows, meals and inherited net changes are counted.
