"""Historical hold-voucher fixture and a synthetic landlord cash ledger."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
BRANCHES = ("no_sign", "no_move", "move")
CLOCKS = ("by_cutoff", "after_cutoff")
WITNESSES = {
    "additional_move": (2, 4, 3, 0, "move", "by_cutoff"),
    "partial_refund": (2, 4, 3, 0, "no_move", "by_cutoff"),
    "fully_funded_but_late": (2, 4, 3, 2, "no_move", "after_cutoff"),
    "both_can_hold": (4, 4, 3, 0, "no_move", "by_cutoff"),
}


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def verify_sources(directory):
    """Check exact sources and vocabulary on the pinned pages, not current law."""
    texts = {}
    for key, pin in read("sources.json").items():
        path = directory / pin["local_name"]
        data = path.read_bytes()
        if len(data) != pin["bytes"] or hashlib.sha256(data).hexdigest() != pin["sha256"]:
            raise ValueError(f"source pin mismatch: {path.name}")
        text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"],
                                       text=True, encoding="utf-8")
        pages = text.split("\f")
        texts[key] = " ".join(" ".join(pages[i-1].split()) for i in pin["pdf_pages"])
    expected = {
        "voucher_2018": (r"HRA-145 \(E\) 09/27/2018", r"at the time of lease signing",
                         r"equivalent of one month’s rent|equivalent of one month.s rent",
                         r"does not move into the apartment following lease signing",
                         r"the incentive must be refunded", r"nothing in this document creates"),
        "osc_audit_2024": (r"from January 2019 to March 2024", r"\$45 million",
                           r"24,000 CityFHEPS landlords", r"916 Augmented CityFHEPS cases",
                           r"\$1\.7 million", r"utilizing a shared code",
                           r"\$2,467", r"no.*documentation|not provided any supporting documentation"),
        "dss_response_2025": (r"Date: 5/28/2025", r"refer a case for investigation and recoupment",
                              r"specific lease tag was added", r"future release"),
    }
    for key, patterns in expected.items():
        for pattern in patterns:
            if re.search(pattern, texts[key], re.IGNORECASE) is None:
                raise ValueError(f"published fixture not found: {key}: {pattern}")
    return len(texts)


def ledger(w, k, i, x, branch, clock, pay_advance):
    if any(type(n) is not int or n < 0 for n in (w, k, i, x)):
        raise ValueError("cash inputs must be nonnegative integers")
    if branch not in BRANCHES or clock not in CLOCKS or type(pay_advance) is not bool:
        raise ValueError("unknown branch, clock or funding arm")
    prepayment = i if pay_advance else 0
    held = w + prepayment >= k
    cost = k if held else 0
    signed = held and branch != "no_sign"
    signing = i if signed and not pay_advance else 0
    moved = signed and branch == "move"
    face = 0 if moved else prepayment + signing
    cash = w + prepayment - cost + signing + x
    collected = min(face, cash) if clock == "by_cutoff" else 0
    return dict(initial=w, advance=prepayment, held=held, cost=cost, signed=signed,
                signing=signing, moved=moved, refund_face=face, recovery_cash=cash,
                collected=collected, outstanding=face-collected, landlord_cash=cash-collected,
                public_net=prepayment+signing-collected)


def pair(case):
    return {arm: ledger(*case, arm == "advance") for arm in ("signing", "advance")}


def cases():
    return itertools.product((0, 1, 2, 4, 8), (0, 1, 2, 4, 8), (0, 1, 3, 6),
                             (0, 1, 2, 5), BRANCHES, CLOCKS)


def build():
    totals = dict(extra_holds=0, extra_signings=0, extra_moves=0, fewer_moves=0,
                  common_signings=0, same_ledger_after_common_signing=0,
                  advance_only_hold_failure_timely=0,
                  advance_only_hold_failure_timely_open=0,
                  advance_only_hold_failure_timely_fully_collected=0,
                  advance_only_hold_failure_late_cash_sufficient=0)
    count = 0
    for case in cases():
        sign, early = pair(case).values()
        count += 1
        add = early["held"] and not sign["held"]
        totals["extra_holds"] += add
        totals["extra_signings"] += early["signed"] and not sign["signed"]
        totals["extra_moves"] += early["moved"] and not sign["moved"]
        totals["fewer_moves"] += sign["moved"] and not early["moved"]
        if sign["signed"] and early["signed"]:
            totals["common_signings"] += 1
            totals["same_ledger_after_common_signing"] += all(
                sign[k] == early[k] for k in ("moved", "refund_face", "recovery_cash",
                "collected", "outstanding", "landlord_cash", "public_net"))
        if add and not early["moved"] and case[-1] == "by_cutoff":
            totals["advance_only_hold_failure_timely"] += 1
            totals["advance_only_hold_failure_timely_open"] += early["outstanding"] > 0
            totals["advance_only_hold_failure_timely_fully_collected"] += early["outstanding"] == 0
        if add and not early["moved"] and case[-1] == "after_cutoff":
            totals["advance_only_hold_failure_late_cash_sufficient"] += (
                early["recovery_cash"] >= early["refund_face"])
    return dict(grid_pairs=count, totals=totals,
                witnesses={name: dict(case=list(case), **pair(case)) for name, case in WITNESSES.items()},
                observations=read("observations.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    opt = parser.parse_args()
    if opt.source_dir is not None:
        verify_sources(opt.source_dir)
    opt.output.write_text(json.dumps(build(), indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
