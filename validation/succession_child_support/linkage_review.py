"""Verify the Lean regression inputs against the two archived extracts."""
from collections import Counter
from itertools import product
from pathlib import Path
import re

from empirical.succession.child_support import load as load_children
from empirical.succession.natural_ends import load as load_terminal


def check():
    native = load_terminal()
    joint = Counter((bool(native[p, r][1]), age is not None and age >= 18)
                    for p, r, _, age, _ in load_children())
    proof = Path(__file__).resolve().parents[2] / "lean" / "SuccessionRetentionRegression.lean"
    block = proof.read_text().split("def age18Flags : List Row :=", 1)[1].split("example", 1)[0]
    numbers = {(family == "true", screened == "true"): int(n)
               for n, family, screened in
               re.findall(r"List\.replicate (\d+) ⟨(true|false), (true|false)⟩", block)}
    assert numbers == joint
    for n in range(6):
        for support in product((False, True), repeat=n):
            permitted = [{0, 1} if ok else {0} for ok in support]
            assert {sum(bits) for bits in product(*permitted)} == set(range(sum(support) + 1))
    print("All four archive cells match the Lean fixture; small row assignments checked exhaustively.")


if __name__ == "__main__":
    check()
