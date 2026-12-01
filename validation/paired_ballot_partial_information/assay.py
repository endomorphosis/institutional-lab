"""Compare coarse pre-action signals on the retained paired-ballot fixtures."""

from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "paired_ballot_option/report.json"
SHA = "8dfa1736817b8aa0d05536b974d8f214e2cc17b03e6e3ce54da75ae86c46dfda"
STATES = ("00", "01", "10", "11")
SIGNALS = {
    "blind": lambda path: "all",
    "compliance_bit": lambda path: path[0],
    "diversion_bit": lambda path: path[1],
    "both_bits": lambda path: path,
}
GAIN, LOSS = 1, 3


def evaluate(law, reveal, gain, loss):
    """Group probability-weighted gains before optimizing within each bin."""
    if set(law) != set(STATES) or any(x < 0 for x in law.values()) or sum(law.values()) != 1:
        raise ValueError("expected a normalized joint binary removal law")
    if gain < 0 or loss < 0:
        raise ValueError("payoff inputs must be nonnegative")
    weights = defaultdict(F)
    contributions = defaultdict(F)
    for path, prob in law.items():
        if prob == 0:
            continue
        bin_ = reveal(path)
        net = gain - loss * (int(path[1]) - int(path[0]))
        weights[bin_] += prob
        contributions[bin_] += prob * net
    return {
        "private_advantage_over_always_compliance": sum(max(0, v) for v in contributions.values()),
        "strict_diversion_probability": sum(
            (p for b, p in weights.items() if contributions[b] > 0), F(0)),
        "indifference_probability": sum(
            (p for b, p in weights.items() if contributions[b] == 0), F(0)),
        "bins": {b: {"probability": p, "conditional_diversion_advantage": contributions[b] / p}
                 for b, p in weights.items()},
    }


def build(data):
    digest = sha256(data).hexdigest()
    if digest != SHA:
        raise ValueError("expected pinned paired-ballot fixture report")
    source = json.loads(data)
    fixtures = {}
    for name, fixture in source["fixtures"].items():
        law = {k: F(v) for k, v in fixture["joint_removal_probability"].items()}
        results = {signal: evaluate(law, reveal, GAIN, LOSS) for signal, reveal in SIGNALS.items()}
        fixtures[name] = results
    return {
        "schema": "institutional-lab/paired-ballot-partial-information/v1",
        "source_sha256": digest,
        "scope": "Synthetic pre-action signals, same retained roster law. No model of vote disclosure.",
        "immediate_gain": GAIN, "lost_continuation_value": LOSS,
        "fixtures": fixtures,
        "empirical_evidence": False,
        "new_worlds": 0,
    }


def main():
    print(json.dumps(build(SOURCE.read_bytes()), default=str, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
