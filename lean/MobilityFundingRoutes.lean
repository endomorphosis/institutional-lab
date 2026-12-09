import Std

/-! Local arithmetic for three synthetic voucher-mobility funding routes.
The residence and confirmed budget status are inputs, not inferred facts.
No claim about applicable law, actual administration, or measured payment
follows from these definitions. -/
namespace MobilityFundingRoutes

inductive Party where
  | origin | host
  deriving DecidableEq

inductive Route where
  | billing | absorption | reciprocal
  deriving DecidableEq

structure Routing where
  hapBudget : Party
  ownerPayor : Party
  voucherAdmin : Party
  inspector : Party
  deriving DecidableEq

def routing : Route → Routing
  | .billing => ⟨.origin, .host, .host, .host⟩
  | .absorption => ⟨.host, .host, .host, .host⟩
  | .reciprocal => ⟨.origin, .origin, .origin, .host⟩

/-- Only the ordinary branch: reciprocal agreement is not inferred here. -/
def resolveOrdinary (intendedAbsorption hostFundingConfirmed : Bool) : Route :=
  if intendedAbsorption && hostFundingConfirmed then .absorption else .billing

structure Record where
  residence : Party
  route : Route
  deriving DecidableEq

def ordinaryRecord (residence : Party) (intendedAbsorption hostFundingConfirmed : Bool) : Record :=
  ⟨residence, resolveOrdinary intendedAbsorption hostFundingConfirmed⟩

/-- Authorized due in this example is HAP only, not fees or an actual settlement. -/
def billDue (route : Route) (scheduled : Nat) : Nat :=
  if route = .billing then scheduled else 0

def settlement (scheduled originReady releaseLimit : Nat) : Nat :=
  min scheduled (min originReady releaseLimit)

def ownerPaid (route : Route) (scheduled originReady hostReady releaseLimit : Nat) : Nat :=
  match route with
  | .billing => min scheduled (hostReady + settlement scheduled originReady releaseLimit)
  | .absorption => min scheduled hostReady
  | .reciprocal => min scheduled originReady

theorem billing_budget_admin_diverge :
    (routing .billing).hapBudget ≠ (routing .billing).voucherAdmin ∧
      (routing .billing).ownerPayor = (routing .billing).voucherAdmin := by
  decide

theorem inspection_is_host (route : Route) : (routing route).inspector = .host := by
  cases route <;> rfl

theorem shortfall_changes_not_residence (home : Party) :
    (ordinaryRecord home true false).route = .billing ∧
      (ordinaryRecord home true true).route = .absorption ∧
      (ordinaryRecord home true false).residence = (ordinaryRecord home true true).residence := by
  exact ⟨rfl, rfl, rfl⟩

theorem fully_ready_equal (scheduled originReady hostReady releaseLimit : Nat)
    (originCovers : scheduled ≤ originReady) (hostCovers : scheduled ≤ hostReady) :
    ownerPaid .billing scheduled originReady hostReady releaseLimit = scheduled ∧
      ownerPaid .absorption scheduled originReady hostReady releaseLimit = scheduled ∧
      ownerPaid .reciprocal scheduled originReady hostReady releaseLimit = scheduled := by
  have billingCovers : scheduled ≤ hostReady + settlement scheduled originReady releaseLimit := by
    omega
  simp [ownerPaid, Nat.min_eq_left billingCovers, Nat.min_eq_left hostCovers,
    Nat.min_eq_left originCovers]

theorem settlement_caps (scheduled originReady releaseLimit : Nat) :
    settlement scheduled originReady releaseLimit ≤ scheduled ∧
      settlement scheduled originReady releaseLimit ≤ originReady ∧
      settlement scheduled originReady releaseLimit ≤ releaseLimit := by
  unfold settlement
  omega

/-- At the same positive authorized claim a blocked release settles zero
    but a fully ready released origin can settle the entire claim. -/
theorem claim_is_not_settlement (scheduled : Nat) (positive : 0 < scheduled) :
    billDue .billing scheduled = scheduled ∧
      settlement scheduled scheduled 0 = 0 ∧
      settlement scheduled scheduled scheduled = scheduled ∧
      settlement scheduled scheduled 0 ≠ billDue .billing scheduled := by
  have nonzero : scheduled ≠ 0 := by omega
  simp [billDue, settlement, Ne.symm nonzero]

/-- If the origin releases nothing by the due date, full payment is still
    possible exactly when the host can bridge the entire face itself. -/
theorem late_release_host_bridge (scheduled originReady hostReady : Nat) :
    ownerPaid .billing scheduled originReady hostReady 0 = scheduled ↔ scheduled ≤ hostReady := by
  simp only [ownerPaid, settlement, Nat.min_zero, Nat.add_zero]
  omega

/-- Two records can retain the same host residence as an opening host
    residence, and pay the same owner amount, yet encode different payors.
    Thus even an unchanged residence plus observed owner amount does not
    select a fiscal route in this synthetic case set. -/
theorem no_move_no_fiscal_id :
    ∃ a b : Record, a.residence = .host ∧ b.residence = .host ∧
      ownerPaid a.route 10 10 10 10 = ownerPaid b.route 10 10 10 10 ∧
      (routing a.route).ownerPayor ≠ (routing b.route).ownerPayor := by
  refine ⟨⟨.host, .billing⟩, ⟨.host, .reciprocal⟩, ?_⟩
  decide

end MobilityFundingRoutes
