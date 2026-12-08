"""Enumerate literal window/payoff completions and every possible audit."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "exit_priority_signal" / "report.json"
PIN = "21135cdaf2a6d8ffc0521fa7ea2c30a3e9c8dbf87287526a43e727f80baa4c09"
SIGN_ORDER = ("negative", "zero", "positive")


def completion(m):
    # A canonical labeled tape is enough: all uninspected restraint
    # windows are interchangeable, and audits can select any subset.
    return [("low", True, 2)] * 4 + [
        ("high", False, 2 if i < m else 10) for i in range(28)
    ]


def net(receipt_loss):
    return 5 - receipt_loss


def accepted(tape, mode):
    if mode == "unrestricted":
        return True
    for warning in ("low", "high"):
        payoffs = [net(loss) for signal, _, loss in tape if signal == warning]
        choice = next(extract for signal, extract, _ in tape if signal == warning)
        advantage = sum(payoffs) if choice else -sum(payoffs)
        if advantage < 0 or (advantage == 0 and mode == "strict"):
            return False
    return True


def forced(tape):
    return Fraction(sum(net(loss) for _, _, loss in tape), len(tape))


def outcome(tape, low, high):
    remaining = [loss for _, extract, loss in tape if not extract]
    # Build an actual possible audit subset in the canonical tape.
    labels = [i for i, acuity in enumerate(remaining) if acuity == 2][:low]
    labels += [i for i, acuity in enumerate(remaining) if acuity == 10][:high]
    return len(labels) == len(set(labels)) == low + high


def sign(value):
    return SIGN_ORDER[1 + (value > 0) - (value < 0)]


def replay():
    assert sha256(SOURCE.read_bytes()).hexdigest() == PIN
    representative = completion(12)
    count = len(representative)
    performed = [loss for _, selected, loss in representative if selected]
    observed = dict(windows=count, extractions=len(performed),
                    restraints=count-len(performed),
                    selected_gain=str(Fraction(sum(map(net, performed)), count)),
                    exit_rate=str(Fraction(len(performed), count)),
                    loss_given_exit=str(Fraction(sum(performed), len(performed))))
    controls = dict(equal_prior_m=12, equal_prior_forced_gain=str(forced(representative)))
    modes = {}
    tapes = [(m, completion(m)) for m in range(29)]
    for mode in ("unrestricted", "weak", "strict"):
        rows = []
        minimum_some = dict.fromkeys(SIGN_ORDER)
        worst = None
        eligible = [(m, tape) for m, tape in tapes if accepted(tape, mode)]
        for n in range(29):
            possible_sign_counts = []
            for low in range(n + 1):
                high = n - low
                valid = [(m, forced(tape)) for m, tape in eligible if outcome(tape, low, high)]
                if not valid:
                    rows.append(dict(low=low, high=high, m_range=None, gain_range=None, signs=[]))
                    continue
                m, gains = zip(*valid)
                signs = [z for z in SIGN_ORDER if z in set(map(sign, gains))]
                rows.append(dict(low=low, high=high, m_range=[min(m), max(m)],
                                 gain_range=[str(min(gains)), str(max(gains))], signs=signs))
                possible_sign_counts.append(len(signs))
                if len(signs) == 1 and minimum_some[signs[0]] is None:
                    minimum_some[signs[0]] = n
            if possible_sign_counts and max(possible_sign_counts) == 1 and worst is None:
                worst = n
        modes[mode] = dict(rows=rows, minimum_some=minimum_some, worst_case_audits=worst)
    return dict(source_sha256=PIN, observed=observed, controls=controls, modes=modes)


def main():
    report = json.loads((Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"report.json").read_bytes())
    literal = replay()
    assert report.keys() == literal.keys()
    for key in literal:
        if key != "modes":
            assert report[key] == literal[key], (key, report[key], literal[key])
    assert report["modes"].keys() == literal["modes"].keys()
    totals = []
    for mode, expected in literal["modes"].items():
        actual = report["modes"][mode]
        assert actual.keys() == expected.keys()
        for k in ("minimum_some", "worst_case_audits"):
            assert actual[k] == expected[k], (mode, k, actual[k], expected[k])
        for a,b in zip(actual["rows"],expected["rows"],strict=True):
            assert a==b, (mode,a,b)
        totals.append(sum(bool(r["signs"]) for r in expected["rows"]))
    print(f"Literal audit passed: 29 completions, 1305 audit-mode rows, "
          f"{sum(totals)} feasible rows, exact sign cutoffs and equal-prior control.")


if __name__ == "__main__":
    main()
