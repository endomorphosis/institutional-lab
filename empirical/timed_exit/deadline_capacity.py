"""Exact small-instance exit schedule bounds under one-use offer windows."""

from dataclasses import dataclass
import json


@dataclass(frozen=True)
class Applicant:
    earliest: int
    latest: int
    owner_loss: int


def identify(applicants: tuple[Applicant, ...], offers: tuple[int, ...], gain: int) -> dict:
    """Enumerate reachable admission sets, retaining a schedule for each set.

    Offers expire each tick. An applicant admitted once incurs an integer
    signed net loss; windows include both endpoints. Applicant order breaks
    residual ties in the policy comparators, not in the feasibility bound.
    """
    if type(offers) is not tuple or not 1 <= len(offers) <= 64:
        raise ValueError("Require 1 to 64 offer ticks")
    if any(type(n) is not int or not 0 <= n <= 48 for n in offers) or sum(offers) > 48:
        raise ValueError("Require at most 48 total offers")
    if type(applicants) is not tuple or len(applicants) > 12:
        raise ValueError("Require at most 12 applicants")
    if type(gain) is not int or not 0 <= gain <= 10**12:
        raise ValueError("Require a bounded nonnegative integer gain")
    for a in applicants:
        if (type(a) is not Applicant or type(a.earliest) is not int
                or type(a.latest) is not int
                or not 0 <= a.earliest <= a.latest < len(offers)
                or type(a.owner_loss) is not int or abs(a.owner_loss) > 10**12):
            raise ValueError("Invalid applicant window or signed net loss")

    # Key: already admitted applicants. Values are representative witnesses.
    # After each one-use offer, the future depends on this set, not on who
    # occupied which earlier offer: all eligible edges are fixed ex ante.
    states = {0: ()}
    policy_masks = {"fifo": 0, "earliest_deadline": 0}
    policy_paths = {k: [] for k in policy_masks}
    for tick, capacity in enumerate(offers):
        eligible = sorted((i for i, a in enumerate(applicants)
                           if a.earliest <= tick <= a.latest),
                          key=lambda i: (applicants[i].earliest, i))
        policy_orders = {"fifo": eligible,
                         "earliest_deadline": sorted(
                             eligible, key=lambda i: applicants[i].latest)}
        for _ in range(min(capacity, len(eligible))):
            nxt = states.copy()  # This offer may go unused.
            for mask, path in states.items():
                for i in eligible:
                    bit = 1 << i
                    if not (mask & bit) and (mask | bit) not in nxt:
                        nxt[mask | bit] = (*path, (tick, i))
            states = nxt
            for policy, order in policy_orders.items():
                for i in order:
                    bit = 1 << i
                    if not (policy_masks[policy] & bit):
                        policy_masks[policy] |= bit
                        policy_paths[policy].append((tick, i))
                        break

    def summarize(mask, path):
        loss = sum(applicants[i].owner_loss for i in range(len(applicants))
                   if mask & (1 << i))
        return dict(completions=mask.bit_count(), owner_loss=loss,
                    extraction_minus_restraint=gain-loss, assignments=[list(p) for p in path])

    rows = [summarize(mask, path) for mask, path in states.items()]
    throughput = max(row["completions"] for row in rows)
    at_maximum = [row for row in rows if row["completions"] == throughput]

    def extrema(group):
        return dict(min_loss=min(group, key=lambda row: row["owner_loss"]),
                    max_loss=max(group, key=lambda row: row["owner_loss"]))

    return dict(total_offers=sum(offers), maximum_completions=throughput,
                all_feasible=extrema(rows), at_maximum_completions=extrema(at_maximum),
                **{k: summarize(mask, policy_paths[k]) for k, mask in policy_masks.items()})


def witness():
    applicants = (Applicant(0, 4, 1), Applicant(1, 1, 6), Applicant(2, 4, 4))
    offers = dict(early=(0, 1, 1, 0, 1, 0), late=(0, 0, 1, 1, 1, 0))
    # This separate case isolates incidence conditional on equal throughput.
    incidence = (Applicant(0, 0, -2), Applicant(0, 0, 5))
    return dict(
        paired=dict(applicants=[vars(a) for a in applicants], gain=8,
                    cases={k: dict(offers=v, **identify(applicants, v, 8))
                           for k, v in offers.items()}),
        signed_incidence=dict(applicants=[vars(a) for a in incidence], gain=3, offers=(1,),
                              **identify(incidence, (1,), 3)),
    )


if __name__ == "__main__":
    print(json.dumps(witness(), indent=2, sort_keys=True))
