"""Independent exact arithmetic tests; these are not probability refinement."""
from fractions import Fraction
import json
checks = 0
for a in range(0, 25):
    for k in range(0, 121):
        assert (a+k+1)*a**k <= (a+1)**(k+1)
        checks += 1
    for p in range(1, 5):
        for q in range(1, 41):
            for k in ((a+1)*q, (a+1)*q+1):
                assert Fraction(a, a+1)**k < Fraction(p, q)
                checks += 1
assert not Fraction(2,3) < Fraction(1,10)
assert not Fraction(3,3)**10 < Fraction(1,2)
print(json.dumps({'exact_checks': checks+2, 'status': 'pass',
                  'scope': 'arithmetic envelope and cutoff; no simulator refinement'}))
