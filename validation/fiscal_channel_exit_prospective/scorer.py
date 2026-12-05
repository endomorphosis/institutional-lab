"""Validate and score an already-produced fiscal/exit trace; never run a world."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re

from .protocol import (CELLS, ENVS, FACTORS, HERE, REGIMES, canonical, ordered_keys,
                       preflight, pretty, score_cells)

TRACE_SCHEMA = "institutional-lab/fiscal-channel-exit-trace/v1"
DESIGN_SHA = "ed6134ba16c31c8609645b6efc5ad7b36668d59abc3650e401ebdd47d0845047"
PREFLIGHT_SHA = "660fa8c025bea085408b77f626e1a8c48385d0984d24965f599dd2fb9c38e53a"
PHASE_TICK, MATURITY, FLOOR, FEE = 4, 2, 6, 1
SITES = (0, 1, 2)
CONTACT_EXPIRY = "political_contacts_expired_after_migration"
OPENING_FIELDS = {"key", "people", "banks", "executives", "current_regimes",
                  "opening_rng_sha256", "observation_sha256"}
ARM_FIELDS = {"key", "opening_sha256", "roles", "requests", "journal",
              "native_events", "closing_people", "closing_banks", "transport_food",
              "closing_rng_sha256", "observation_sha256"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(data):
    return sha(canonical(data))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def is_int(n):
    return type(n) is int and n >= 0


def is_sha(s):
    return isinstance(s, str) and re.fullmatch(r"[0-9a-f]{64}", s) is not None


def same(actual, expected, context):
    # Canonical equality distinguishes booleans/floats from integers.
    require(canonical(actual) == canonical(expected), context)


def get_design():
    data = (HERE / "design.json").read_bytes()
    receipt = (HERE / "preflight.json").read_bytes()
    require(sha(data) == DESIGN_SHA and sha(receipt) == PREFLIGHT_SHA, "changed freeze")
    design = json.loads(data)
    require(pretty(preflight(design)).encode() == receipt, "changed design inputs")
    return design


def people_index(rows, *, opening):
    fields = {"pid", "site", "food"} | ({"age"} if opening else set())
    require(type(rows) is list, "people must be a list")
    result = {}
    for row in rows:
        require(type(row) is dict and set(row) == fields and all(is_int(v) for v in row.values())
                and row["site"] in SITES, "invalid living person record")
        pid = row["pid"]
        require(not result or pid > next(reversed(result)), "people must be unique in PID order")
        result[pid] = row
    return result


def opening_index(row, key):
    require(type(row) is dict and set(row) == OPENING_FIELDS, "wrong opening fields")
    same(row["key"], key, "wrong or reordered baseline key")
    banks, executive, regimes = (row[k] for k in ("banks", "executives", "current_regimes"))
    require(type(banks) is list and len(banks) == 3 and all(is_int(n) for n in banks),
            "wrong bank roster")
    require(type(executive) is list and len(executive) == 3
            and all(x is None or is_int(x) for x in executive), "wrong executive roster")
    require(type(regimes) is list and len(regimes) == 3
            and all(r in REGIMES for r in regimes), "wrong current-regime roster")
    require(all(is_sha(row[k]) for k in ("opening_rng_sha256", "observation_sha256")),
            "invalid opening digest")
    return people_index(row["people"], opening=True)


def expected_transfers(people, banks, executive, site, joint, rail):
    """Reconstruct ordered requests and a supplemental-only bank journal."""
    adults = {p for p, row in people.items() if row["site"] == site and row["age"] >= MATURITY}
    others = adults - {executive}
    eligible = executive in adults and len(others) >= 2
    payee = min(others, key=lambda p: (people[p]["food"], p)) if eligible else None
    alternate = min(others - {payee}) if eligible else None
    requester = executive if eligible else None
    roles = dict(native_executive=executive, eligible=eligible, requester=requester,
                 custodian=requester, standing_payee=payee, alternate_approver=alternate,
                 approver=(requester if joint else alternate))
    requests, journal = [], []
    remaining = banks[site]
    for name, recipient, amount, allowed in (("standing", payee, 2, joint or rail),
                                              ("discretionary", requester, 1, joint)):
        status = ("ineligible" if not eligible else "unauthorized" if not allowed else
                  "unfunded" if remaining - FLOOR < amount else "paid")
        paid = amount if status == "paid" else 0
        requests.append(dict(kind=name, recipient=recipient, amount=amount, status=status,
                             bank_before=remaining, bank_after=remaining - paid, paid=paid))
        if paid:
            journal.append(dict(tick=PHASE_TICK, source=f"bank:{site}", destination=f"person:{recipient}",
                                amount=paid, cause=name))
        remaining -= paid
    return roles, requests, journal


def replay(people, food, events, exit_on):
    """Reconstruct closing sites and person fees from native ordered commits."""
    sites = {pid: row["site"] for pid, row in people.items()}
    moved, fees, demands = set(), 0, Counter()
    require(type(events) is list, "native events must be ordered")
    if not exit_on:
        same(events, [dict(tick=PHASE_TICK, event="migration_closed", reason="exit_prohibited")],
             "exit-off has unexpected native events")
        return sites, moved, fees, demands
    after_commit = False
    for event in events:
        require(type(event) is dict and type(event.get("tick")) is int and event["tick"] == PHASE_TICK,
                "wrong native event tick")
        kind = event.get("event")
        if kind == CONTACT_EXPIRY:
            require(after_commit and is_int(event.get("edges")) and event["edges"] > 0,
                    "invalid post-move contact event")
            after_commit = False
            continue
        after_commit = False
        require(kind in ("migration_committed", "migration_rejected", "migration_no_application"),
                "unknown exit-on native event")
        household, origin = event.get("household"), event.get("origin")
        require(type(household) is list and bool(household)
                and is_int(origin) and origin in SITES
                and all(is_int(p) and sites.get(p) == origin and p not in moved for p in household)
                and len(set(household)) == len(household), "invalid native household or origin")
        if kind != "migration_no_application":
            dest = event.get("destination")
            require(is_int(dest) and dest in SITES and dest != origin, "invalid native destination")
        if kind != "migration_committed":
            reason = event.get("reason")
            require(isinstance(reason, str) and bool(reason), "missing native rejection reason")
            if kind == "migration_rejected":
                require(event.get("accepted") is False, "invalid native rejection status")
            demands[kind, reason] += 1
            continue
        require(event.get("accepted") is True and event.get("reason") == "accepted",
                "invalid native commit status")
        due = sum(people[p]["age"] >= MATURITY for p in household) * FEE
        same([event.get(k) for k in ("movement_fee_per_adult", "food_cost", "public_resources_moved")],
             [FEE, due, 0], "invalid native cost")
        before = {str(p): food[p] for p in household}
        parts, remaining = [], due
        for p in household:
            part = min(max(0, food[p] - 2), remaining)
            if part:
                parts.append([p, part])
                food[p] -= part
                remaining -= part
            sites[p] = dest
        require(remaining == 0 and sum(food[p] for p in household) >= 2 * len(household),
                "unfunded native move")
        same(event.get("payment_sources"), parts, "wrong native payment sources")
        same(event.get("portable_food_before"), before, "wrong native stock before move")
        same(event.get("portable_food_after"), {str(p): food[p] for p in household},
             "wrong native stock after move")
        fees += due
        moved.update(household)
        after_commit = True
    return sites, moved, fees, demands


def arm_counts(arm, key, baseline, people):
    require(type(arm) is dict and set(arm) == ARM_FIELDS, "wrong arm fields")
    same(arm["key"], key, "wrong or reordered arm key")
    require(arm["opening_sha256"] == digest(baseline), "different shared opening")
    require(arm["closing_rng_sha256"] == baseline["opening_rng_sha256"]
            and arm["observation_sha256"] == baseline["observation_sha256"],
            "RNG or prior observations changed")
    _, _, _, site, joint, rail, exit_on = key
    banks = baseline["banks"].copy()
    roles, requests, journal = expected_transfers(people, banks, baseline["executives"][site], site, joint, rail)
    for field, expected in (("roles", roles), ("requests", requests), ("journal", journal)):
        same(arm[field], expected, "wrong supplemental " + field)
    food = {pid: row["food"] for pid, row in people.items()}
    for request in requests:
        paid = request["paid"]
        if paid:
            banks[site] -= paid
            food[request["recipient"]] += paid
    sites, moved, fees, demands = replay(people, food, arm["native_events"], exit_on)
    same(arm["closing_banks"], banks, "bank reconciliation failed")
    same(arm["transport_food"], fees, "transport sink reconciliation failed")
    closing = people_index(arm["closing_people"], opening=False)
    same(closing, {p: dict(pid=p, site=sites[p], food=food[p]) for p in people},
         "native living closing roster or private stock disagrees with replay")
    focal = {p for p, row in people.items() if row["site"] == site}
    counts = Counter(focal_opening_people=len(focal), focal_alive_away=len(moved & focal),
                     nonfocal_moves=len(moved - focal), transport_food=fees,
                     eligible_openings=int(roles["eligible"]), empty_openings=int(not focal), openings=1)
    for request in requests:
        name = request["kind"]
        counts[name + "_food"] += request["paid"]
        counts[name + "_authorized"] += int(request["status"] in ("unfunded", "paid"))
        for status in ("ineligible", "unauthorized", "unfunded", "paid"):
            counts[f"{name}_{status}_openings"] += int(request["status"] == status)
        counts[name + "_paid_recipient_moves"] += int(bool(request["paid"]) and request["recipient"] in moved)
    return counts, demands


def check_controls(arms):
    def fingerprint(arm):
        return canonical([arm[k] for k in ("native_events", "closing_people", "closing_banks",
                                            "transport_food", "closing_rng_sha256")])
    for exit_on in (False, True):
        left, right = (arms[True, rail, exit_on] for rail in (False, True))
        same(left["journal"], right["journal"], "joint standing-channel control: payment parity failed")
        require(fingerprint(left) == fingerprint(right), "joint standing-channel control: native parity failed")
        no_payment = [arm for key, arm in arms.items() if key[2] == exit_on and not arm["journal"]]
        require(len({fingerprint(arm) for arm in no_payment}) <= 1, "unpaid native parity failed")


def summarize(keys, counted):
    by_cell = {(r, k): (Counter(), Counter()) for r in REGIMES for k in CELLS}
    for key in keys:
        _, _, placement, site, *factors = key
        totals, reasons = by_cell[placement[site], tuple(factors)]
        a, b = counted[key]
        totals.update(a)
        reasons.update(b)
    detail, contrasts = {}, {}
    for regime in REGIMES:
        cells, rows = {}, []
        for k in CELLS:
            totals, reasons = by_cell[regime, k]
            n, d = (totals[f] for f in ("focal_alive_away", "focal_opening_people"))
            cells[k] = (n, d)
            rows.append(dict(factors=dict(zip(FACTORS, k)), counts=dict(totals),
                             rate=str(Fraction(n, d)) if d else None,
                             native_screening=[dict(event=event, reason=reason, count=count)
                                               for (event, reason), count in sorted(reasons.items())]))
        contrast = score_cells(cells) if cells[CELLS[0]][1] else None
        contrasts[regime] = contrast
        detail[regime] = dict(cells=rows, interaction=str(contrast) if contrast is not None else None)
    neo = contrasts[REGIMES[0]]
    return dict(regimes=detail, neo_minus={
        r: str(neo - contrasts[r]) if neo is not None and contrasts[r] is not None else None
        for r in REGIMES[1:]})


def score_trace(trace):
    design = get_design()
    keys = ordered_keys(design)
    base_keys = tuple(dict.fromkeys(k[:3] for k in keys))
    require(type(trace) is dict and set(trace) == {"schema", "design_sha256", "openings", "arms"}
            and trace["schema"] == TRACE_SCHEMA and trace["design_sha256"] == DESIGN_SHA, "wrong trace identity")
    require(type(trace["openings"]) is list and len(trace["openings"]) == len(base_keys)
            and type(trace["arms"]) is list and len(trace["arms"]) == len(keys), "incomplete trace coverage")
    bases = {k: (row, opening_index(row, k)) for k, row in zip(base_keys, trace["openings"])}
    groups, counted = {}, {}
    for key, arm in zip(keys, trace["arms"]):
        counted[key] = arm_counts(arm, key, *bases[key[:3]])
        groups.setdefault(key[:4], {})[key[4:]] = arm
    for arms in groups.values():
        check_controls(arms)
    return dict(schema="institutional-lab/fiscal-channel-exit-score/v1",
                trace_canonical_sha256=digest(trace), pooled=summarize(keys, counted),
                blocks=[dict(environment=env, seed=seed,
                             results=summarize([key for key in keys if key[:2] == (env, seed)], counted))
                        for env in ENVS for seed in design["seeds"]],
                scope="One-phase synthetic response; no IID, welfare, regime ranking or empirical claim.")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="Existing UTF-8 JSON trace; never creates a trace")
    args = parser.parse_args()
    trace = json.loads(args.trace.read_bytes(), object_pairs_hook=unique_object)
    print(pretty(score_trace(trace)), end="")


if __name__ == "__main__":
    main()
