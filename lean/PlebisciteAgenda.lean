import Std.Tactic

namespace PlebisciteAgenda

/-- Subtractions are tied to the same assumed group frame. -/
theorem type_row_shortfalls :
    (192 - 159 : Nat) = 33 ∧ (192 - 147 : Nat) = 45 ∧
    (45 - 33 : Nat) = 12 ∧ (192 / 4 : Nat) = 48 := by decide

/-- Summing common positive parts cancels in the difference of margins. -/
theorem gap_split (g w common pos neg : Int)
    (hg : g = common + neg) (hw : w = common + pos) :
    w - g = pos - neg := by omega

/-- If each paired gap is at most three in magnitude, the signed
    count bounds are necessary. Their sharpness uses witnesses. -/
theorem cap_three_bounds (p m pos neg : Int)
    (hp : 0 ≤ p) (hm : 0 ≤ m) (parts : p+m ≤ 48)
    (posLo : p ≤ pos) (posHi : pos ≤ 3*p)
    (negLo : m ≤ neg) (negHi : neg ≤ 3*m)
    (difference : pos-neg = 12) :
    (4 ≤ p ∧ p ≤ 39) ∧ (m ≤ 33) ∧ (-18 ≤ p-m ∧ p-m ≤ 30) := by
  omega

theorem cap_two_bounds (p m pos neg : Int)
    (hp : 0 ≤ p) (hm : 0 ≤ m) (parts : p+m ≤ 48)
    (posLo : p ≤ pos) (posHi : pos ≤ 2*p)
    (negLo : m ≤ neg) (negHi : neg ≤ 2*m)
    (difference : pos-neg = 12) :
    (6 ≤ p ∧ p ≤ 36) ∧ (m ≤ 28) ∧ (-8 ≤ p-m ∧ p-m ≤ 24) := by
  omega

def tally (rows : List (Nat × Nat × Nat)) : Nat × Nat × Nat × Nat × Nat × Nat :=
  rows.foldl (fun (n,g,w,p,e,m) (x,y,k) =>
     (n+k,g+k*x,w+k*y,p+(if x<y then k else 0),
      e+(if x=y then k else 0),m+(if y<x then k else 0))) (0,0,0,0,0,0)

/-- Two different latent linkages hit the same margins and opposite
    signed count directions. They are hypothetical witnesses. -/
theorem opposite_sign_witnesses :
    tally [(0,3,15),(1,0,33)] = (48,33,45,15,0,33) ∧
    tally [(0,1,36),(2,3,3),(3,0,9)] = (48,33,45,39,0,9) := by decide

end PlebisciteAgenda
