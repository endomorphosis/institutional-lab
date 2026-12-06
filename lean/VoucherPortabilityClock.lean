import Std

namespace VoucherPortabilityClock

def resumedExpiry (expiry filed notice : Nat) : Nat := expiry + (notice - filed)

theorem days_remaining_preserved (expiry filed notice : Nat)
    (hfile : filed ≤ expiry) (hnotice : filed ≤ notice) :
    resumedExpiry expiry filed notice - notice = expiry - filed := by
  unfold resumedExpiry
  omega

theorem renewed_term_window (expiry filed notice day : Nat)
    (hfile : filed ≤ expiry) (hnotice : filed ≤ notice) (hday : notice ≤ day) :
    day ≤ resumedExpiry expiry filed notice ↔ day - notice ≤ expiry - filed := by
  unfold resumedExpiry
  omega

def noTimelyFiling (expiry cutoff coverage : Nat) (filingSeen : Bool) : Prop :=
  expiry < cutoff ∧ expiry ≤ coverage ∧ filingSeen = false

theorem no_timely_filing_requires_coverage (expiry cutoff coverage : Nat)
    (seen : Bool) (h : noTimelyFiling expiry cutoff coverage seen) :
    expiry ≤ coverage ∧ seen = false :=
  ⟨h.2.1, h.2.2⟩

def visibleEffectiveContract (effective executed recorded cutoff : Nat) : Prop :=
  effective ≤ cutoff ∧ executed ≤ recorded ∧ recorded ≤ cutoff

theorem no_contract_before_execution (effective executed recorded cutoff : Nat)
    (h : visibleEffectiveContract effective executed recorded cutoff) :
    executed ≤ cutoff :=
  Nat.le_trans h.2.1 h.2.2

theorem equal_endpoint_different_approval_clocks :
    ∃ first second endDay : Nat,
      first ≤ 95 ∧ 95 < second ∧ first ≤ endDay ∧ second ≤ endDay := by
  exact ⟨60, 105, 110, by decide⟩

end VoucherPortabilityClock
