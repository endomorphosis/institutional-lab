import Std

namespace SuccessionRetention

def stay (den chance stayValue exitValue office : Int) (selected : Bool) : Bool :=
  decide (den * exitValue ≤ den * stayValue + (if selected then chance * office else 0))

theorem strict_exit_flip_iff (den chance home away office : Int) :
    (stay den chance home away office false = false ∧
      stay den chance home away office true = true) ↔
      den * home < den * away ∧ den * away ≤ den * home + chance * office := by
  simp [stay] <;> omega

theorem no_flip_without_award (den chance home away office : Int)
    (h : chance * office = 0) :
    stay den chance home away office false = stay den chance home away office true := by
  simp [stay, h]

theorem nonnegative_award_preserves_staying (den chance home away office : Int)
    (h : 0 ≤ chance * office) (hs : stay den chance home away office false = true) :
    stay den chance home away office true = true := by
  simp [stay] at hs ⊢
  omega

end SuccessionRetention

/-! One decision per household in one fixed window. A request either realizes
departure or stays unfulfilled; private intent without a recorded request is
not the target. The observer sees all departures and partitions nonmovers by
verified nonrequest, verified failed request, or missing request status. -/
namespace SuccessionRequestAudit

structure Observation where
  departed : Nat
  verifiedNoRequest : Nat
  verifiedBlocked : Nat
  unknownResident : Nat

def Observation.residents (o : Observation) : Nat :=
  o.verifiedNoRequest + o.verifiedBlocked + o.unknownResident

def Observation.compatible (o : Observation) (hiddenBlocked hiddenNoRequest : Nat) : Prop :=
  hiddenBlocked + hiddenNoRequest = o.unknownResident

def Observation.totalBlocked (o : Observation) (hiddenBlocked : Nat) : Nat :=
  o.verifiedBlocked + hiddenBlocked

def Observation.totalRequested (o : Observation) (hiddenBlocked : Nat) : Nat :=
  o.departed + o.totalBlocked hiddenBlocked

/-- Every integer in the interval is attainable, not only its endpoints. -/
theorem blocked_sharp (o : Observation) (k : Nat) :
    (∃ b s : Nat, o.compatible b s ∧ o.totalBlocked b = k) ↔
    o.verifiedBlocked ≤ k ∧ k ≤ o.verifiedBlocked + o.unknownResident := by
  simp only [Observation.compatible, Observation.totalBlocked]
  constructor
  · rintro ⟨b, s, h, rfl⟩
    omega
  · rintro ⟨lo, hi⟩
    exact ⟨k - o.verifiedBlocked, o.unknownResident - (k - o.verifiedBlocked),
      by omega, by omega⟩

theorem requests_sharp (o : Observation) (k : Nat) :
    (∃ b s : Nat, o.compatible b s ∧ o.totalRequested b = k) ↔
    o.departed + o.verifiedBlocked ≤ k ∧
      k ≤ o.departed + o.verifiedBlocked + o.unknownResident := by
  simp only [Observation.compatible, Observation.totalRequested, Observation.totalBlocked]
  constructor
  · rintro ⟨b, s, h, rfl⟩
    omega
  · rintro ⟨lo, hi⟩
    let known := o.departed + o.verifiedBlocked
    exact ⟨k - known, o.unknownResident - (k - known),
      by dsimp [known]; omega, by dsimp [known]; omega⟩

theorem complete_request_logs_identify (o : Observation)
    (complete : o.unknownResident = 0) {b s : Nat} (h : o.compatible b s) :
    o.totalBlocked b = o.verifiedBlocked ∧
      o.totalRequested b = o.departed + o.verifiedBlocked := by
  unfold Observation.compatible at h
  have bz : b = 0 := by omega
  simp [Observation.totalBlocked, Observation.totalRequested, bz]

/-- No deterministic estimator can be exact for both readings of a positive
missing cell. It already gets all the observed categories, not merely moves. -/
theorem no_exact_blocked_estimator (o : Observation) (missing : 0 < o.unknownResident) :
    ¬ ∃ estimate : Observation → Nat, ∀ b s : Nat, o.compatible b s →
      estimate o = o.totalBlocked b := by
  rintro ⟨estimate, correct⟩
  have low := correct 0 o.unknownResident (by simp [Observation.compatible])
  have high := correct o.unknownResident 0 (by simp [Observation.compatible])
  simp [Observation.totalBlocked] at low high
  omega

