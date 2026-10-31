"""Exact independent arithmetic checks of the Lean model interpretations.

Not a Lean/Python refinement proof or simulator validation. Fractions compare
cross-product identities with direct frequency/covariance definitions.
"""
from fractions import Fraction as F
import json
from pathlib import Path
import random

rng = random.Random(20261029)
counts = {"price_fraction_cases": 0, "birth_death_kernels": 0,
          "allele_ledger_cases": 0, "reciprocal_exchange_cases": 0}

for _ in range(5000):
    n = [rng.randrange(1, 16), rng.randrange(1, 16)]
    a = [rng.randrange(ni + 1) for ni in n]
    z = [[1] * ai + [0] * (ni - ai) for ai, ni in zip(a, n)]
    w = [[rng.randrange(7) for _ in zi] for zi in z]
    if sum(map(sum, w)) == 0:
        w[0][0] = 2
    if sum(map(sum, w)) % 2:
        w[0][0] += 1
    W = list(map(sum, w))
    S = [sum(zi * wi for zi, wi in zip(zg, wg)) for zg, wg in zip(z, w)]
    q = 2
    descendants = sum(W) // q
    actual = rng.randrange(descendants + 1)
    N, A = sum(n), sum(a)
    mean_w = F(sum(W), q * N)
    mean_z = F(A, N)
    group_mean_w = [F(Wi, q * ni) for Wi, ni in zip(W, n)]
    group_mean_z = [F(ai, ni) for ai, ni in zip(a, n)]
    within = sum(F(ni, N) * (F(Si, q * ni) - wi * zi)
                 for ni, Si, wi, zi in zip(n, S, group_mean_w, group_mean_z)) / mean_w
    between = (sum(F(ni, N) * wi * zi for ni, wi, zi in
                   zip(n, group_mean_w, group_mean_z)) - mean_w * mean_z) / mean_w
    transmission = F(q * actual - sum(S), sum(W))
    observed = F(actual, descendants) - mean_z
    assert within + between + transmission == observed
    common = n[0] * n[1] * N * sum(W)
    within_num = N * (n[1] * (n[0] * S[0] - a[0] * W[0]) +
                      n[0] * (n[1] * S[1] - a[1] * W[1]))
    between_num = (a[0] * n[1] - a[1] * n[0]) * (W[0] * n[1] - W[1] * n[0])
    transmission_num = n[0] * n[1] * N * (q * actual - sum(S))
    assert F(within_num, common) == within
    assert F(between_num, common) == between
    assert F(transmission_num, common) == transmission
    counts["price_fraction_cases"] += 1

for N in range(2, 13):
    for k in range(1, N):
        for fm in range(1, 8):
            for fr in range(1, 8):
                U, D = k * (N - k) * fm, k * (N - k) * fr
                Z = N * (k * fm + (N - k) * fr)
                assert 0 <= U + D <= Z
                assert Z - U - D == k * k * fm + (N - k) ** 2 * fr
                expectation = F((k + 1) * U + (k - 1) * D + k * (Z - U - D), Z)
                assert (expectation > k) == (fm > fr)
                for factor in (2, 3, 11):
                    scaled_Z = N * (k * factor * fm + (N - k) * factor * fr)
                    assert F(factor * U, scaled_Z) == F(U, Z)
                    assert F(factor * D, scaled_Z) == F(D, Z)
                counts["birth_death_kernels"] += 1

for _ in range(5000):
    initial = [rng.randrange(30), rng.randrange(30)]
    births = [rng.randrange(20), rng.randrange(20)]
    mut01, mut10 = rng.randrange(births[0] + 1), rng.randrange(births[1] + 1)
    after = [initial[0] + births[0] - mut01 + mut10,
             initial[1] + births[1] + mut01 - mut10]
    deaths = [rng.randrange(x + 1) for x in after]
    after = [x - d for x, d in zip(after, deaths)]
    int01, int10 = rng.randrange(after[0] + 1), rng.randrange(after[1] + 1)
    after = [after[0] - int01 + int10, after[1] + int01 - int10]
    assert after[1] - initial[1] == births[1] + mut01 - mut10 - deaths[1] + int01 - int10
    assert sum(after) - sum(initial) == sum(births) - sum(deaths)
    assert min(after) >= 0
    counts["allele_ledger_cases"] += 1

for a in range(9):
    for b in range(5):
        for c in range(5):
            for d in range(9):
                for t in range(min(a, d) + 1):
                    new = (a - t, b + t, c + t, d - t)
                    assert min(new) >= 0
                    assert sum(new) == a + b + c + d
                    assert new[0] + new[1] == a + b
                    assert new[0] + new[2] == a + c
                    assert new[0] * new[3] - new[1] * new[2] == a * d - b * c - t * sum(new)
                    counts["reciprocal_exchange_cases"] += 1

result = {"status": "passed", "seed": 20261029, "checks": counts,
          "boundary": "Exact arithmetic interpretation checks, not simulator refinement or empirical evidence."}
Path(__file__).with_name("v07-formal-semantics.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
