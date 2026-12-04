import Std

namespace CountyBoundaryLattice

structure Flows where
  incoming : Int
  outgoing : Int

def net (f : Flows) : Int := f.incoming - f.outgoing

def unionBoundary (a b : Flows) (ab ba : Int) : Flows :=
  ⟨a.incoming + b.incoming - ab - ba,
    a.outgoing + b.outgoing - ab - ba⟩

-- Given disjoint groups, their reciprocal directed flows are internal to the
-- union. Each named flow is removed from both gross sums, irrespective of sign.
theorem union_net (a b : Flows) (ab ba : Int) :
    net (unionBoundary a b ab ba) = net a + net b := by
  simp only [net, unionBoundary]
  omega

def extendBoundary (fixed : Flows) (bridgeIn bridgeOut : Int) : Flows :=
  ⟨fixed.incoming + bridgeIn, fixed.outgoing + bridgeOut⟩

theorem restored_boundary_bridge (fixed : Flows) (bridgeIn bridgeOut : Int) :
    net (extendBoundary fixed bridgeIn bridgeOut) =
    net fixed + (bridgeIn - bridgeOut) := by
  simp only [net, extendBoundary]
  omega

theorem negative_to_positive (fixed : Flows) (bridgeIn bridgeOut : Int) :
    0 < net (extendBoundary fixed bridgeIn bridgeOut) ↔
      -(net fixed) < bridgeIn - bridgeOut := by
  rw [restored_boundary_bridge]
  omega

end CountyBoundaryLattice
