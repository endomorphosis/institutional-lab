import Std

/-! Conditional bookkeeping and local decision constraints, not a refinement of
Python, an ecological viability theorem, or a causal population effect. -/
namespace RecruitmentAccounting

-- One mutually exclusive outcome per newborn at a fixed observation horizon and chosen recruitment endpoint.
-- Death before maturity competes with reaching maturity; horizon exhaustion is
-- censoring, not survival. A post-maturity death here occurs before the endpoint.
-- Recruited means the endpoint was observed, even if death followed later.
inductive Outcome where
  | preMaturityDeath | juvenileCensored | postMaturityDeath | recruited | adultCensored
  deriving DecidableEq, Repr

def count (o : Outcome) (xs : List Outcome) : Nat :=
  (xs.filter (· == o)).length

def matured (xs : List Outcome) : Nat :=
  count .postMaturityDeath xs + count .recruited xs + count .adultCensored xs

theorem cohortPartition (xs : List Outcome) :
    xs.length = count .preMaturityDeath xs + count .juvenileCensored xs +
      count .postMaturityDeath xs + count .recruited xs + count .adultCensored xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    cases x <;> simp_all [count, List.filter_cons] <;> omega

-- Both endpoint tables sum to births, with different competing-risk sets.
theorem endpointPartitions (xs : List Outcome) :
    xs.length = matured xs + count .preMaturityDeath xs + count .juvenileCensored xs ∧
    xs.length = count .recruited xs +
      (count .preMaturityDeath xs + count .postMaturityDeath xs) +
      (count .juvenileCensored xs + count .adultCensored xs) := by
  have h := cohortPartition xs
  unfold matured
  omega

theorem recruitmentBoundAndMaturityGap (xs : List Outcome) :
    count .recruited xs ≤ matured xs ∧
    matured xs - count .recruited xs =
      count .postMaturityDeath xs + count .adultCensored xs := by
  unfold matured; omega

-- A concrete competing-death witness: maturation does not imply recruitment.
theorem maturationDoesNotImplyRecruitment :
    matured [.postMaturityDeath] = 1 ∧ count .recruited [.postMaturityDeath] = 0 := by
  decide

-- Birth begins at age/hunger zero. With every meal incomplete, hunger equals
-- elapsed ticks. The engine tests starvation and age death BEFORE maturation.
def unfedMatures (maturity starvation maximumAge : Nat) : Prop :=
  0 < maturity ∧ maturity < starvation ∧ maturity < maximumAge

instance (m s a : Nat) : Decidable (unfedMatures m s a) :=
  inferInstanceAs (Decidable (0 < m ∧ m < s ∧ m < a))

theorem unfedMaturityThreshold (maturity starvation maximumAge : Nat)
    (hm : 0 < maturity) (ha : maturity < maximumAge) :
    unfedMatures maturity starvation maximumAge ↔ maturity < starvation := by
  simp [unfedMatures, hm, ha]

-- Exact fully-fed juvenile budget: 2 food per meal; no work/other inflows.
def coversMeals (food ticks : Nat) : Prop := 2 * ticks ≤ food

instance (f t : Nat) : Decidable (coversMeals f t) :=
  inferInstanceAs (Decidable (2*t ≤ f))

theorem juvenileFundingGap (endowment transfers ticks : Nat) :
    coversMeals (endowment + transfers) ticks ↔
      2 * ticks - endowment ≤ transfers := by
  unfold coversMeals; omega

-- Care and birth endowment are internal transfers. Only the birth cost is a
-- sink here; post-transfer stocks assumed feasible, so Int avoids truncation.
theorem transferAndBirthLedger (a b child each ea eb care : Int) :
    (a-each-ea-care) + (b-each-eb) + (child+ea+eb+care) =
      a+b+child-2*each := by omega

-- Food values are measured at the same sequential bond decision, after meals.
def bondFeasible (reserve cost foodA foodB : Nat) : Prop :=
  reserve + cost ≤ foodA ∧ reserve + cost ≤ foodB

instance (r c a b : Nat) : Decidable (bondFeasible r c a b) :=
  inferInstanceAs (Decidable (r+c ≤ a ∧ r+c ≤ b))

theorem lowerReserveExpandsLocalFeasibleSet (low high cost a b : Nat)
    (h : low ≤ high) (hf : bondFeasible high cost a b) :
    bondFeasible low cost a b := by unfold bondFeasible at *; omega

def birthAffordable (each ea eb a b : Nat) : Prop :=
  each + ea ≤ a ∧ each + eb ≤ b

instance (c ea eb a b : Nat) : Decidable (birthAffordable c ea eb a b) :=
  inferInstanceAs (Decidable (c+ea ≤ a ∧ c+eb ≤ b))

-- The reserve is not a debit. At a fixed food state lowering it changes no
-- birth price; even a feasible zero-cost/zero-reserve bond can be unfunded.
theorem freeBondDoesNotFundBirth :
    bondFeasible 0 0 0 0 ∧ ¬ birthAffordable 2 0 0 0 0 := by
  simp [bondFeasible, birthAffordable]

theorem bondPaymentLeavesBirthThreshold (reserve cost each ea eb a b : Nat)
    (hf : bondFeasible reserve cost a b) :
    birthAffordable each ea eb (a-cost) (b-cost) ↔
      cost+each+ea ≤ a ∧ cost+each+eb ≤ b := by
  unfold bondFeasible at hf
  unfold birthAffordable
  omega

-- Each event has two distinct parents. Summing parent credits counts two,
-- not one, even when the same parents participate in multiple events.
def parentCredits (births : Nat) : Nat := 2 * births

theorem biparentalCreditGuard (births credits : Nat)
    (h : credits = parentCredits births) :
    credits / 2 = births ∧ (0 < births → births < credits) := by
  unfold parentCredits at h
  omega

end RecruitmentAccounting
