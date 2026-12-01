import Std

namespace CivilDocketCaseMix

/-- Signed change of a disjoint remainder equals the difference of changes. -/
theorem residual_change (t0 t1 e0 e1 r0 r1 : Int)
    (h0 : t0 = e0 + r0) (h1 : t1 = e1 + r1) :
    r1 - r0 = (t1 - t0) - (e1 - e0) := by omega

/-- The residual rises exactly when the excluded change is below the total change. -/
theorem residual_rises_iff (t0 t1 e0 e1 r0 r1 : Int)
    (h0 : t0 = e0 + r0) (h1 : t1 = e1 + r1) :
    r0 < r1 ↔ e1 - e0 < t1 - t0 := by omega

/-- Complement of a nested group: includes its siblings and the outer remainder. -/
theorem nested_remainder (total parent child siblings outer : Int)
    (ht : total = parent + outer) (hp : parent = child + siblings) :
    total - child = siblings + outer := by omega

end CivilDocketCaseMix
