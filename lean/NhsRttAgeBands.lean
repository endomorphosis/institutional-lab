import Lean

namespace NhsRttAgeBands

theorem roundedIntervalIntersection (x lo1 hi1 lo2 hi2 : Int) :
    (lo1 ≤ x ∧ x ≤ hi1 ∧ lo2 ≤ x ∧ x ≤ hi2) ↔
      max lo1 lo2 ≤ x ∧ x ≤ min hi1 hi2 := by omega

theorem earlyAndLongBracket (total early long eligible : Nat)
    (nested : long ≤ eligible) (disjoint : early+eligible ≤ total) :
    long ≤ eligible ∧ eligible ≤ total-early := by omega

theorem sharpBandCounts (total early long eligible : Nat)
    (nested : long ≤ eligible) (room : eligible ≤ total-early)
    (he : early ≤ total) :
    ∃ middle extra : Nat,
      early+middle+extra+long=total ∧ extra+long=eligible := by
  refine ⟨total-early-eligible, eligible-long, ?_, ?_⟩ <;> omega

theorem nestedTailPartitions (a b c d : Nat)
    (hab : b ≤ a) (hbc : c ≤ b) (hcd : d ≤ c) :
    (a-b)+(b-c)+(c-d)+d = a := by omega

theorem strictTailSensitivity (total older eligible : Nat)
    (alt : 2*total < 25*older) (nested : older ≤ eligible) :
    2*total/25+1 ≤ eligible := by omega

theorem unchangedUpperWhenAggregateBinds (n aggregate specialty : Nat)
    (h : specialty ≤ aggregate) :
    n-max aggregate specialty=n-aggregate := by omega

end NhsRttAgeBands
