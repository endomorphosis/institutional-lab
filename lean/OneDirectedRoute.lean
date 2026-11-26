import IntegerRouteCirculation

namespace OneDirectedRoute

open IntegerRouteCirculation

def fitsMargins (r : Routes) (a b c u v w : Int) : Prop :=
  r.ab + r.ac = a ∧ r.ba + r.bc = b ∧ r.ca + r.cb = c ∧
  r.ba + r.ca = u ∧ r.ab + r.cb = v ∧ r.ac + r.bc = w

def fromAB (a b c u v x : Int) : Routes :=
  ⟨x, u + v - c - x, b - u - v + c + x, v - x, c - v + x, a - x⟩

def allowed (a b c u v x : Int) : Prop :=
  0 ≤ x ∧ v - c ≤ x ∧ u + v - b - c ≤ x ∧
  x ≤ a ∧ x ≤ v ∧ x ≤ u + v - c

theorem fromAB_unique (r : Routes) (a b c u v w : Int) (h : fitsMargins r a b c u v w) :
    r = fromAB a b c u v r.ab := by
  rcases r with ⟨ab, ba, bc, cb, ca, ac⟩
  simp only [fitsMargins, fromAB] at h ⊢
  rcases h with ⟨h1, h2, h3, h4, h5, _⟩
  congr 1 <;> omega

theorem fromAB_feasible (a b c u v w x : Int) (h : a+b+c = u+v+w) :
    (nonnegative (fromAB a b c u v x) ∧ fitsMargins (fromAB a b c u v x) a b c u v w) ↔
    allowed a b c u v x := by
  simp only [nonnegative, fromAB, fitsMargins, allowed]
  omega

theorem score_change (a b c u v x y : Int) :
    score (fromAB a b c u v y) - score (fromAB a b c u v x) = 6*(y-x) := by
  simp only [score, fromAB]
  omega

theorem exact_cell_identifies (r s : Routes) (a b c u v w : Int)
    (hr : fitsMargins r a b c u v w) (hs : fitsMargins s a b c u v w) (h : r.ab = s.ab) :
    r = s := by
  have er := fromAB_unique r a b c u v w hr
  have es := fromAB_unique s a b c u v w hs
  -- Use the representation equalities without rewriting the route input.
  exact er.trans (by rw [h]; exact es.symm)

end OneDirectedRoute
