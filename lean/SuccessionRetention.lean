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
