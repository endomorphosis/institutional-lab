# Is the funding still there when a household moves?

The [sponsored admission fixture](SPONSORED_BOUNDARY_ADMISSION.md)
requires a named payer and a funded route. A successful quote alone
doesn't protect that money against a competing claim before arrival.
This follow-up compares an unsecured quote with an actual earmark
on the same immutable public ledger. It does not alter native mobility.

At tick zero a confirmed sponsor can put the authorized public charges
in separate per-payer accounts. Free bank balances cannot spend that
cash; neither the household nor the host receives it at that point.
The hold is live until, but not at, its expiration tick. At completion,
route authorization, the household's private fee, and the host's
physical capacity are still rechecked. The held funds pay the service
and intake exactly once. If the hold is cancelled or expires, its
balance goes back to the banks that put it up. Expiration is applied
when the caller advances the fixture clock, not by a background process.

## Matched comparison

In both payer modes there are four units of total public costs and
one unit of headroom beyond the pledge in the chosen payer's bank.
The very same competing request is attempted between quote and
arrival. Both arms have the same arrival deadline. At tick one:

| Competing request | Unsecured quote | Earmarked cash |
|---:|---|---|
| 0 | Admission completes | Admission completes |
| 1 | Both requests paid | Both requests paid |
| 2 | Competing request paid; admission cannot fund | Competing request rejected; admission completes |

At tick two the quote is no longer exercised in either arm. The
held funds return to their payers, but a reusable competing request
is **not** retroactively retried. In particular, the two-unit draw
could have happened in the unsecured arm and is forgone in the held
arm even though no one moves. The commitment protects one use of
cash at the cost of restricting others; it creates no resources.

The [24-cell report](../validation/sponsored_admission_hold/report.json)
compares two payer assignments, quote versus real earmark, arrival
before or at expiration, and three competing requests. An independent
accounting oracle checks each bank, both spending sinks and household
location. Additional tests cover stale operations, repeated actions against
terminal records, clock monotonicity, and failure when an independently
authorized move fills the host's unreserved seats. Lean proves the
cash threshold and the algebra of exact refund after a valid competing
draw, not a full formal refinement of the Python fixture.

This is a single in-process, single-hold accounting example. There are
no reservations of physical slots, enforceable signatures, distributed
transactions, strategic commitments, or empirical parameter estimates.
The comparison shows why a paper promise can overstate effective exit
access, but does not show what households or institutions would choose.

Replay: `python -m validation.sponsored_admission_hold.assay`.
