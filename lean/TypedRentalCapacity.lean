import Std

namespace TypedRentalCapacity

/-- Small households fit either type; large households fit only large dwellings.
    The allocation sends `ss` small to small, `sl` small to large and
    `ll` large to large. All stocks and demands are household counts. -/
def Feasible (smallDemand largeDemand smallStock largeStock ss sl ll : Nat) : Prop :=
  ss + sl ≤ smallDemand ∧ ll ≤ largeDemand ∧ ss ≤ smallStock ∧ sl + ll ≤ largeStock

/-- All allocations obey the demand, total-stock and compatibility cuts. -/
theorem allocation_le_cuts {a b s l ss sl ll : Nat}
    (h : Feasible a b s l ss sl ll) :
    ss + sl + ll ≤ min (a + b) (min (s + l) (a + l)) := by
  rcases h with ⟨h1, h2, h3, h4⟩
  omega

/-- In the two-tier problem the three cuts are jointly sharp. -/
theorem sharp_cuts (a b s l : Nat) :
    ∃ ss sl ll, Feasible a b s l ss sl ll ∧
      ss + sl + ll = min (a + b) (min (s + l) (a + l)) := by
  let ss := min a s
  let ll := min b l
  let sl := min (a - ss) (l - ll)
  refine ⟨ss, sl, ll, ?_, ?_⟩
  · dsimp [Feasible, ss, sl, ll]
    omega
  · dsimp [ss, sl, ll]
    omega

/-- At fixed demand, a shortage of large dwellings forces at least that
    many households to remain unmatched, regardless of small stock. -/
theorem unmatched_ge_large_shortfall {a b s l ss sl ll : Nat}
    (h : Feasible a b s l ss sl ll) :
    b - l ≤ a + b - (ss + sl + ll) := by
  rcases h with ⟨h1, h2, _, h4⟩
  omega

end TypedRentalCapacity
