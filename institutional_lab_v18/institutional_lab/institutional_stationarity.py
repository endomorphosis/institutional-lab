"""Exact constant-N institutional revision toy; not the demographic ABM.

State i counts honor-service strategies H; D denotes extract/defect.
Pairwise sampling excludes self. Moran reproduction chooses a strategy using
positive affine owner-return fitness, offspring flips with probability mu,
and a uniformly selected incumbent is replaced (parent may be replaced).
"""
from dataclasses import dataclass
from fractions import Fraction as F
import json


def rational(x):
    if isinstance(x, float):
        raise TypeError("Use exact integers, strings or Fractions, not floats")
    return F(x)


@dataclass(frozen=True)
class OwnerGame:
    L: F = F(10)
    g: F = F(2)
    S: F = F(0)
    B: F = F(1)
    delta: F = F(3, 4)
    survival: F = F(1)
    stake: F = F(1)
    lost_value: F = F(4)
    fitness_offset: F = F(1)

    def __post_init__(self):
        for name in self.__dataclass_fields__:
            object.__setattr__(self, name, rational(getattr(self, name)))
        if not 0 <= self.delta < 1:
            raise ValueError("discount must be in [0,1)")
        if not 0 <= self.survival <= 1 or not 0 <= self.stake <= 1:
            raise ValueError("survival and residual stake must be in [0,1]")
        if min(self.g, self.S, self.lost_value) < 0:
            raise ValueError("gain, sanction and lost value must be nonnegative")
        if min(v + self.fitness_offset for row in self.matrix for v in row) <= 0:
            raise ValueError("all affine fitness entries must be strictly positive")

    @property
    def exit_loss(self):
        return self.delta * self.survival * self.stake * self.lost_value

    @property
    def matrix(self):
        return ((self.L, self.L + self.B),
                (self.L + self.g - self.S - self.exit_loss,
                 self.L + self.g - self.S))

    def deterministic(self):
        """Infinite-population, zero-mutation pairwise replicator/ESS result."""
        (a, b), (c, d) = self.matrix
        at_h, at_d = a-c, b-d
        h_ess = at_h > 0 or (at_h == 0 and at_d > 0)
        d_ess = at_d < 0 or (at_d == 0 and at_h < 0)
        interior = None
        if at_h * at_d < 0:
            interior = {"h_fraction": at_d/(at_d-at_h),
                        "stability": "stable" if at_h < at_d else "unstable"}
        return {"H_ESS": h_ess, "D_ESS": d_ess,
                "neutral": at_h == at_d == 0,
                "H_minus_D_at_all_H": at_h, "H_minus_D_at_all_D": at_d,
                "interior": interior}


# Frozen before evaluation: deliberately illustrative, not estimated or fitted.
SCENARIOS = {
    "favorable_exit": OwnerGame(B=3),
    "blocked_exit": OwnerGame(lost_value=0),
    "bistability": OwnerGame(),
    "ties": OwnerGame(S=2, B=0, lost_value=0),
}
FROZEN_N = 20
FROZEN_MUTATIONS = (F(1, 100), F(1, 1000))


def transitions(game, n, mu):
    """Return rows (down, stay, up), all exact, for states 0..n."""
    if isinstance(n, bool) or not isinstance(n, int) or not 2 <= n <= 30:
        raise ValueError("this small exact model requires integer 2 <= N <= 30")
    mu = rational(mu)
    if not 0 <= mu < 1:
        raise ValueError("requires 0 <= mutation < 1; endpoint 1 is excluded")
    (a, b), (c, d) = game.matrix
    rows = []
    for i in range(n+1):
        if i == 0:
            parent_h = F(0)
        elif i == n:
            parent_h = F(1)
        else:
            h = ((i-1)*a + (n-i)*b)/(n-1) + game.fitness_offset
            defect = (i*c + (n-i-1)*d)/(n-1) + game.fitness_offset
            parent_h = i*h/(i*h + (n-i)*defect)
        child_h = mu + (1-2*mu)*parent_h
        up = child_h * F(n-i, n)
        down = (1-child_h) * F(i, n)
        rows.append((down, 1-down-up, up))
    return tuple(rows)


def stationary(game, n, mu):
    """Unique full-support law for 0<mu<1, computed by detailed balance."""
    mu = rational(mu)
    if mu <= 0:
        raise ValueError("zero mutation has multiple stationary distributions")
    rows = transitions(game, n, mu)
    weights = [F(1)]
    for i in range(n):
        weights.append(weights[-1] * rows[i][2] / rows[i+1][0])
    total = sum(weights)
    return tuple(w/total for w in weights)


def fixation(game, n):
    """P(hit all-H before all-D | i), at zero mutation, for every i."""
    rows = transitions(game, n, 0)
    products = [F(1)]
    for i in range(1, n):
        products.append(products[-1] * rows[i][0]/rows[i][2])
    denominator = sum(products)
    cumulative = F(0)
    result = [F(0)]
    for value in products:
        cumulative += value
        result.append(cumulative/denominator)
    return tuple(result)


def rare_mutation(game, n):
    """lim_mu->0+ pi_mu for symmetric offspring mutation, finite fixed N."""
    fix = fixation(game, n)
    rho_h = fix[1]
    rho_d = 1-fix[n-1]
    return {"H_fixation_from_one": rho_h, "D_fixation_from_one": rho_d,
            "all_H_weight": rho_h/(rho_h+rho_d),
            "all_D_weight": rho_d/(rho_h+rho_d)}


def report():
    scenarios = {}
    for name, game in SCENARIOS.items():
        laws = {}
        for mu in FROZEN_MUTATIONS:
            pi = stationary(game, FROZEN_N, mu)
            laws[str(mu)] = {"stationary": pi,
                            "mean_H_fraction": sum(F(i, FROZEN_N)*p for i,p in enumerate(pi)),
                            "all_H_probability": pi[-1], "all_D_probability": pi[0]}
        scenarios[name] = {"parameters": vars(game), "matrix": game.matrix,
                           "exit_loss": game.exit_loss,
                           "deterministic": game.deterministic(),
                           "rare_mutation": rare_mutation(game, FROZEN_N),
                           "positive_mutation": laws}
    return {"model": "constant-N owner-return Moran revision toy, not full ABM",
            "N": FROZEN_N, "scenarios": scenarios}


if __name__ == "__main__":
    print(json.dumps(report(), default=lambda x: str(x) if isinstance(x, F) else x,
                     indent=2, sort_keys=True))
