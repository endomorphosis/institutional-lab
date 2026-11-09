"""Declared persistence/adaptive-core matrix interpolation; no causal intensity."""
from .empirical_labor import validate_matrix

ALPHAS=(0.,.25,.5,.75,1.)


def blend_matrix(matrix,alpha):
    matrix=validate_matrix(matrix)
    if isinstance(alpha,bool) or type(alpha) not in (int,float) or alpha not in ALPHAS:
        raise ValueError('alpha must belong to declared grid 0,.25,.5,.75,1')
    return validate_matrix(tuple(tuple((1-alpha)*(i==j)+alpha*matrix[i][j] for j in range(3)) for i in range(3)))


def select_alpha(scores):
    """Exact equality of computed numeric scores ties toward smaller alpha."""
    from .empirical_labor import _number
    if type(scores) not in (tuple,list) or len(scores)!=len(ALPHAS):
        raise ValueError('five ordered grid scores required')
    values=tuple(_number(x) for x in scores)
    minimum=min(values)
    return dict(selected_alpha=ALPHAS[values.index(minimum)],minimum_score=minimum,
        exactly_tied_alphas=[a for a,v in zip(ALPHAS,values) if v==minimum])