end SuccessionRequestAudit

/-! Measurement contract: the target requires both observed flags. A jointly
flagged row may still have a different successor identity. -/
namespace SuccessionChildLinkage

structure Row where
  closeFamily : Bool
  childScreen : Bool

def possible (r : Row) : Bool :=
  r.closeFamily && r.childScreen

def jointCount : List Row → Nat
  | [] => 0
  | r :: more => (possible r).toNat + jointCount more

inductive Completion : List Row → List Bool → Prop where
  | nil : Completion [] []
  | other (r : Row) : Completion rows bits → Completion (r :: rows) (false :: bits)
  | target (r : Row) : possible r = true →
      Completion rows bits → Completion (r :: rows) (true :: bits)

def total : List Bool → Nat
  | [] => 0
  | b :: more => b.toNat + total more

theorem completion_upper {rows bits} (h : Completion rows bits) : total bits ≤ jointCount rows := by
  induction h with
  | nil => simp [total, jointCount]
  | other r _ ih =>
    simp only [total, jointCount, Bool.toNat_false, Nat.zero_add]
    omega
  | target r p _ ih =>
    simp [total, jointCount, p]
    omega

theorem completion_attains (rows : List Row) (n : Nat) (h : n ≤ jointCount rows) :
    ∃ bits, Completion rows bits ∧ total bits = n := by
  induction rows generalizing n with
  | nil =>
    have hz : n = 0 := Nat.eq_zero_of_le_zero h
    exact ⟨[], .nil, hz.symm⟩
  | cons r rest ih =>
    by_cases small : n ≤ jointCount rest
    · obtain ⟨bits, hb, hn⟩ := ih n small
      exact ⟨false :: bits, .other r hb, by simpa [total] using hn⟩
    · have p : possible r = true := by
        cases ht : possible r <;> simp [jointCount, ht] at h ⊢
        exact False.elim (small h)
      have top : n = 1 + jointCount rest := by
        simp [jointCount, p] at h
        omega
      obtain ⟨bits, hb, hn⟩ := ih (jointCount rest) (Nat.le_refl _)
      exact ⟨true :: bits, .target r p hb, by simp [total, hn, top]⟩

theorem identified_set (rows : List Row) (n : Nat) :
    (∃ bits, Completion rows bits ∧ total bits = n) ↔ n ≤ jointCount rows := by
  constructor
  · rintro ⟨bits, hb, rfl⟩
    exact completion_upper hb
  · exact completion_attains rows n

end SuccessionChildLinkage

namespace SuccessionMortality

/-- At a fixed age, a deterministic cap predicts all or none of a same-age cohort
    survives. Error is scaled by the number alive at the conditioning age. -/
def scaledError (entry surviving : Nat) (predictAlive : Bool) : Nat :=
  if predictAlive then entry - surviving else surviving

theorem binary_error_floor (entry surviving : Nat) (predictAlive : Bool) :
    min surviving (entry - surviving) ≤ scaledError entry surviving predictAlive := by
  cases predictAlive
  · simpa [scaledError] using (Nat.min_le_left surviving (entry - surviving))
  · simpa [scaledError] using (Nat.min_le_right surviving (entry - surviving))

theorem binary_error_attains (entry surviving : Nat) :
    ∃ predictAlive, scaledError entry surviving predictAlive =
      min surviving (entry - surviving) := by
  by_cases h : surviving ≤ entry - surviving
  · exact ⟨false, by simp [scaledError, Nat.min_eq_left h]⟩
  · have hr : entry - surviving ≤ surviving := by omega
    exact ⟨true, by simp [scaledError, Nat.min_eq_right hr]⟩

end SuccessionMortality

namespace SuccessionMortality

/-- Additional interval deaths cannot restore an already lost life. Given
    valid target counts, a unique additive residual exists iff the baseline
    does not exceed the target. No ratio is identified in an empty risk set. -/
