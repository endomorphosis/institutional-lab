import SuccessionRetention

open SuccessionRetention

example : stay 4 1 2 3 6 false = false := by decide
example : stay 4 1 2 3 6 true = true := by decide
example : stay 4 1 2 4 6 true = false := by decide
example : stay 4 1 2 3 4 true = true := by decide

open SuccessionRequestAudit

-- Hide the request record for the single resident/heir in the two priority
-- branches. Office and residence are the same whether or not they requested.
def oneUnknown : Observation := ⟨0, 0, 0, 1⟩
example : oneUnknown.compatible 0 1 ∧ oneUnknown.compatible 1 0 := ⟨rfl, rfl⟩
example : oneUnknown.totalRequested 0 = 0 ∧ oneUnknown.totalRequested 1 = 1 := by decide
example : ¬ ∃ f : Observation → Nat, ∀ b s : Nat, oneUnknown.compatible b s →
    f oneUnknown = oneUnknown.totalBlocked b :=
  no_exact_blocked_estimator oneUnknown (by decide)

-- Every feasible value in a mixed cell is possible, and values past it are not.
def mixed : Observation := ⟨7, 8, 3, 5⟩
example : ∃ b s : Nat, mixed.compatible b s ∧ mixed.totalBlocked b = 6 :=
  (blocked_sharp mixed 6).2 (by decide)
example : ¬ ∃ b s : Nat, mixed.compatible b s ∧ mixed.totalRequested b = 16 :=
  fun h => (by decide : ¬ (mixed.departed + mixed.verifiedBlocked ≤ 16 ∧
    16 ≤ mixed.departed + mixed.verifiedBlocked + mixed.unknownResident)) ((requests_sharp mixed 16).1 h)

open SuccessionChildLinkage

set_option maxRecDepth 3000

-- Both / family only / screen only / neither in the retained archive.
def age18Flags : List Row :=
  List.replicate 189 ⟨true, true⟩ ++ List.replicate 165 ⟨true, false⟩ ++
  List.replicate 21 ⟨false, true⟩ ++ List.replicate 78 ⟨false, false⟩

example : jointCount age18Flags = 189 := by decide
example : ∃ bits, Completion age18Flags bits ∧ total bits = 0 :=
  (identified_set age18Flags 0).2 (by decide)
example : ∃ bits, Completion age18Flags bits ∧ total bits = 189 :=
  (identified_set age18Flags 189).2 (by decide)
example : ¬ ∃ bits, Completion age18Flags bits ∧ total bits = 190 :=
  fun h => (by decide : ¬ (190 ≤ jointCount age18Flags)) ((identified_set age18Flags 190).1 h)

-- One numerical witness: males from age 20 to 60, Sweden 1751–1790.
-- The printed life-table counts are an input, not independently proven by Lean.
example (b : Bool) : 2775 ≤ SuccessionMortality.scaledError 5679 2775 b :=
  SuccessionMortality.binary_error_floor 5679 2775 b

-- At age 20→30, 1751–1790 female printed counts predict 485 deaths
-- among 5,939 entrants. In that scale 594 baseline deaths overshoot.
example : ¬ ∃ extra : Nat, 594 + extra = 485 ∧ extra ≤ 5939 - 594 :=
  fun h => (by decide : ¬ (594 ≤ 485))
    ((SuccessionMortality.remaining_deaths_iff 5939 594 485 (by decide)).1 h)

-- Both extremes and every integer between them fit the male 65 and 70
-- landmarks in 1751–1790. The fixed conditioning count at age 60 is 2,775.
example (n : Nat) :
    (∃ before after : Nat, 2222 = n + before ∧ n = 1609 + after) ↔
      1609 ≤ n ∧ n ≤ 2222 :=
  SuccessionMortality.interior_survivors_iff 2222 1609 n

-- Monotonicity permits equality, not only strict advantage.
example : SuccessionMortality.survivalWindow (fun _ => 99) 55 2 =
    SuccessionMortality.survivalWindow (fun _ => 99) 60 2 := by decide

example (δ : Int) :
    (∃ xs : List Bool, xs.length = 14 ∧
      δ = 5 - Int.ofNat (SuccessionMatchBounds.endCount xs)) ↔ -9 ≤ δ ∧ δ ≤ 5 := by
  simpa using SuccessionMatchBounds.contrast_iff 5 0 14 δ
