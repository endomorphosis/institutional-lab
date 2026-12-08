import Lean

namespace GujaratRiskSets

theorem next_risk_set (n accept inspect warn punish : Nat)
    (parts : inspect+warn+punish+accept=n) :
    n-accept=inspect+warn+punish := by omega

theorem distinct_reach_bounded_by_events (ledger : List (Nat × Nat))
    (h : ∀ r ∈ ledger, r.1 ≤ r.2) :
    (ledger.map Prod.fst).sum ≤ (ledger.map Prod.snd).sum := by
  induction ledger with
  | nil => simp
  | cons r rs ih =>
    have hr := h r (by simp)
    have ht := ih (fun x hx => h x (by simp [hx]))
    simp only [List.map_cons, List.sum_cons]
    omega

theorem largest_round_lower_bound (punishments : List Nat) (reach p : Nat)
    (h : ∀ x ∈ punishments, x ≤ reach) (hm : p ∈ punishments) : p ≤ reach :=
  h p hm

theorem reversal_for_every_admissible_round_three_count (p : Nat)
    (hl : 160 ≤ p) (hu : p ≤ 167) :
    p*127 < 23*7423 ∧ 23 < p := by omega

theorem reach_envelope_for_published_rounds (first unique : Nat)
    (hl : 160 ≤ first) (hu : first ≤ 167)
    (lower : first ≤ unique) (upper : unique ≤ first+50+31+23+6+2) :
    160 ≤ unique ∧ unique ≤ 279 := by omega

end GujaratRiskSets
