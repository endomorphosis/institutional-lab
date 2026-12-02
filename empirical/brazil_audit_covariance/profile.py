"""Profile a common standardized response against the frozen audit effect vector."""

from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

SOURCE = Path(__file__).with_name("report.json")
SOURCE_SHA = "d056920ee2525826a1c9239e1002b1f5671a77a214b4f40239ec9bbac451921a"
ORDER = ("crackdown", "conviction", "legal_action")
ESTIMATORS = ("TWFE", "CSA", "BJS")
K = range(3)


def dot(xs, ys):
    return sum((x*y for x, y in zip(xs, ys, strict=True)), F(0))


def whitened_numerators(matrix, vectors):
    """Return L^-1 v and D for an exact symmetric 3x3 LDL^T decomposition."""
    if len(matrix) != 3 or any(len(row) != 3 for row in matrix):
        raise ValueError("expected a 3 by 3 covariance matrix")
    matrix = [[F(v) for v in row] for row in matrix]
    if any(matrix[i][j] != matrix[j][i] for i in K for j in range(i)):
        raise ValueError("covariance matrix must be symmetric")
    lower = [[F(i == j) for j in K] for i in K]
    diagonal = []
    for i in K:
        for j in range(i):
            lower[i][j] = (matrix[i][j] - sum(
                lower[i][k]*lower[j][k]*diagonal[k] for k in range(j))) / diagonal[j]
        pivot = matrix[i][i] - sum(lower[i][k]**2*diagonal[k] for k in range(i))
        if pivot <= 0:
            raise ValueError("covariance matrix must be positive definite")
        diagonal.append(pivot)

    def triangular(v):
        if len(v) != 3:
            raise ValueError("expected a three-coordinate estimate")
        out = []
        for i in K:
            out.append(F(v[i]) - sum(lower[i][j]*out[j] for j in range(i)))
        return out

    return [triangular(v) for v in vectors], diagonal


def profile(matrix, point):
    """Coefficients for (point-c*ones)^T inverse(matrix) (point-c*ones)."""
    (y, x), pivots = whitened_numerators(matrix, (point, (F(1),)*3))
    precision_x = [x[i] / pivots[i] for i in K]
    precision_y = [y[i] / pivots[i] for i in K]
    a, b, c = dot(x, precision_x), dot(x, precision_y), dot(y, precision_y)
    center, minimum = b/a, c-b*b/a
    if not (a > 0 and 0 <= minimum <= c):
        raise ArithmeticError("invalid positive-definite quadratic profile")
    return {"quadratic_coefficient": a, "half_negative_linear_coefficient": b,
            "zero_effect_score": c, "best_common_effect": center,
            "profiled_minimum_score": minimum}


def evaluate(result, effect):
    return (result["profiled_minimum_score"] +
            result["quadratic_coefficient"] * (effect-result["best_common_effect"])**2)


def build(data):
    if sha256(data).hexdigest() != SOURCE_SHA:
        raise ValueError("expected pinned Brazil audit covariance aggregate")
    source = json.loads(data, parse_float=F)
    if tuple(source["outcomes_in_matrix_order"]) != ORDER or set(source["estimators"]) != set(ESTIMATORS):
        raise ValueError("unexpected audit outcome or estimator order")
    results = {}
    for method in ESTIMATORS:
        row = source["estimators"][method]
        matrix, y = row["covariance"], row["point"]
        diagonal = [[matrix[i][j] if i == j else F(0) for j in K] for i in K]
        full, diag = profile(matrix, y), profile(diagonal, y)
        if evaluate(full, F(0)) != full["zero_effect_score"] or evaluate(diag, F(0)) != diag["zero_effect_score"]:
            raise ArithmeticError("profile did not reconstruct zero-effect score")
        results[method] = {
            "full": full, "diagonal_only": diag,
            "diagonal_optimum_scored_with_full_covariance": evaluate(full, diag["best_common_effect"]),
        }
    return {
        "schema": "institutional-lab/brazil-audit-common-effect-profile/v1",
        "source_aggregate_sha256": SOURCE_SHA,
        "source_archive_sha256": source["source"]["archive_sha256"],
        "matrix_order": ORDER,
        "estimator_units": source["unit"],
        "score_scope": "quadratic diagnostic from pinned rounded point and covariance; not inferential",
        "common_effect_scope": "same standardized coefficient, not same raw outcome shift",
        "by_estimator": results,
    }


def main():
    print(json.dumps(build(SOURCE.read_bytes()), default=str, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
