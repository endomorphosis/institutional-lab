"""Bound frozen diversion payoffs when only cutoff mean and variance agree."""

from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "diversion_prefix_clock/report.json"
SHA = "03a5d5e5cf21c0ad521e72bace4ff53480721f09fd3d98985bd6c80a5486779a"
SCALE = 200000
# Integer coefficients constant, linear, quadratic, for bounds times SCALE.
LOW = (-1136356, 470691, -46413)
HIGH = (462020, -311175, 49155)
LOW_WITNESS = {3: F(1, 3), 4: F(1, 2), 6: F(1, 6)}
HIGH_WITNESS = {1: F(1, 12), 4: F(2, 3), 5: F(1, 4)}
DISCOUNT = F(9, 10)


def discounted_prefixes(receipts, discount):
    return [sum(c * discount**t for t, c in enumerate(receipts[:h]))
            for h in range(1, len(receipts) + 1)]


def certificate(scores, coefs, witness, *, lower):
    if len(scores) != 7 or any(not 1 <= h <= 7 or p < 0 for h, p in witness.items()):
        raise ValueError("expected a law on the seven retained cutoffs")
    moments = tuple(sum(p * h**k for h, p in witness.items()) for k in range(3))
    if moments != (1, 4, 17):
        raise ValueError("cutoff law must have mass one, mean four and variance one")
    a, b, c = coefs
    q = [F(a + b * h + c * h*h, SCALE) for h in range(1, 8)]
    orientation = 1 if lower else -1
    if any(orientation * (s - bound) < 0 for s, bound in zip(scores, q, strict=True)):
        raise ValueError("quadratic is not a pointwise bound")
    endpoint = (a + 4*b + 17*c) / F(SCALE)
    if endpoint != sum(p * scores[h-1] for h, p in witness.items()):
        raise ValueError("witness does not attain the moment bound")
    return {
        "scaled_quadratic": list(coefs),
        "expected_increment": endpoint,
        "attaining_cutoff_law": witness,
    }


def build(data):
    digest = sha256(data).hexdigest()
    if digest != SHA:
        raise ValueError("expected pinned prefix receipt")
    src = json.loads(data)
    if src.get("schema") != "institutional-lab/diversion-prefix-clock/v1":
        raise ValueError("unexpected retained prefix receipt")
    scores = discounted_prefixes(src["audited_exit_on_receipt_coefficients"], DISCOUNT)
    controls = discounted_prefixes(src["each_of_three_control_receipt_coefficients"], DISCOUNT)
    if len(controls) != 7 or any(v != 1 for v in controls):
        raise ValueError("expected constant control increment")
    return {
        "schema": "institutional-lab/diversion-cutoff-moments/v1",
        "parent_report_sha256": digest,
        "scope": "Same hypothetical cutoff law for both frozen arms; zero terminal value.",
        "time_discount": DISCOUNT,
        "cutoff_support": list(range(1, 8)),
        "cutoff_mean": 4, "cutoff_variance": 1,
        "scores_by_cutoff": scores,
        "deterministic_four_tick_increment": scores[3],
        "each_control_context_expected_increment": 1,
        "quadratic_scale": SCALE,
        "lower": certificate(scores, LOW, LOW_WITNESS, lower=True),
        "upper": certificate(scores, HIGH, HIGH_WITNESS, lower=False),
        "new_worlds": 0, "empirical_evidence": False,
    }


if __name__ == "__main__":
    print(json.dumps(build(SOURCE.read_bytes()), default=str, indent=2, sort_keys=True))
