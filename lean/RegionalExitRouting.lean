import Std

/-! One origin, two destinations. The total number of completed incremental
moves is fixed, each mover can fill either kind of slot, and there are no
other allocation constraints. The route premium is a nonnegative owner
present-value increment, not a statutory private property claim. -/
namespace RegionalExitRouting

def low (mass inside : Nat) : Nat := mass - inside
def high (mass outside : Nat) : Nat := min mass outside

def feasible (mass inside outside y : Nat) : Prop :=
  y ≤ mass ∧ y ≤ outside ∧ mass - y ≤ inside

def ownerLoss (mass perMove premium y : Nat) : Nat := mass * perMove + y * premium

/-- Outside moves determine inside moves through a single common budget. -/
theorem feasible_iff_interval (mass inside outside y : Nat) :
    feasible mass inside outside y ↔ low mass inside ≤ y ∧ y ≤ high mass outside := by
  unfold feasible low high
  omega

/-- Either endpoint is an admissible routing when enough slots exist. -/
theorem endpoint_routes (mass inside outside : Nat) (enough : mass ≤ inside + outside) :
    feasible mass inside outside (low mass inside) ∧
    feasible mass inside outside (high mass outside) := by
  unfold feasible low high
  omega

theorem loss_bounds (mass inside outside y perMove premium : Nat)
    (h : feasible mass inside outside y) :
    ownerLoss mass perMove premium (low mass inside) ≤ ownerLoss mass perMove premium y ∧
    ownerLoss mass perMove premium y ≤ ownerLoss mass perMove premium (high mass outside) := by
  obtain ⟨hl, hh⟩ := (feasible_iff_interval mass inside outside y).mp h
  exact ⟨Nat.add_le_add_left (Nat.mul_le_mul_right premium hl) _,
    Nat.add_le_add_left (Nat.mul_le_mul_right premium hh) _⟩

/-- Deterrence for every feasible route requires deterrence at the lowest loss. -/
theorem robust_restraint_iff (mass inside outside perMove premium gain : Nat)
    (enough : mass ≤ inside + outside) :
    (∀ y, feasible mass inside outside y → gain < ownerLoss mass perMove premium y) ↔
    gain < ownerLoss mass perMove premium (low mass inside) := by
  constructor
  · intro h
    exact h _ (endpoint_routes mass inside outside enough).1
  · intro h y hy
    exact Nat.lt_of_lt_of_le h (loss_bounds mass inside outside y perMove premium hy).1

/-- Strict profit from a deviation at every feasible route requires profit
even at the highest loss. -/
theorem robust_deviation_iff (mass inside outside perMove premium gain : Nat)
    (enough : mass ≤ inside + outside) :
    (∀ y, feasible mass inside outside y → ownerLoss mass perMove premium y < gain) ↔
    ownerLoss mass perMove premium (high mass outside) < gain := by
  constructor
  · intro h
    exact h _ (endpoint_routes mass inside outside enough).2
  · intro h y hy
    exact Nat.lt_of_le_of_lt (loss_bounds mass inside outside y perMove premium hy).2 h

/-- Adding no private value for the pooled route difference makes routing irrelevant. -/
theorem zero_premium_invariance (mass perMove x y : Nat) :
    ownerLoss mass perMove 0 x = ownerLoss mass perMove 0 y := by
  simp [ownerLoss]

end RegionalExitRouting
