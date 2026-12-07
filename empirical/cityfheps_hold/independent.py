"""Re-run the hold comparison with tick-ordered cash entries."""
import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def check(ok):
    if not ok:
        raise ValueError("independent hold-clock check failed")


def documents(location):
    manifest = json.loads((HERE / "sources.json").read_bytes())
    fragments = {
        "voucher_2018": (
            "at the time of lease signing", "one month’s rent",
            "following lease signing, the incentive must be refunded",
            "nothing in this document creates a legally enforceable agreement or guarantee by hra",
        ),
        "osc_audit_2024": (
            "$45 million", "24,000 cityfheps landlords", "916 augmented cityfheps cases",
            "$1.7 million", "incorrect exit reason", "$2,467",
            "documentation that the recoupment process was initiated",
            "2021 policy bulletin related to the administration of the cityfheps program does not include this guidance",
        ),
        "dss_response_2025": (
            "how to refer a case for investigation and recoupment",
            "in july of 2024, a specific lease tag was added",
            "in a future release of current",
        ),
    }
    for key, pin in manifest.items():
        path = location / pin["local_name"]
        data = path.read_bytes()
        check((len(data), sha256(data).hexdigest()) == (pin["bytes"], pin["sha256"]))
        pages = []
        for number in pin["pdf_pages"]:
            n = str(number)
            pages.append(subprocess.check_output(
                ["pdftotext", "-layout", "-f", n, "-l", n, str(path), "-"],
                text=True))
        normalized = " ".join(" ".join(pages).lower().split())
        check(all(pattern in normalized for pattern in fragments[key]))


def ledger(case, upfront):
    w, k, i, x, branch, clock = case
    # Positive entries are credits to the landlord; debits carry negative signs.
    entries = [w]
    paid_initial = i if upfront else 0
    entries.append(paid_initial)
    held = sum(entries) >= k
    carry = k if held else 0
    entries.append(-carry)
    signed = held and branch != "no_sign"
    paid_signing = i if signed and not upfront else 0
    entries.append(paid_signing)
    moved = signed and branch == "move"
    face = 0 if moved else paid_initial + paid_signing
    entries.append(x)
    available = sum(entries)
    collected = 0
    if clock == "by_cutoff":
        # Settle the two ledgers one cash unit at a time until either binds.
        while collected < face and sum(entries) > 0:
            entries.append(-1)
            collected += 1
    return dict(initial=w, advance=paid_initial, held=held, cost=carry, signed=signed,
                signing=paid_signing, moved=moved, refund_face=face,
                recovery_cash=available, collected=collected, outstanding=face-collected,
                landlord_cash=sum(entries), public_net=paid_initial+paid_signing-collected)


def full_grid():
    ticks = (0, 1, 2, 4, 8)
    return product(ticks, ticks, (0, 1, 3, 6), (0, 1, 2, 5),
                   ("no_sign", "no_move", "move"), ("by_cutoff", "after_cutoff"))


def run(location):
    documents(location)
    report = json.loads((HERE / "report.json").read_bytes())
    totals = dict.fromkeys((
        "extra_holds", "extra_signings", "extra_moves", "fewer_moves",
        "common_signings", "same_ledger_after_common_signing",
        "advance_only_hold_failure_timely", "advance_only_hold_failure_timely_open",
        "advance_only_hold_failure_timely_fully_collected",
        "advance_only_hold_failure_late_cash_sufficient",
    ), 0)
    count = 0
    expected_witnesses = {
        "additional_move": [2, 4, 3, 0, "move", "by_cutoff"],
        "partial_refund": [2, 4, 3, 0, "no_move", "by_cutoff"],
        "fully_funded_but_late": [2, 4, 3, 2, "no_move", "after_cutoff"],
        "both_can_hold": [4, 4, 3, 0, "no_move", "by_cutoff"],
    }
    for case in full_grid():
        count += 1
        w, k, i, x, branch, clock = case
        s, a = ledger(case, False), ledger(case, True)
        for arm in (s, a):
            paid = arm["advance"] + arm["signing"]
            check(arm["landlord_cash"] + arm["cost"] == w + x + arm["public_net"])
            check(arm["refund_face"] == arm["collected"] + arm["outstanding"])
            check(arm["public_net"] == paid - arm["collected"])
            check(arm["landlord_cash"] >= 0)
        extra = int(a["held"]) - int(s["held"])
        check(extra == (w < k <= w + i))
        check(int(a["moved"]) - int(s["moved"]) == extra * (branch == "move"))
        totals["extra_holds"] += extra
        totals["extra_signings"] += extra * (branch != "no_sign")
        totals["extra_moves"] += extra * (branch == "move")
        totals["fewer_moves"] += s["moved"] and not a["moved"]
        if s["signed"]:
            check(a["signed"])
            totals["common_signings"] += 1
            timing_keys = {"advance", "signing"}
            if all(s[key] == a[key] for key in s.keys() - timing_keys):
                totals["same_ledger_after_common_signing"] += 1
        if extra and branch != "move":
            if clock == "by_cutoff":
                check(a["outstanding"] == max(k - w - x, 0))
                totals["advance_only_hold_failure_timely"] += 1
                suffix = "open" if w+x < k else "fully_collected"
                totals[f"advance_only_hold_failure_timely_{suffix}"] += 1
            elif w+x >= k:
                check(a["recovery_cash"] >= i and a["collected"] == 0)
                totals["advance_only_hold_failure_late_cash_sufficient"] += 1
    observed = json.loads((HERE / "observations.json").read_bytes())
    check(report == dict(grid_pairs=count, totals=totals, observations=observed,
                         witnesses={key: dict(case=case, signing=ledger(case, False),
                                              advance=ledger(case, True))
                                    for key, case in expected_witnesses.items()}))
    print("verified official PDF pins and bounded source excerpts")
    print(f"independent chronological replay: {count} matched points, {2*count} ledgers, "
          f"{len(expected_witnesses)} worked pairs")
    print(json.dumps(totals, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source-dir", type=Path, required=True)
    run(cli.parse_args().source_dir)
