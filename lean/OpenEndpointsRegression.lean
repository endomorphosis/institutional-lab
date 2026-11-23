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

-- Positive, zero, and negative score on either side of an exact tie.
example : 0 < openPolicyScore 56 4 9 4 := by decide
example : openPolicyScore 56 4 9 5 = 0 := by decide
example : openPolicyScore 56 4 9 6 < 0 := by decide
example : ∀ hi : Int, 6 ≤ hi → openPolicyScore 56 4 9 hi < 0 := by
  intro hi h
  exact open_policy_reform_persists 56 4 9 6 hi (by decide) h (by decide)

-- The cap-five open-exit aggregate loses narrow cash but gains final food.
example : (-22 : Int) < 0 ∧ (0 : Int) < 58 :=
  (terminal_stock_reversal_iff (-22) 40 42 2 58 (by decide)).2 (by decide)

-- Alaska PFD 2024: eligible ∩ not applicant-directed, sharp lower edge.
example :
    ∃ lo ro neither : Nat,
      627030 = 15313 + lo ∧ 47705 = 15313 + ro ∧
      659422 = 15313 + lo + ro + neither :=
  (status_overlap_iff 659422 627030 47705 15313).2 (by decide)

example : 3 + 1 ≤ (2 : Nat) + 3 ∧
    ¬ (∃ a b : Nat, a+b=3+1 ∧ (a=3 ∨ a=0) ∧ a≤2 ∧ b≤3) :=
  ⟨by decide, fun h => (by decide : ¬ ((3≤(2:Nat) ∧ 1≤3) ∨ 3+1≤3))
    ((whole_sponsor_funded_iff 2 3 3 1).1 h)⟩

example : (2 : Nat) ≤ 4 ∧ 4 - 2 < 3 :=
  (earmark_priority_interval 4 3 2 (by decide)).2 (by decide)

-- Open-minus-closed stock effects in the fixed opening census.
example : (12 : Int) + (-213) < -24 :=
  (fixed_cohort_incidence_iff 24 12 (-213) (-177) (by decide)).1 (by decide)

-- Conservative enclosures on a scale of 100,000 for 2023 employment
-- shares: intra ≤ 10.23%, inter ≥ 33.81%. An 11.789-pp common allowance fails.
example (a b t : Int) (ha : a ≤ 10230) (hb : 33810 ≤ b) :
    ¬ (t - a ≤ 11789 ∧ b - t ≤ 11789) := by
  intro h
  have bound := common_target_error_floor a 10230 33810 b t 11789 ha hb h.1 h.2
  omega

-- Equal-weight synthetic bound: the cross share remains strictly higher.
example : ∀ c l : Nat, c ≤ 20 → l ≤ 10 → (10 + l) * 100 < (30 + c) * 100 :=
  (reassignment_positive_iff 30 20 10 10 100 100).2 (by decide)

-- In the 2026 employment data, the adverse endpoint is nonpositive.
example : ¬ ((115342904 + 253191337) * (957498223 : Nat) <
    217092105 * 1420096097) := by decide

-- NLIHC rounded margins: the smallest almost-mover union remains
-- at least 207 half-tenths of a percentage point above the largest mover union.
example (a b c d x y : Nat) (ha : 1399 ≤ a) (hc : c ≤ 809)
    (hd : d ≤ 383) (hx : x ≤ min a b) :
    c + d - y + 207 ≤ a + b - x := by
  omega

-- Both union extrema are attained by compatible overlap tables.
example :
    (∃ l r n : Nat, 1399 = 779 + l ∧ 779 = 779 + r ∧ 2000 = 779 + l + r + n) ∧
    (∃ l r n : Nat, 809 = 0 + l ∧ 383 = 0 + r ∧ 2000 = 0 + l + r + n) :=
  ⟨(status_overlap_iff 2000 1399 779 779).2 (by decide),
   (status_overlap_iff 2000 809 383 0).2 (by decide)⟩
