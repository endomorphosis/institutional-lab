# Financing the same exit grant changes who can move

An exit grant can improve a household's ability to move while weakening a
different margin: the paying jurisdiction's ability to admit incoming
households. To separate grant targeting from the source of funds, compare
three arms on the same 48 post-settlement, pre-migration states used for the
[readiness factorial](MIGRATION_READINESS_FACTORIAL.md):

1. **No transfer.** Continue the simulator without intervention.
2. **Outside match.** Credit the exact grants that the origin treasuries
   could finance under the rule below. An outside escrow supplies each unit.
3. **Origin treasury.** Credit exactly the same people and amounts, but
   debit each donor's actual origin treasury. No outside food is introduced.

Only the unassisted arm continues to the next tick. Each intervention restarts
from that tick's unassisted state, so the results cannot be summed as a
persistent policy budget or as unique people followed under a new policy.

## Rule and accounting

At each opening, select households with at least one positive margin in the
[matched-class score audit](OPENING_EXIT_OPPORTUNITY.md). A positive model
margin is not observed willingness. In ascending origin/guardian order,
offer the transfer needed to reach the rule's private targets: an arrival
meal buffer for each member, and that buffer plus the transport fee for
the adult.
Skip a household if no grant is needed or its full grant exceeds the
remaining budget. No partial grant, no reranking on treatment outcomes.
Each bank can pay at most eight food units and cannot spend below the fixed
treasury reserve plus the next governance food amount. This floor does not
also reserve food for current residents' meal shortfalls, which are part of
the engine's destination admission check.

The treatment uses actual food balances after ordinary settlement, not
revenue estimates or an unfunded promise. Separate balanced journals record
every debit and credit. The treasury arm conserves total world stock at the
transfer; the external arm adds precisely the outside endowment to the
world's inventory baseline. Pre-request private balances and credits match
exactly between funded arms. Neither arm changes any completed governance
receipt, capacity, technology, score history, migration rule, or queue
order. Migration then uses the native engine, including evolving roster
and admission checks. No RNG is used by either migration phase, and every
post-transfer food loss during that phase is an actual transport debit.

## Retained results

| Funding source | Household moves | Person-moves | Payee person-moves | Public-liquidity rejections |
|---|---:|---:|---:|---:|
| None | 63 | 83 | 0 | 105 |
| Outside match | 80 | 106 | 5 | 89 |
| Origin treasuries | 67 | 91 | 5 | 113 |

Both funded arms credited 18 food units to 11 person-phase payees across
10 phases, with bank-equivalent burdens of 1, 10 and 7 in the three sites.
The outside match yielded **23** more person-moves than baseline; treasury
funding yielded **8**. Switching from outside to treasury funding therefore
removed 15 person-moves and changed destination for 10 others, despite the
identical private grants. In 23 household-destination pairs that committed
under outside matching, the treasury arm requested that same route but
received a first rejection labeled `admission:current_public_liquidity`.
These are route-phase counts, not 23 entirely prevented household moves;
some households took other destinations. Five payee person-phases moved in each funded arm; equal totals do not by
themselves establish that the same people made the same journeys.

The exact funding-source contrast is causal within these paired one-phase
model branches. This does not establish which particular refusal was
directly caused by the treasury debit rather than by earlier moves or
changing resident shortfalls. The shortfall budget is a rule, not measured
government capacity. This experiment is not a persistent treasury reform,
a welfare or regime ranking, or an empirical estimate. It complements, but
does not replace, the [finite outside-escrow policy](BUDGETED_MIGRATION_POLICY.md).

```sh
python -m validation.treasury_exit_readiness.assay
python -m validation.treasury_exit_readiness.independent_review
python -m unittest discover -s empirical/tests -p test_treasury_exit_readiness.py
```

The retained report gives a digest of each complete phase trace. The
independent recount reads raw transfer receipts and migration events rather
than reusing the primary summary code. It checks matched payee credits,
bank debits, movements, destination changes and public-liquidity rejections.
