import Std

/-! Arithmetic and typed observation scope for a fixed empirical trace.
The declarations do not authenticate the documents or imply receipt. -/
namespace HR82PaymentDelivery

inductive QuantityUnit where
  | peopleReportedPaid | paymentsReportedSent | existingRecords | newClaims
  deriving DecidableEq

def comparable (x y : QuantityUnit) (linkedFrame : Bool) : Prop :=
  x = y ∧ linkedFrame = true

theorem different_unit_never_comparable (x y : QuantityUnit) (linkedFrame : Bool)
    (different : x ≠ y) : ¬ comparable x y linkedFrame :=
  fun h => different h.1

theorem no_link_never_comparable (x y : QuantityUnit) :
    ¬ comparable x y false := by
  simp [comparable]

theorem paid_people_not_sent_payments (linkedFrame : Bool) :
    ¬ comparable .peopleReportedPaid .paymentsReportedSent linkedFrame :=
  different_unit_never_comparable _ _ _ (by decide)

theorem sent_payments_not_existing_records (linkedFrame : Bool) :
    ¬ comparable .paymentsReportedSent .existingRecords linkedFrame :=
  different_unit_never_comparable _ _ _ (by decide)

/-- Relative day marks supplied by the fixed-date transcription. -/
def houseDay : Nat := 0
def senateDay : Nat := 38
def lawDay : Nat := 54
def launchDay : Nat := 105
def paidReportDay : Nat := 112
def sentMilestoneDay : Nat := 237

theorem legislative_gaps :
    senateDay - houseDay = 38 ∧ lawDay - senateDay = 16 ∧ lawDay - houseDay = 54 := by
  decide

theorem post_enactment_gaps :
    launchDay - lawDay = 51 ∧ paidReportDay - lawDay = 58 ∧
    sentMilestoneDay - lawDay = 183 := by
  decide

theorem distinct_payment_milestones :
    launchDay < paidReportDay ∧ paidReportDay < sentMilestoneDay ∧
    sentMilestoneDay - paidReportDay = 125 := by
  decide

end HR82PaymentDelivery
