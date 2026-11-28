"""Sharp matched-marginal bounds for an additional economically dated claim loss."""

from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[2] / "validation/terminal_claim_threshold/report.json"
SOURCE_SHA256 = "03ecb65750114eef3b837fcd06612a74b97901a2f9cbe0a881d657f7d4024107"


def bounds(cash_gain, discount, terminal_tick, delay, face, p_loss, p_early):
    """Keep both marginals fixed; enumerate endpoints and the independence case."""
    if any(type(v) not in (F, int) for v in (cash_gain, discount, face, p_loss, p_early)):
        raise ValueError("exact inputs required")
    if any(type(t) is not int or t < 0 for t in (terminal_tick, delay)):
        raise ValueError("dates must be nonnegative integers")
    if not 0 <= discount <= 1 or face < 0 or not 0 <= p_loss <= 1 or not 0 <= p_early <= 1:
        raise ValueError("invalid amount, discount or probability")
    cash_gain, discount, face, p_loss, p_early = map(F, (
        cash_gain, discount, face, p_loss, p_early,
    ))
    lo = max(F(0), p_loss + p_early - 1)
    hi = min(p_loss, p_early)
    terminal_weight = discount ** terminal_tick
    late_discount = discount ** delay

    def joint(joint_early_loss):
        j = joint_early_loss
        terminal_loss = face * (j + (p_loss - j) * late_discount)
        return {
            "loss_early": j,
            "loss_late": p_loss - j,
            "no_loss_early": p_early - j,
            "no_loss_late": 1 - p_loss - p_early + j,
            "terminal_equivalent_loss": terminal_loss,
            "request_advantage": cash_gain - terminal_weight * terminal_loss,
        }

    latest, earliest = joint(lo), joint(hi)
    gain_min, gain_max = earliest["request_advantage"], latest["request_advantage"]
    slope = terminal_weight * face * (1 - late_discount)
    tie_intercept = ((cash_gain - terminal_weight * face * p_loss * late_discount) / slope
                     if slope else None)
    return {
        "loss_probability": p_loss,
        "early_probability": p_early,
        "joint_early_loss_bounds": [lo, hi],
        "request_advantage_bounds": [gain_min, gain_max],
        "opposite_strict_preferences_feasible": gain_min < 0 < gain_max,
        "joint_early_loss_at_tie_when_slope_positive": tie_intercept,
        "scenarios": {
            "minimum_early_loss_overlap": latest,
            "independent": joint(p_loss * p_early),
            "maximum_early_loss_overlap": earliest,
        },
    }


def report():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("terminal threshold report differs from the pinned input")
    conditions = json.loads(raw)["conditions"]
    audited_exit, = [row for row in conditions if row["audit_effective"] and row["exit_gate"]]
    discount, terminal_tick, delay = F(9, 10), 7, 4
    if len(audited_exit["request_minus_restraint_cash_by_tick"]) != terminal_tick:
        raise ValueError("unexpected timeline length")
    baseline, = [r for r in audited_exit["thresholds"] if F(r["discount"]) == discount]
    cash = F(baseline["dated_cash_gain"])
    if F(baseline["terminal_weight"]) != discount ** terminal_tick:
        raise ValueError("inconsistent discount origin")
    return {
        "scope": "Pinned simulated cash and synthetic loss schedules; not observed risk or behavior.",
        "baseline_report_sha256": SOURCE_SHA256,
        "dated_cash_advantage_before_loss": cash,
        "discount": discount,
        "early_economic_loss_exponent": terminal_tick,
        "late_economic_loss_exponent": terminal_tick + delay,
        "assumed_loss_amount_if_incurred": 1,
        "restraint_additional_loss_assumed": 0,
        "matched_marginal_experiment": bounds(cash, discount, terminal_tick, delay, 1, F(1, 4), F(1, 4)),
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2, default=str))
