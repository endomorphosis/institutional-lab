"""Sharp finite audit bounds when priority is observed only after extraction."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "validation/exit_priority_signal/report.json"
PIN = "21135cdaf2a6d8ffc0521fa7ea2c30a3e9c8dbf87287526a43e727f80baa4c09"
N, EXTRACT = 32, 4
HOLD = N - EXTRACT
GAIN, LOW_LOSS, HIGH_LOSS = 5, 2, 10
MODES = ("unrestricted", "weak", "strict")
SIGNS = ("negative", "zero", "positive")


def pinned_fixture(path=SOURCE):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("frozen priority-signal source mismatch")
    old = json.loads(raw)
    if old["source"]["gain"] != GAIN or old["source"]["losses"] != [LOW_LOSS, HIGH_LOSS]:
        raise ValueError("inconsistent receipt losses")
    row, = [r for r in old["rows"] if (r["p"], r["q"]) == ("1/4", "1")]
    chosen, = [m for m in row["maps"] if m["policy"] == [1, 0]]
    forced, = [m for m in row["maps"] if m["policy"] == [1, 1]]
    if row["optimal_maps"] != [[1, 0]] or F(chosen["exit_rate"]) * N != EXTRACT:
        raise ValueError("inconsistent chosen rule")
    expected = F((GAIN - LOW_LOSS) * EXTRACT, N)
    if F(chosen["gain"]) != expected or F(chosen["mean_loss_given_exit"]) != LOW_LOSS:
        raise ValueError("inconsistent selected gain")
    return F(forced["gain"])


def forced_net(m):
    return F((EXTRACT + m)*(GAIN - LOW_LOSS) +
             (HOLD - m)*(GAIN - HIGH_LOSS), N)


def cell(low, high, mode):
    if (type(low) is not int or type(high) is not int or low < 0 or high < 0
            or low + high > HOLD or mode not in MODES):
        raise ValueError("invalid restraint-audit counts or action assumption")
    step = HIGH_LOSS - LOW_LOSS
    upper = HOLD - high
    if mode != "unrestricted":
        # High-warning net = step*m - HOLD*(HIGH_LOSS-GAIN).
        upper = min(upper, (HOLD*(HIGH_LOSS-GAIN) - int(mode == "strict")) // step)
    if low > upper:
        return dict(low=low, high=high, m_range=None, gain_range=None, signs=[])
    gains = tuple(forced_net(m) for m in range(low, upper + 1))
    signs = [s for s, ok in zip(SIGNS, (gains[0] < 0, 0 in gains, gains[-1] > 0),
                                strict=True) if ok]
    return dict(low=low, high=high, m_range=[low, upper],
                gain_range=[str(gains[0]),str(gains[-1])], signs=signs)


def build():
    control = pinned_fixture()
    equal_m = N//2 - EXTRACT
    if forced_net(equal_m) != control:
        raise ValueError("equal-prior control does not match frozen fixture")
    modes = {}
    for mode in MODES:
        minimum_some = dict.fromkeys(SIGNS)
        worst_case = None
        rows = []
        for k in range(HOLD + 1):
            band = [cell(low,k-low,mode) for low in range(k + 1)]
            feasible = [row for row in band if row["signs"]]
            for row in feasible:
                if len(row["signs"]) == 1 and minimum_some[row["signs"][0]] is None:
                    minimum_some[row["signs"][0]] = k
            if worst_case is None and all(len(row["signs"]) == 1 for row in feasible):
                worst_case = k
            rows.extend(band)
        modes[mode] = dict(rows=rows, minimum_some=minimum_some, worst_case_audits=worst_case)
    return dict(source_sha256=PIN, observed=dict(
        windows=N, extractions=EXTRACT, restraints=HOLD,
        selected_gain=str(F(EXTRACT*(GAIN-LOW_LOSS),N)),exit_rate=str(F(EXTRACT,N)),
        loss_given_exit=str(F(LOW_LOSS))),
        controls=dict(equal_prior_m=equal_m,equal_prior_forced_gain=str(control)),modes=modes)


if __name__ == "__main__":
    print(json.dumps(build(), separators=(",", ":")))
