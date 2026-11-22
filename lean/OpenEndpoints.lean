import Std

namespace OpenEndpoints

/-- A signed county-boundary balance ignores movements between panel sites. -/
def panelNet (insideIn insideOut outsideIn outsideOut : Int) : Int :=
  insideIn + outsideIn - (insideOut + outsideOut)

theorem external_balance (insideIn insideOut outsideIn outsideOut : Int)
    (h : insideIn = insideOut) :
    panelNet insideIn insideOut outsideIn outsideOut = outsideIn - outsideOut := by
  unfold panelNet
  omega

/-- For given gross capacities, the parameter is the number of external departures. -/
theorem departures_iff (net aCap dCap d : Int) :
    (∃ a : Int, 0 ≤ a ∧ a ≤ aCap ∧ 0 ≤ d ∧ d ≤ dCap ∧ a-d=net) ↔
    max 0 (-net) ≤ d ∧ d ≤ min dCap (aCap-net) := by
  constructor
  · rintro ⟨a, ha, haCap, hd, hdCap, hn⟩
    omega
  · intro h
    exact ⟨d+net, by omega, by omega, by omega, by omega, by omega⟩

theorem net_lower_bound (a d : Int) (ha : 0 ≤ a) (hd : 0 ≤ d) :
    max (a-d) (d-a) ≤ a+d := by omega

theorem every_gross_at_fixed_net (net d : Int) (hd : max 0 (-net) ≤ d) :
    ∃ a : Int, 0 ≤ a ∧ 0 ≤ d ∧ a-d=net ∧ a+d=net+2*d := by
  exact ⟨d+net, by omega, by omega, by omega, by omega⟩

def absInt (x : Int) : Int := max x (-x)

def l1ThreePlusOutside (p0 p1 p2 pOutside q0 q1 q2 qOutside : Int) : Int :=
  absInt (p0-q0) + absInt (p1-q1) + absInt (p2-q2) + absInt (pOutside-qOutside)

/-- On a common positive denominator, this is a lower bound of pOutside/D on TV. -/
theorem closed_l1_floor (p0 p1 p2 pOutside q0 q1 q2 : Int)
    (hp : 0 ≤ pOutside) (ht : p0+p1+p2+pOutside=q0+q1+q2) :
    2*pOutside ≤ l1ThreePlusOutside p0 p1 p2 pOutside q0 q1 q2 0 := by
  unfold l1ThreePlusOutside absInt
  omega

/-- Equal denominators and exact counts allow the lower bound to be attained. -/
theorem closed_l1_sharp (p0 p1 p2 pOutside : Int)
    (h0 : 0 ≤ p0) (h1 : 0 ≤ p1) (h2 : 0 ≤ p2) (hOutside : 0 ≤ pOutside) :
    ∃ q0 q1 q2 : Int, 0 ≤ q0 ∧ 0 ≤ q1 ∧ 0 ≤ q2 ∧
      p0+p1+p2+pOutside=q0+q1+q2 ∧
      l1ThreePlusOutside p0 p1 p2 pOutside q0 q1 q2 0 = 2*pOutside := by
  refine ⟨p0+pOutside,p1,p2,?_,h1,h2,?_,?_⟩
  · omega
  · omega
  · unfold l1ThreePlusOutside absInt
    omega

/-- The strict incentive comparison after clearing a positive common denominator:
    C/(s+offset) exceeds margin exactly when this score is positive.
    C, offset and margin may be rational quantities scaled to integers. -/
def openPolicyScore (C margin offset s : Int) : Int := C - margin * (s+offset)

theorem open_policy_score_strict_antitone (C margin offset lo hi : Int)
    (hm : 0 < margin) (hs : lo < hi) :
    openPolicyScore C margin offset hi < openPolicyScore C margin offset lo := by
  have h : margin*(lo+offset) < margin*(hi+offset) :=
    Int.mul_lt_mul_of_pos_left (by omega) hm
  unfold openPolicyScore
  omega

/-- The same strict reform preference cannot reverse as hidden exterior stayers rise. -/
theorem open_policy_reform_persists (C margin offset lo hi : Int)
    (hm : 0 < margin) (hs : lo ≤ hi)
    (hlo : openPolicyScore C margin offset lo < 0) :
    openPolicyScore C margin offset hi < 0 := by
  have alternatives : lo < hi ∨ lo = hi := by omega
  rcases alternatives with h | h
  · exact Int.lt_trans (open_policy_score_strict_antitone C margin offset lo hi hm h) hlo
  · simpa [h] using hlo

/-- The limiting break-even premium still strictly favors extraction at all finite
    denominators if the positive exterior term has not vanished. -/
theorem open_policy_positive_at_zero_margin (C offset s : Int) (h : 0 < C) :
    0 < openPolicyScore C 0 offset s := by simpa [openPolicyScore] using h

end OpenEndpoints
