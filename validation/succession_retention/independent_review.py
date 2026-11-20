"""Direct finite enumeration of binary vacancy outcomes, using no decision formula."""

from fractions import Fraction as F
from itertools import product

from empirical.succession.retention import RetentionOffer
from .assay import evaluate


def check():
    checked = 0
    for den in range(1,6):
        for n, home, outside, increment in product(
                range(den+1), range(-2,3), range(-2,3), range(-3,4)):
            offer = RetentionOffer(F(n,den), home, outside, increment)
            choices = []
            for nominee in (False,True):
                outcomes = [home + increment * (b < n and nominee) for b in range(den)]
                expected = sum(x-outside for x in outcomes) >= 0
                assert offer.stay(nominee) == expected
                choices.append(expected)
                checked += 1
            assert (not choices[0] and choices[1]) == (
                den * home < den * outside <= den * home + n * increment)
    assert checked == 7000
    cases = evaluate()["scenarios"]
    assert [(r["choices"]["original"]["stay"], r["choices"]["priority"]["stay"])
            for r in cases.values()] == [
                (False,True),(False,False),(False,True),(False,False),(True,False)]
    print(f"Independent outcome enumeration checked {checked} decisions and all five assay directions.")


if __name__ == "__main__":
    check()
