import Std.Tactic

/-! Exact best-response certificate for one reduced synthetic payoff table.
Masses are integers on a common positive scale, not sampled behavior. -/
namespace CoalitionMixedFamily

/-- At any nonempty opponent mixture, stand strictly dominates the
discarded row action in the fixed original table. -/
theorem removed_row_strictly_dominated (s l c : Int)
    (hs : 0 ≤ s) (_hl : 0 ≤ l) (hc : 0 ≤ c) (hn : 0 < s + l + c) :
    0 < 7 * s + 3 * l + 5 * c := by omega

def bestResponses (n p q : Int) : Prop :=
  (0 < p → 0 ≤ 3 * n - 4 * q) ∧
  (p < n → 3 * n - 4 * q ≤ 0) ∧
  (0 < q → 0 ≤ 5 * p - 3 * n) ∧
  (q < n → 5 * p - 3 * n ≤ 0)

/-- p is row stand mass and q column order mass. Because the two
other columns tie in column-player payoff, only their combined mass
enters these best-response inequalities. -/
theorem best_responses_iff (n p q : Int) (hn : 0 < n)
    (hp : 0 ≤ p ∧ p ≤ n) (hq : 0 ≤ q ∧ q ≤ n) :
    bestResponses n p q ↔ 5 * p = 3 * n ∧ 4 * q = 3 * n := by
  unfold bestResponses
  constructor
  · rintro ⟨r1, r2, c1, c2⟩
    have pq : p < n := by
      by_cases h : p < n
      · exact h
      · by_cases h' : q < n
        · have hc := c2 h'
          omega
        · have hr := r1 (by omega)
          omega
    have ps : 0 < p := by
      by_cases h : 0 < p
      · exact h
      · by_cases h' : 0 < q
        · have hc := c1 h'
          omega
        · have hr := r2 pq
          omega
    have hl := r1 ps
    have hh := r2 pq
    have cl := c1 (by omega)
    have ch := c2 (by omega)
    omega
  · rintro ⟨rflike, qlike⟩
    exact ⟨fun _ => by omega, fun _ => by omega, fun _ => by omega, fun _ => by omega⟩

/-- A feasible split of the tied other columns only changes the capture
share. One lawful cell has constant product mass 9/20 of the total. -/
theorem lawful_mass (n p q : Int) (hp : 5 * p = 3 * n) (hq : 4 * q = 3 * n) :
    20 * (p * q) = 9 * (n * n) := by
  calc
    20 * (p * q) = (5 * p) * (4 * q) := by
      have h : (20 : Int) = 5 * 4 := by decide
      rw [h]
      ac_rfl
    _ = 9 * (n * n) := by
      rw [hp, hq]
      have h : (9 : Int) = 3 * 3 := by decide
      rw [h]
      ac_rfl

end CoalitionMixedFamily
