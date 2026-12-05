"""Post-hoc founder meal utility sensitivity for the exact retained admission panel."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from validation.regime_admission_exit_prospective import score

HERE = Path(__file__).resolve().parent
ARCHIVE_SHA256 = "52cc513a7f130980add740af87787dcc6c5a56f709bbe1a2a8e972bb27bc3bc8"
RUNNER_SHA256 = "be8f2dedd739e8648e6cc0ece37dfd4a0548a941d99a4ca6468c881fc7e9598e"


def _curves(counts, role, comparator, lo, hi, n, top):
    def numerator(k):
        total = 0
        for cap, cap_sign in ((lo, -1), (hi, 1)):
            for gate, gate_sign in ((False, -1), (True, 1)):
                for arm, role_sign in ((role, 1), (comparator, -1)):
                    hist = counts[cap, gate, arm]
                    total += cap_sign * gate_sign * role_sign * sum(
                        min(meals, k) * count for meals, count in hist.items())
        return total

    curve = {k: Fraction(numerator(k), n * k) for k in range(1, top + 1)}
    lower, upper = min(curve.values()), max(curve.values())
    return {
        "by_cap": {str(k): str(v) for k, v in curve.items()},
        "lower": str(lower),
        "upper": str(upper),
        "lower_caps": [k for k, v in curve.items() if v == lower],
        "upper_caps": [k for k, v in curve.items() if v == upper],
    }


def assess(archive):
    """Return signed exact normalized-utility changes, without running any worlds."""
    if sha256(archive).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("analysis requires the exact retained Run 404 archive")
    reference = score.score_trace(archive, expected_runner_sha256=RUNNER_SHA256)
    design = score.protocol.load_design()
    trace = score.base.parse(score.prior._unpack(archive))
    top = 2 * design["ticks"]  # Retained per-tick meal vector is limited to 0, 1, 2 or dash.
    lo, hi = design["admission_policy_ceilings"]
    neo, *comparators = design["roles"]

    def scope(blocks, original):
        counts = {}
        for block in blocks:
            sites = score.prior._founder_roster(
                block["opening_founders"], design["founders_per_opening_origin"]
            ).values()
            for arm in block["arms"]:
                for site, meals in zip(sites, zip(*(r[0] for r in arm["ticks"]), strict=True),
                                       strict=True):
                    role = arm["placement"][site]
                    total = sum(int(x) for x in meals if x != "-")
                    key = arm["admission_policy_ceiling"], arm["exit_enabled"], role
                    counts.setdefault(key, Counter())[total] += 1
        n = original["opening_founders_per_origin_per_ceiling_exit_arm"]
        if len(counts) != 4 * len(design["roles"]) or any(sum(h.values()) != n for h in counts.values()):
            raise ArithmeticError("founder denominator does not reconcile")
        result = {}
        for c in comparators:
            curve = _curves(counts, neo, c, lo, hi, n, top)
            raw = original["per_comparator"][c]["primary_founder_meal_units"]["ceiling36_minus_ceiling32"]
            if score.base._signed(top * Fraction(curve["by_cap"][str(top)])) != raw:
                raise ArithmeticError("linear cap does not reproduce original primary contrast")
            result[c] = curve
        return {"founders_per_regime_ceiling_exit_arm": n, "per_comparator": result}

    return {
        "schema": "institutional-lab/admission-only-meal-utility/v1",
        "archive_sha256": ARCHIVE_SHA256,
        "support_max": top,
        "contrast": "ceiling36-minus-32 of neo-minus-comparator exit-on-minus-off",
        "pooled": scope(trace["blocks"], reference["pooled"]),
        "by_ecology": {
            env: scope([b for b in trace["blocks"] if b["environment"] == env], ref)
            for env, ref in reference["by_ecology"].items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE / "execution_trace.json.gz")
    parser.add_argument("--output", type=Path, help="new path, never overwritten")
    args = parser.parse_args()
    data = score.base._pretty(assess(args.archive.read_bytes()))
    if args.output is None:
        print(data.decode("utf-8"), end="")
    else:
        score.prior._publish(args.output, data)


if __name__ == "__main__":
    main()
