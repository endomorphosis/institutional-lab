import Std

/-! Conditional owner-incentive accounting, allowing negative incremental loss.
Each list entry represents one distinct resident; eligible means a jointly
feasible incremental departure under extraction, relative to restraint.
Signed contribution is net present owner loss after replacement, avoided costs
and all offsets. No legal permission, survey mobility or simulator event alone
establishes those assumptions. -/
namespace SignedExitLoss

structure Resident where
  contribution : Int
  deriving DecidableEq, Repr

def loss (eligible : Resident → Bool) : List Resident → Int
  | [] => 0
  | r :: rs => (if eligible r then r.contribution else 0) + loss eligible rs

def count (eligible : Resident → Bool) : List Resident → Nat
  | [] => 0
  | r :: rs => (if eligible r then 1 else 0) + count eligible rs

def extractReturn (baseline gain : Int) (eligible : Resident → Bool)
    (rs : List Resident) : Int := baseline + gain - loss eligible rs

/-- The signed owner-loss threshold does not need nonnegative contributions. -/
theorem restraint_iff (baseline gain : Int) (eligible : Resident → Bool)
    (rs : List Resident) :
    extractReturn baseline gain eligible rs ≤ baseline ↔ gain ≤ loss eligible rs := by
  unfold extractReturn; omega

/-- A per-exiter signed lower bound multiplies the exact exit count. -/
theorem exact_count_lower (eligible : Resident → Bool) (rs : List Resident)
    (minimum : Int)
    (bounded : ∀ r ∈ rs, eligible r = true → minimum ≤ r.contribution) :
    (count eligible rs : Int) * minimum ≤ loss eligible rs := by
  induction rs with
  | nil => simp [count, loss]
  | cons r rs ih =>
    have ht := ih (by intro x hx he; exact bounded x (by simp [hx]) he)
    by_cases he : eligible r = true
    · have hr := bounded r (by simp) he
      simp [count, loss, he, Int.add_mul] at *
      omega
    · simp [count, loss, he] at *; exact ht

/-- A per-exiter signed upper bound also uses the exact exit count. -/
theorem exact_count_upper (eligible : Resident → Bool) (rs : List Resident)
    (maximum : Int)
    (bounded : ∀ r ∈ rs, eligible r = true → r.contribution ≤ maximum) :
    loss eligible rs ≤ (count eligible rs : Int) * maximum := by
  induction rs with
  | nil => simp [count, loss]
  | cons r rs ih =>
    have ht := ih (by intro x hx he; exact bounded x (by simp [hx]) he)
    by_cases he : eligible r = true
    · have hr := bounded r (by simp) he
      simp [count, loss, he, Int.add_mul] at *
      omega
    · simp [count, loss, he] at *; exact ht

/-- Set expansion changes loss by exactly the newly eligible signed losses. -/
theorem expansion_identity (small large : Resident → Bool) (rs : List Resident)
    (subset : ∀ r ∈ rs, small r = true → large r = true) :
    loss large rs = loss small rs + loss (fun r => large r && !small r) rs := by
  induction rs with
  | nil => simp [loss]
  | cons r rs ih =>
    have ht := ih (by intro x hx he; exact subset x (by simp [hx]) he)
    have hr := subset r (by simp)
    cases hs : small r <;> cases hl : large r <;> simp [loss, hs, hl] at * <;> omega

/-- Only newly eligible entries need be nonnegative for expansion monotonicity. -/
theorem expansion_monotone (small large : Resident → Bool) (rs : List Resident)
    (subset : ∀ r ∈ rs, small r = true → large r = true)
    (new_nonnegative : ∀ r ∈ rs, large r = true → small r = false → 0 ≤ r.contribution) :
    loss small rs ≤ loss large rs := by
  have lower := exact_count_lower (fun r => large r && !small r) rs 0 (by
    intro r hr he
    simp only [Bool.and_eq_true, Bool.not_eq_true] at he
    have hs : small r = false := by
      cases h : small r <;> simp_all
    exact new_nonnegative r hr he.1 hs)
  have identity := expansion_identity small large rs subset
  simp only [Int.mul_zero] at lower
  omega

/-- Under the same all-else-equal payoff law, monotone loss lowers extraction return. -/
theorem expansion_disciplines (baseline gain : Int) (small large : Resident → Bool)
    (rs : List Resident)
    (subset : ∀ r ∈ rs, small r = true → large r = true)
    (new_nonnegative : ∀ r ∈ rs, large r = true → small r = false → 0 ≤ r.contribution) :
    extractReturn baseline gain large rs ≤ extractReturn baseline gain small rs := by
  have h := expansion_monotone small large rs subset new_nonnegative
  unfold extractReturn; omega

/-- An aggregate lower-loss bound is sufficient regardless of individual signs. -/
theorem lower_bound_sufficient (baseline gain lower : Int)
    (eligible : Resident → Bool) (rs : List Resident)
    (bounded : lower ≤ loss eligible rs) (covers : gain ≤ lower) :
    extractReturn baseline gain eligible rs ≤ baseline := by
  exact (restraint_iff baseline gain eligible rs).mpr (by omega)

/-- An aggregate upper-loss bound below gain forces strict extraction preference. -/
theorem upper_bound_extracts (baseline gain upper : Int)
    (eligible : Resident → Bool) (rs : List Resident)
    (bounded : loss eligible rs ≤ upper) (below : upper < gain) :
    baseline < extractReturn baseline gain eligible rs := by
  unfold extractReturn; omega

/-- If added departures save the owner money, extraction return strictly rises. -/
theorem negative_added_loss_weakens (baseline gain : Int)
    (small large : Resident → Bool) (rs : List Resident)
    (subset : ∀ r ∈ rs, small r = true → large r = true)
    (negative : loss (fun r => large r && !small r) rs < 0) :
    extractReturn baseline gain small rs < extractReturn baseline gain large rs := by
  have h := expansion_identity small large rs subset
  unfold extractReturn; omega

/-- Fixed ending absence, with its discounted receipt loss and a pre-end
    receipt loss that applies only to early departures. -/
def timingLoss (early : Bool) (preEnd ending : Int) : Int :=
  ending + (if early then preEnd else 0)

theorem timing_separates_incentive (gain preEnd ending : Int)
    (lateExtracts : ending < gain) (earlyRestrains : gain ≤ ending + preEnd) :
    0 < gain - timingLoss false preEnd ending ∧
    gain - timingLoss true preEnd ending ≤ 0 := by
  simp [timingLoss]
  omega

/-- Adding the same observed terminal departure to both cases does not
    allow any Boolean decision rule on that endpoint alone. -/
theorem endpoint_cannot_classify_timing (gain preEnd ending : Int)
    (lateExtracts : ending < gain) (earlyRestrains : gain ≤ ending + preEnd) :
    ¬ ∃ classifier : Bool → Bool,
        ∀ early : Bool, classifier true = decide (gain ≤ timingLoss early preEnd ending) := by
  rintro ⟨classifier, heq⟩
  have h1 : classifier true = true := by
    simpa [timingLoss, earlyRestrains] using heq true
  have h2 : classifier true = false := by
    have h : ¬ gain ≤ ending := by omega
    simpa [timingLoss, h] using heq false
  rw [h1] at h2
  contradiction

end SignedExitLoss
