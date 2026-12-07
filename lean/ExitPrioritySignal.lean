import Lean

namespace PrioritySignal

def lowEdge (d p q : Int) : Int := 3*p-5*(d-q)
def highEdge (d p q : Int) : Int := 3*(d-p)-5*q

theorem pooled_edge_independent_of_signal (d p q : Int) :
    lowEdge d p q + highEdge d p q = -2*d := by
  unfold lowEdge highEdge
  omega

theorem high_signal_never_strictly_extracts (d p q : Int)
    (hq : 0≤q) (h : d≤p+q) : highEdge d p q≤0 := by
  unfold highEdge
  omega

theorem low_threshold (d p q : Int) :
    0 < lowEdge d p q ↔ 5*d < 3*p+5*q := by
  unfold lowEdge
  omega

theorem symmetric_boundary (d a : Int) :
    lowEdge d a a = 0 ↔ 8*a=5*d := by
  unfold lowEdge
  omega

theorem selected_losses_below_pool (d p q : Int) (h : d≤p+q) :
    2*p+10*(d-q) ≤ 6*(p+(d-q)) := by omega

theorem equal_accuracy_can_reverse :
    (8 : Int)+2 = 2+8 ∧ lowEdge 8 8 2 < 0 ∧ 0 < lowEdge 8 2 8 := by decide

end PrioritySignal
