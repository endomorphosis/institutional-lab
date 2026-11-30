import Std

/-! Algebra of two income readings per directional cohort. The hypotheses
are statements about reported signed aggregates, not effects of migration. -/

namespace FilingYearAgi

theorem net_drift (i1 o1 i2 o2 : Int) :
    (i2 - o2) - (i1 - o1) = (i2 - i1) - (o2 - o1) := by omega

theorem strict_negative_flip_iff (i1 o1 i2 o2 : Int) (_ : 0 < i1 - o1) :
    i2 - o2 < 0 ↔ (i2 - i1) - (o2 - o1) < -(i1 - o1) := by omega

theorem strict_positive_flip_iff (i1 o1 i2 o2 : Int) (_ : i1 - o1 < 0) :
    0 < i2 - o2 ↔ -(i1 - o1) < (i2 - i1) - (o2 - o1) := by omega

end FilingYearAgi
