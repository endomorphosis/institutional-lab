"""Exact horizon sensitivity for the frozen diversion receipt experiment."""
from fractions import Fraction
import json

from institutional_lab.discounted_diversion import evaluate, multiply, polynomial_value


EXPECTED = (1, -1, -1, 1, 1, -1, 0)
CUT = (Fraction(618033, 10**6), Fraction(618034, 10**6))
SAMPLES = (Fraction(0), Fraction(1, 2), *CUT, Fraction(9, 10), Fraction(1))


def _prefix_values(row, discount):
    return [str(polynomial_value(row[:h], discount)) for h in range(1, 8)]


def build(replay):
    by_gate = {}
    for case in replay["conditions"]:
        for row in case["exit_conditions"]:
            key = case["audit_effective"], row["exit_gate"]
            if key in by_gate:
                raise ValueError("duplicate audit/exit condition")
            by_gate[key] = tuple(row["increment_coefficients"])
    if set(by_gate) != {(a, e) for a in (False, True) for e in (False, True)}:
        raise ValueError("audit/exit factorial is incomplete")
    coeff = by_gate[True, True]
    controls = {v for k, v in by_gate.items() if k != (True, True)}
    if coeff != EXPECTED or controls != {(1, 0, 0, 0, 0, 0, 0)}:
        raise ValueError("frozen coefficients do not support these prefix certificates")

    fourth = multiply(multiply([1, -1], [1, -1]), [1, 1])
    sixth = multiply([1, -1], [1, 0, -1, 0, 1])
    if tuple(fourth) != coeff[:4] or tuple(sixth) != coeff[:6]:
        raise ArithmeticError("polynomial factorization does not match the timeline")
    if not polynomial_value(coeff[:3], CUT[0]) > 0 > polynomial_value(coeff[:3], CUT[1]):
        raise ArithmeticError("third-prefix root bracket not certified")
    return {
        "schema": "institutional-lab/diversion-prefix-clock/v1",
        "source_sha256": replay["source_sha256"],
        "scope": "retrospective realized executive cash, zero terminal value at each prefix",
        "audited_exit_on_receipt_coefficients": list(coeff),
        "each_of_three_control_receipt_coefficients": [1, 0, 0, 0, 0, 0, 0],
        "coefficient_certificates": {"fourth": fourth, "sixth_and_seventh_trimmed": sixth},
        "third_prefix_root": {
            "exact_expression": "(sqrt(5)-1)/2",
            "strict_rational_bracket": list(map(str, CUT)),
            "predicate": "1 - discount - discount^2",
        },
        "audited_exit_on_prefix_classes": {
            "prefix_1_2_4_5_6_7_below_full_patience": "positive",
            "prefix_3_below_at_above_root": ["positive", "tie", "negative"],
            "prefix_1_to_7_at_full_patience": _prefix_values(coeff, Fraction(1)),
        },
        "illustrative_exact_prefix_values": [
            {"discount": str(x), "audited_exit_on": _prefix_values(coeff, x)}
            for x in SAMPLES
        ],
    }


def render(replay):
    return json.dumps(build(replay), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(render(evaluate()), end="")
