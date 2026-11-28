import Std

namespace MigrationEndpointTrace

/-- A path stores one destination per committed person-crossing. -/
def endSite (site : Nat) : List Nat → Nat
  | [] => site
  | dst::more => endSite dst more

/-- A crossing moves between distinct sites; do not assume two-site parity. -/
def noSelf (site : Nat) : List Nat → Prop
  | [] => True
  | dst::more => dst ≠ site ∧ noSelf dst more

theorem changed_needs_crossing (site : Nat) (path : List Nat)
    (changed : endSite site path ≠ site) : 1 ≤ path.length := by
  cases path with
  | nil => exact (changed rfl).elim
  | cons dst more => simp

theorem return_needs_two (site : Nat) (path : List Nat)
    (distinct : noSelf site path) (moved : path ≠ [])
    (returned : endSite site path = site) : 2 ≤ path.length := by
  cases path with
  | nil => exact (moved rfl).elim
  | cons dst more =>
    cases more with
    | nil => exact (distinct.1 returned).elim
    | cons next rest => simp

/-- Removing one crossing per changed endpoint leaves the four gap terms.
The identity does not assert that either sample represents real migration. -/
theorem crossing_gap (away returned nonclosing other changed total : Int)
    (partition : total = away+returned+nonclosing+other) :
    total - changed = (away-changed)+returned+nonclosing+other := by omega

end MigrationEndpointTrace
