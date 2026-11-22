import OpenEndpoints
open OpenEndpoints

example : panelNet 15411 15411 45244 44839 = 405 := by decide
example : (45244 : Int) + 44839 = 90083 := by decide
example : max (0 : Int) (-405) ≤ 0 ∧ (0 : Int) ≤ min 44839 (45244-405) := by decide
example : max (0 : Int) (-405) ≤ 44839 ∧ (44839 : Int) ≤ min 44839 (45244-405) := by decide
example : l1ThreePlusOutside 332318 4697 2702 20888 353206 4697 2702 0 = 41776 := by decide
example : ∀ q0 q1 q2 : Int, 360605=q0+q1+q2 →
    41776 ≤ l1ThreePlusOutside 332318 4697 2702 20888 q0 q1 q2 0 := by
  intro q0 q1 q2 h
  exact closed_l1_floor 332318 4697 2702 20888 q0 q1 q2 (by decide) h
