"""Exact synthetic exit discipline with two matched, nonpooled cash deadlines."""

from fractions import Fraction
from itertools import product

from empirical.voucher_portability.legacy_transfer import CashReceipt, Deadline, diagnose


EARLY = Deadline(0, 10, 20, 1, 10000, 0, 6000, 10000, (
    CashReceipt("current", 8, "current_hap_funding", 8000),
    CashReceipt("legacy", 10, "legacy_recovery", 2000),
), True)
LATE = EARLY._replace(receipts=(EARLY.receipts[0], EARLY.receipts[1]._replace(usable_day=11)))
SCHEDULES = {"any_exit": (5, 2, 4, 1), "both_exit": (3, 2, 4, 2), "linear_only": (2, 2, 0, 1)}
EVENTS = tuple(product((0, 1), repeat=2))  # neither, C only, B only, both


def whole(x):
    return type(x) is int and x >= 0


def counts(n, b, c, joint):
    """Integer tickets in canonical event order; never assume independence."""
    if not all(map(whole, (n, b, c, joint))) or not n or max(b, c) > n:
        raise ValueError("use a positive ticket total and valid marginal counts")
    if not max(0, b+c-n) <= joint <= min(b,c):
        raise ValueError("infeasible joint early count")
    return n-b-c+joint, c-joint, b-joint, joint


def funded_paths():
    """Bind the simulated dates to the existing independently tested deadline ledger."""
    results = tuple(diagnose(w) for w in (LATE, EARLY))
    if any(r["status"] != "conditional_deadline_cash" for r in results):
        raise ValueError("closed deadline cash is not established")
    if results[0]["through_review"] != results[1]["through_review"]:
        raise ValueError("matched arms must have the same review receipts")
    return results


def compare(n, b, c, joint, gain, per_exit, fixed, trigger):
    """Incumbent acts once, knowing a joint law but not its realized ticket."""
    weights = counts(n,b,c,joint)
    if not all(map(whole,(gain,per_exit,fixed,trigger))) or trigger not in (1,2):
        raise ValueError("invalid stipulated payoffs or trigger")
    available = funded_paths()
    ready = tuple(r["at_due"]["cash_gap_for_due_cents"] == 0 for r in available)
    if ready != (False, True):
        raise ValueError("the late/early funded-route contrast did not reproduce")
    dist = [0,0,0]
    paths = []
    total_loss = 0
    for (early_b,early_c),w in zip(EVENTS,weights,strict=True):
        exits = [int(ready[early_b]),int(ready[early_c])]
        k = sum(exits)
        loss = per_exit*k + fixed*(k >= trigger)
        total_loss += w*loss
        dist[k] += w
        paths.append({"early_by_host":[early_b,early_c],"weight":w,"exits_if_extracting":exits,
                      "loss_if_extracting":loss})
    expected_loss = Fraction(total_loss,n)
    margin = gain - expected_loss
    fmt = lambda x: str(Fraction(x,n))
    return {"n":n,"early_marginal_counts":[b,c],"joint_early_count":joint,"path_rows":paths,
            "payoff_inputs":{"gain":gain,"per_exit":per_exit,"fixed":fixed,"trigger":trigger},
            "exit_count_probabilities_if_extracting":[fmt(x) for x in dist],
            "expected_exits_if_extracting":fmt(dist[1]+2*dist[2]),
            "probability_any_exit_if_extracting":fmt(dist[1]+dist[2]),
            "probability_both_exit_if_extracting":fmt(dist[2]),
            "expected_incumbent_loss_if_extracting":str(expected_loss),
            "extraction_advantage_vs_restraint":str(margin),
            "best_actions":["extract"] if margin > 0 else ["restrain"] if margin < 0 else ["extract","restrain"]}