theorem remaining_deaths_iff (entry baseline target : Nat) (ht : target ≤ entry) :
    (∃ extra : Nat, baseline + extra = target ∧ extra ≤ entry - baseline) ↔
      baseline ≤ target := by
  constructor
  · rintro ⟨extra, h, _⟩
    omega
  · intro h
    exact ⟨target - baseline, by omega, by omega⟩

theorem remaining_deaths_unique (baseline target extra : Nat)
    (h : baseline + extra = target) : extra = target - baseline := by
  omega

end SuccessionMortality

namespace SuccessionMortality

/-- At a sample point strictly between two anchors, monotonicity is the
    only restriction used. An admissible split assigns deaths to the part
    before the sample point or the part after it. -/
theorem interior_survivors_iff (left right sample : Nat) :
    (∃ before after : Nat, left = sample + before ∧ sample = right + after) ↔
      right ≤ sample ∧ sample ≤ left := by
  constructor
  · rintro ⟨before, after, h₁, h₂⟩
    omega
  · rintro ⟨hl, hr⟩
    exact ⟨left - sample, sample - right, by omega, by omega⟩

end SuccessionMortality

namespace SuccessionMortality

/-- A common denominator per year cancels in a same-length comparison.
    This product is of the nonnegative annual survival numerators. -/
def survivalWindow (rate : Nat → Nat) (age : Nat) : Nat → Nat
  | 0 => 1
  | n + 1 => rate age * survivalWindow rate (age + 1) n

theorem younger_survival_ge (rate : Nat → Nat)
    (nonincreasing : ∀ a b, a ≤ b → rate b ≤ rate a) (n : Nat) :
    ∀ younger older, younger ≤ older →
      survivalWindow rate older n ≤ survivalWindow rate younger n := by
  induction n with
  | zero => intro younger older _; simp [survivalWindow]
  | succ n ih =>
    intro younger older h
    simp only [survivalWindow]
    exact Nat.mul_le_mul (nonincreasing younger older h)
      (ih (younger + 1) (older + 1) (by omega))

end SuccessionMortality

namespace SuccessionMatchBounds

/-- Binary indicator summed over a finite list of hypothetical outcomes. -/
def endCount : List Bool → Nat
  | [] => 0
  | a :: as => (if a then 1 else 0) + endCount as

theorem endCount_le_length (xs : List Bool) : endCount xs ≤ xs.length := by
  induction xs with
  | nil => simp [endCount]
  | cons a as ih =>
    cases a <;> simp [endCount] <;> omega

theorem endCount_append (xs ys : List Bool) :
    endCount (xs ++ ys) = endCount xs + endCount ys := by
  induction xs with
  | nil => simp [endCount]
  | cons a as ih => simp [endCount, ih, Nat.add_assoc]

theorem endCount_replicate_true (k : Nat) :
    endCount (List.replicate k true) = k := by
  induction k with
  | zero => rfl
  | succ k ih => simp [List.replicate_succ, endCount, ih, Nat.add_comm]

theorem endCount_replicate_false (k : Nat) :
    endCount (List.replicate k false) = 0 := by
  induction k with
  | zero => rfl
  | succ k ih => simp [List.replicate_succ, endCount, ih]

/-- With the factual sum and observed alternative sum fixed, every integer
between the end points is attained by some binary completion. This does not
assert the existence of any in-engine alternative for unsupported rows. -/
theorem contrast_iff (factual observed missing : Nat) (delta : Int) :
    (∃ xs : List Bool, xs.length = missing ∧
      delta = (factual : Int) - observed - endCount xs) ↔
    (factual : Int) - observed - missing ≤ delta ∧
      delta ≤ (factual : Int) - observed := by
  constructor
  · rintro ⟨xs, len, eq⟩
    have h := endCount_le_length xs
    omega
  · rintro ⟨lo, hi⟩
    let k := ((factual : Int) - observed - delta).toNat
    have hk : (k : Int) = (factual : Int) - observed - delta := by
      exact Int.toNat_of_nonneg (by omega)
    have hm : k ≤ missing := by omega
    refine ⟨List.replicate k true ++ List.replicate (missing - k) false, ?_, ?_⟩
    · simp [List.length_append]
      omega
    · rw [endCount_append, endCount_replicate_true, endCount_replicate_false, Nat.add_zero]
      omega

end SuccessionMatchBounds
