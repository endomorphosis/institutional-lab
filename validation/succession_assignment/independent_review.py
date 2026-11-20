from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from fractions import Fraction
from itertools import product
from empirical.succession.assignment import Confirmation as C, Turnover as T, describe, provisional_status

triples = tuple(product((True, False, None), repeat=2))
for enacted, (a, b) in product((True, False), triples):
    # Check status by the set of complete-data verdicts instead of the partial rule.
    completions = tuple(x and y and not z for x, y, z in product(
        (enacted,), (True, False) if a is None else (a,), (True, False) if b is None else (b,)))
    expected = C.NOT_ENACTED if not enacted else {frozenset((True,)): C.CONFIRMED,
        frozenset((False,)): C.FAILED, frozenset((True, False)): C.UNKNOWN}[frozenset(completions)]
    assert provisional_status(T(enacted,a,b)) is expected
for events in product((True, False, None), repeat=5):
    possible = [Fraction(sum(x),5) for x in product(*[(True,False) if e is None else (e,) for e in events])]
    d = describe(T(True, True, e) for e in events)
    assert d["enacted"]["completion_bounds"] == (min(possible),max(possible))
print("18 observation configurations and 243 five-turnover completion sets: pass")
