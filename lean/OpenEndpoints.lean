import Std

namespace OpenEndpoints

/-- A signed county-boundary balance ignores movements between panel sites. -/
def panelNet (insideIn insideOut outsideIn outsideOut : Int) : Int :=
  insideIn + outsideIn - (insideOut + outsideOut)

theorem external_balance (insideIn insideOut outsideIn outsideOut : Int)
    (h : insideIn = insideOut) :
    panelNet insideIn insideOut outsideIn outsideOut = outsideIn - outsideOut := by
  unfold panelNet
  omega

/-- For given gross capacities, the parameter is the number of external departures. -/
theorem departures_iff (net aCap dCap d : Int) :
    (∃ a : Int, 0 ≤ a ∧ a ≤ aCap ∧ 0 ≤ d ∧ d ≤ dCap ∧ a-d=net) ↔
    max 0 (-net) ≤ d ∧ d ≤ min dCap (aCap-net) := by
  constructor
  · rintro ⟨a, ha, haCap, hd, hdCap, hn⟩
    omega
  · intro h
    exact ⟨d+net, by omega, by omega, by omega, by omega, by omega⟩

theorem net_lower_bound (a d : Int) (ha : 0 ≤ a) (hd : 0 ≤ d) :
    max (a-d) (d-a) ≤ a+d := by omega

theorem every_gross_at_fixed_net (net d : Int) (hd : max 0 (-net) ≤ d) :
    ∃ a : Int, 0 ≤ a ∧ 0 ≤ d ∧ a-d=net ∧ a+d=net+2*d := by
  exact ⟨d+net, by omega, by omega, by omega, by omega⟩

def absInt (x : Int) : Int := max x (-x)

def l1ThreePlusOutside (p0 p1 p2 pOutside q0 q1 q2 qOutside : Int) : Int :=
  absInt (p0-q0) + absInt (p1-q1) + absInt (p2-q2) + absInt (pOutside-qOutside)

/-- On a common positive denominator, this is a lower bound of pOutside/D on TV. -/
theorem closed_l1_floor (p0 p1 p2 pOutside q0 q1 q2 : Int)
    (hp : 0 ≤ pOutside) (ht : p0+p1+p2+pOutside=q0+q1+q2) :
    2*pOutside ≤ l1ThreePlusOutside p0 p1 p2 pOutside q0 q1 q2 0 := by
  unfold l1ThreePlusOutside absInt
  omega

/-- Equal denominators and exact counts allow the lower bound to be attained. -/
theorem closed_l1_sharp (p0 p1 p2 pOutside : Int)
    (h0 : 0 ≤ p0) (h1 : 0 ≤ p1) (h2 : 0 ≤ p2) (hOutside : 0 ≤ pOutside) :
    ∃ q0 q1 q2 : Int, 0 ≤ q0 ∧ 0 ≤ q1 ∧ 0 ≤ q2 ∧
      p0+p1+p2+pOutside=q0+q1+q2 ∧
      l1ThreePlusOutside p0 p1 p2 pOutside q0 q1 q2 0 = 2*pOutside := by
  refine ⟨p0+pOutside,p1,p2,?_,h1,h2,?_,?_⟩
  · omega
  · omega
  · unfold l1ThreePlusOutside absInt
    omega

/-- The strict incentive comparison after clearing a positive common denominator:
    C/(s+offset) exceeds margin exactly when this score is positive.
    C, offset and margin may be rational quantities scaled to integers. -/
def openPolicyScore (C margin offset s : Int) : Int := C - margin * (s+offset)

theorem open_policy_score_strict_antitone (C margin offset lo hi : Int)
    (hm : 0 < margin) (hs : lo < hi) :
    openPolicyScore C margin offset hi < openPolicyScore C margin offset lo := by
  have h : margin*(lo+offset) < margin*(hi+offset) :=
    Int.mul_lt_mul_of_pos_left (by omega) hm
  unfold openPolicyScore
  omega

/-- The same strict reform preference cannot reverse as hidden exterior stayers rise. -/
theorem open_policy_reform_persists (C margin offset lo hi : Int)
    (hm : 0 < margin) (hs : lo ≤ hi)
    (hlo : openPolicyScore C margin offset lo < 0) :
    openPolicyScore C margin offset hi < 0 := by
  have alternatives : lo < hi ∨ lo = hi := by omega
  rcases alternatives with h | h
  · exact Int.lt_trans (open_policy_score_strict_antitone C margin offset lo hi hm h) hlo
  · simpa [h] using hlo

/-- The limiting break-even premium still strictly favors extraction at all finite
    denominators if the positive exterior term has not vanished. -/
theorem open_policy_positive_at_zero_margin (C offset s : Int) (h : 0 < C) :
    0 < openPolicyScore C 0 offset s := by simpa [openPolicyScore] using h

/-- At odds multiplier m/q, clearing denominators in the excess above
    (m/q)*a leaves a numerator independent of the nonfocal origin mass d. -/
theorem origin_odds_correction_numerator (m q a d : Int) :
    q * (m * a * (a+d)) - (m*a) * (m*a+q*d) = m * (q-m) * a * a := by
  simp only [Int.mul_add, Int.sub_mul, Int.mul_sub]
  have h₁ : q * (m * a * a) = m * q * a * a := by ac_rfl
  have h₂ : q * (m * a * d) = m * a * (q*d) := by ac_rfl
  have h₃ : m * a * (m*a) = m * m * a * a := by ac_rfl
  rw [h₁, h₂, h₃]
  omega

/-- Under positive denominators, cross multiplication orders the two
    nonnegative excess fractions: the larger denominator gives the lower excess. -/
theorem origin_odds_cross_cap (C q m a stay d : Int)
    (hc : 0 ≤ C) (hq : 0 ≤ q) (hs : stay ≤ d) :
    C * (m*a+q*stay) ≤ C * (m*a+q*d) := by
  have h := Int.mul_le_mul_of_nonneg_left hs hq
  exact Int.mul_le_mul_of_nonneg_left (Int.add_le_add (Int.le_refl _) h) hc

/-- Scale to integer comparisons after clearing positive denominators.
    Gross room is the receipt advantage before applying exterior losses. -/
def exposureScore (gross coveredLoss residualLoss coverage : Int) : Int :=
  gross - residualLoss - coverage*coveredLoss

theorem exposure_score_interval (gross lo hi loss residual coverage : Int)
    (hc : 0 ≤ coverage) (hl : lo ≤ loss) (hh : loss ≤ hi) :
    exposureScore gross hi residual coverage ≤ exposureScore gross loss residual coverage ∧
    exposureScore gross loss residual coverage ≤ exposureScore gross lo residual coverage := by
  have a := Int.mul_le_mul_of_nonneg_left hl hc
  have b := Int.mul_le_mul_of_nonneg_left hh hc
  unfold exposureScore
  omega

theorem exposure_strict_choice (gross lo hi loss residual coverage : Int)
    (hc : 0 ≤ coverage) (hl : lo ≤ loss) (hh : loss ≤ hi) :
    (0 < exposureScore gross hi residual coverage →
      0 < exposureScore gross loss residual coverage) ∧
    (exposureScore gross lo residual coverage < 0 →
      exposureScore gross loss residual coverage < 0) := by
  have h := exposure_score_interval gross lo hi loss residual coverage hc hl hh
  omega

/-- A closed roster of applicants and a finite vacancy count both bound refill. -/
def availableRefill (applicants vacancies exits : Nat) : Nat :=
  min applicants (vacancies+exits)

theorem refill_stock_caps (applicants vacancies exits : Nat) :
    availableRefill applicants vacancies exits ≤ applicants ∧
    availableRefill applicants vacancies exits ≤ vacancies+exits := by
  unfold availableRefill
  omega

/-- At an initially full site, all executed exits can be masked in net counts
    when there are enough eligible applicants and immediate refill is allowed. -/
theorem full_site_refill_masks_exits (stock exits applicants : Nat)
    (he : exits ≤ stock) (ha : exits ≤ applicants) :
    stock-exits+availableRefill applicants 0 exits = stock := by
  unfold availableRefill
  omega

theorem no_immediate_refill_at_full_site (stock exits applicants : Nat)
    (he : 0 < exits) (hs : exits ≤ stock) :
    stock-exits+availableRefill applicants 0 0 < stock := by
  unfold availableRefill
  omega

/-- Receipt differences scaled by four for stocks (4,4,3) and (3,3,3)
    versus reform (4,4,4), at extraction receipt multiplier 5/4.
    Final occupancy is the same; weakly decreasing time weights suffice. -/
theorem waitlist_changes_sign (w0 w1 w2 : Int)
    (h0 : 0 < w0) (h1 : 0 ≤ w1) (h2 : 0 ≤ w2) (hd : w2 ≤ w0) :
    0 < (5*(4*w0+4*w1+3*w2)-4*(4*w0+4*w1+4*w2)) ∧
    (5*(3*w0+3*w1+3*w2)-4*(4*w0+4*w1+4*w2)) < 0 := by
  omega

/-- At 4/3 the delayed policy ties reform in every window separately. -/
theorem delayed_waitlist_break_even (w0 w1 w2 : Int) :
    4*(3*w0+3*w1+3*w2) = 3*(4*w0+4*w1+4*w2) := by omega

/-- Scale the no-cash-cap, three-window levy comparison by 20.
    An entrant in the first window supplies three levies; the second supplies two. -/
def weightedLevyGap20 (incumbent first second : Int) : Int :=
  5*(6*incumbent+3*first+2*second)-4*12*incumbent

theorem weighted_levy_extract_iff (incumbent first second : Int) :
    0 < weightedLevyGap20 incumbent first second ↔
    18*incumbent < 5*(3*first+2*second) := by
  unfold weightedLevyGap20
  omega

theorem weighted_levy_uniform_entrant_iff (incumbent entrant : Int) :
    0 < weightedLevyGap20 incumbent entrant entrant ↔ 18*incumbent < 25*entrant := by
  rw [weighted_levy_extract_iff]
  omega

/-- A billed levy cannot create cash or collect more than the remaining balance. -/
theorem capped_levy_conserves (cash billed treasury : Nat) :
    min billed cash ≤ cash ∧ min billed cash ≤ billed ∧
    (cash-min billed cash)+(treasury+min billed cash)=cash+treasury := by
  omega

/-- Exchange the order of two entrants with distinct exposure durations.
    This compares weighted bases or access scores, not tax rates or cash caps. -/
def prioritySwapGap (early late a b : Int) : Int :=
  early*a+late*b-(early*b+late*a)

theorem priority_swap_gap_factor (early late a b : Int) :
    prioritySwapGap early late a b = (early-late)*(a-b) := by
  simp only [prioritySwapGap, Int.sub_mul, Int.mul_sub]
  omega

theorem priority_tradeoff (early late baseA baseB gainA gainB : Int)
    (ht : late < early) (hb : baseB < baseA) (hg : gainA < gainB) :
    0 < prioritySwapGap early late baseA baseB ∧
    0 < prioritySwapGap early late gainB gainA := by
  rw [priority_swap_gap_factor, priority_swap_gap_factor]
  exact ⟨Int.mul_pos (by omega) (by omega), Int.mul_pos (by omega) (by omega)⟩

/-- If the nonexecutive aggregate is unchanged, a one-unit executive change
    crosses exactly one integer willingness threshold. -/
theorem executive_signal_threshold (peer old new cutoff : Int)
    (he : new=old+1) :
    (peer+old < cutoff ∧ cutoff ≤ peer+new) ↔ cutoff=peer+new := by omega

/-- One extra willing person can change admissions only at spare capacity. -/
theorem extra_willing_requires_spare_slot (prior vacancies : Nat) :
    min (prior+1) vacancies - min prior vacancies =
      (if prior < vacancies then 1 else 0) := by
  split <;> omega

/-- Count a single otherwise eligible outsider in one appointment window.
    A score threshold and a usable appointment are separate gates. -/
def bulletinAdmissions (score cutoff : Int) (slots : Nat) : Nat :=
  if cutoff ≤ score then min 1 slots else 0

/-- If a new bulletin crosses the cutoff, one release window can exchange
    which of two equal appointment batches makes the same candidate admissible.
    This is a one-candidate threshold statement, not a multi-window queue proof. -/
theorem publication_matches_appointment (old fresh subsequent cutoff : Int) (slots : Nat)
    (hOld : old < cutoff) (hNew : cutoff ≤ fresh) (hAfter : subsequent < cutoff) :
    (bulletinAdmissions fresh cutoff slots, bulletinAdmissions subsequent cutoff slots)
      = (min 1 slots, 0) ∧
    (bulletinAdmissions old cutoff slots, bulletinAdmissions fresh cutoff slots)
      = (0, min 1 slots) := by
  have oldIneligible : ¬ cutoff ≤ old := by omega
  have afterIneligible : ¬ cutoff ≤ subsequent := by omega
  simp [bulletinAdmissions, hNew, oldIneligible, afterIneligible]

/-- For a fully covered completion bin, any integer between the
    cumulative-count difference endpoints is realized by some count pair. -/
theorem covered_bin_overlap_iff (loA hiA loB hiB loss : Int)
    (ha : loA ≤ hiA) (hb : loB ≤ hiB) :
    (∃ a b : Int, loA ≤ a ∧ a ≤ hiA ∧ loB ≤ b ∧ b ≤ hiB ∧ loss = b-a)
      ↔ loB-hiA ≤ loss ∧ loss ≤ hiB-loA := by
  constructor
  · rintro ⟨a, b, h1, h2, h3, h4, h5⟩
    omega
  · intro h
    let a := max loA (loB-loss)
    have a1 : loA ≤ a := by dsimp [a]; omega
    have a2 : a ≤ hiA := by dsimp [a]; omega
    have b1 : loB ≤ a+loss := by dsimp [a]; omega
    have b2 : a+loss ≤ hiB := by dsimp [a]; omega
    exact ⟨a, a+loss, a1, a2, b1, b2, by omega⟩

/-- If a bin has an available and an unavailable date and no daily cap,
    any split of its total completions is arithmetically feasible. -/
theorem mixed_bin_overlap_iff (total loss : Nat) :
    (∃ outside : Nat, outside+loss = total) ↔ loss ≤ total := by
  constructor
  · rintro ⟨out, h⟩
    omega
  · intro h
    exact ⟨total-loss, by omega⟩

/-- For one bin, an unavailable-day overlap is feasible precisely
    when it fits the unavailable portion and leaves an open portion
    small enough for the remaining dates. Capacities are already summed. -/
theorem capped_bin_overlap_iff (total openCap shutCap overlap : Nat) :
    (∃ placedOpen : Nat, placedOpen ≤ openCap ∧ overlap ≤ shutCap ∧
      placedOpen + overlap = total) ↔
    total - openCap ≤ overlap ∧ overlap ≤ min total shutCap := by
  constructor
  · rintro ⟨placedOpen, ho, hs, hn⟩
    omega
  · intro h
    exact ⟨total-overlap, by omega, by omega, by omega⟩

/-- One earlier waiting candidate has a higher cutoff than a new
    candidate. Both qualify at recovery; only the low-cutoff candidate
    qualifies at the next one-slot window. Compare first serving the
    earlier candidate (rank held) versus first serving the new one. -/
theorem outage_priority_two_windows (recover later lower upper : Int)
    (hHigh : upper ≤ recover) (hLow : lower ≤ later)
    (hFall : later < upper) :
    bulletinAdmissions recover upper 1 + bulletinAdmissions later lower 1 = 2 ∧
    bulletinAdmissions recover lower 1 + bulletinAdmissions later upper 1 = 1 := by
  have recoveryLow : lower ≤ recover := by omega
  have laterNotHigh : ¬ upper ≤ later := by omega
  simp [bulletinAdmissions, hHigh, hLow, recoveryLow, laterNotHigh]

/-- Reclassifying a two-person household from inside to outside exchanges
    location, not identities or food: deducted fees go to the movement
    sink. Local treasury is carried unchanged in this accounting step. -/
theorem whole_household_exit_reclassifies_food
    (insideOutside otherOutside first second feeFirst feeSecond sink treasury : Nat)
    (hf : feeFirst ≤ first) (hs : feeSecond ≤ second) :
    (insideOutside + first + second) + otherOutside + sink + treasury =
    insideOutside + (otherOutside + (first-feeFirst) + (second-feeSecond)) +
      (sink+feeFirst+feeSecond) + treasury := by
  omega

/-- Any finite household balances across a boundary when each quoted
    debit is funded. Each pair is (opening food, movement debit). -/
theorem household_fees_balance (stocks : List (Nat × Nat))
    (funded : ∀ x ∈ stocks, x.2 ≤ x.1) :
    (stocks.map Prod.fst).sum =
      (stocks.map (fun x => x.1 - x.2)).sum + (stocks.map Prod.snd).sum := by
  induction stocks with
  | nil => simp
  | cons x xs ih =>
    have hx : x.2 ≤ x.1 := funded x (by simp)
    have hxs := ih (fun y hy => funded y (by simp [hy]))
    simp only [List.map_cons, List.sum_cons]
    omega

/-- Between crossings this accounting model provides no new resources.
    A funded return and exit therefore debit both fees, not just the net flow. -/
theorem funded_roundtrip_debits_both (food outward inward : Nat)
    (ho : outward ≤ food) (hi : inward ≤ food - outward) :
    food - outward - inward + (outward + inward) = food := by
  omega

/-- The stipend and other senior debits occur before dividends. A complete
    representable block remains precisely when authorized cash covers both. -/
theorem claim_block_after_priority_iff (authorized senior block : Nat)
    (positive : 0 < block) :
    0 < (authorized - senior) / block ↔ senior + block ≤ authorized := by
  constructor
  · intro nonzero
    by_cases enough : senior + block ≤ authorized
    · exact enough
    · have insufficient : authorized - senior < block := by omega
      rw [Nat.div_eq_of_lt insufficient] at nonzero
      omega
  · intro enough
    exact Nat.div_pos (by omega) positive

/-- Retain reserved cash only if the payee remains eligible and cannot
    yet receive it. The three entries are (receipt, held reserve, returned). -/
def reservedClaim (amount : Nat) (eligible reachable : Bool) : Nat × Nat × Nat :=
  if eligible then
    if reachable then (amount, 0, 0) else (0, amount, 0)
  else (0, 0, amount)

theorem reserved_claim_conservation (n : Nat) (eligible reachable : Bool) :
    let (paid, held, returned) := reservedClaim n eligible reachable
    paid + held + returned = n := by
  cases eligible <;> cases reachable <;> simp [reservedClaim]

/-- A payment delivered from an existing reserve is available immediately.
    An approved but undelivered payment cannot fund the current return fee. -/
theorem funded_claim_unlocks_return (food n fee buffer : Nat)
    (eligible reachable : Bool) (short : food < buffer + fee)
    (enough : buffer + fee ≤ food + n) :
    buffer + fee ≤ food + (reservedClaim n eligible reachable).1 ↔
      eligible = true ∧ reachable = true := by
  cases eligible <;> cases reachable <;> simp [reservedClaim, enough] <;> omega

/-- A window admits each request alone but no block after service
    precisely on the half-open interval between max and sum. -/
theorem cash_service_claim_exclusive_iff (cash service claim : Nat) (hc : 0 < claim) :
    (service ≤ cash ∧ claim ≤ cash ∧
      (¬ 0 < (cash - service) / claim)) ↔
    max service claim ≤ cash ∧ cash < service + claim := by
  have h := claim_block_after_priority_iff cash service claim hc
  omega

/-- Protecting a complete block before other draws guarantees that the
    exact allocator can still disburse a block. No additional cash is made. -/
theorem funded_claim_floor_survives_later_draws
    (cash block draws : Nat) (positive : 0 < block) (funded : block ≤ cash)
    (constrained : draws ≤ cash - block) :
    0 < (cash - draws) / block := by
  exact (claim_block_after_priority_iff cash draws block positive).2 (by omega)

/-- Counting only a captured unit overstates the incumbent's selected
    cash gain when own title/other receipts fall or own taxes rise. -/
theorem diversion_selected_gain_iff
    (captured titleLoss rebateLoss taxIncrease extraStipend : Int) :
    0 < captured - titleLoss - rebateLoss - taxIncrease + extraStipend ↔
      titleLoss + rebateLoss + taxIncrease < captured + extraStipend := by
  omega

/-- Tick-level net food changes telescope on a fixed account, including
    measured net changes not assigned to transaction categories. -/
theorem fixed_account_rollforward (opening : Int) (net : List Int) :
    net.foldl (fun stock flow => stock + flow) opening = opening + net.sum := by
  induction net generalizing opening with
  | nil => simp
  | cons head tail ih =>
    simp only [List.foldl_cons, List.sum_cons]
    rw [ih]
    omega

/-- If an intervention reduced selected fiscal receipts, the terminal
    private stock can still rise. The other net stock components must
    exceed the selected fiscal loss plus the change in meals eaten. -/
theorem terminal_stock_reversal_iff
    (cash other nonmeal meals terminal : Int)
    (balance : terminal = cash + other + nonmeal - meals) :
    (cash < 0 ∧ 0 < terminal) ↔
      (cash < 0 ∧ -cash + meals < other + nonmeal) := by
  omega

/-- The overlap of two reported margins is attainable precisely when
    all four cells can be filled with nonnegative population counts. -/
theorem status_overlap_iff (total left right both : Nat) :
    (∃ leftOnly rightOnly neither : Nat,
      left = both + leftOnly ∧ right = both + rightOnly ∧
      total = both + leftOnly + rightOnly + neither) ↔
    left + right ≤ total + both ∧ both ≤ min left right := by
  constructor
  · rintro ⟨leftOnly, rightOnly, neither, hLeft, hRight, hTotal⟩
    omega
  · intro h
    rcases h with ⟨hLow, hHigh⟩
    refine ⟨left - both, right - both, total - (left + right - both), ?_, ?_, ?_⟩ <;> omega

/-- A named origin can pay the whole service, while the host always pays
    intake, or the host can pay both. Pooling all cash is not this contract. -/
theorem whole_sponsor_funded_iff (origin host service intake : Nat) :
    (∃ a b : Nat, a + b = service + intake ∧ (a = service ∨ a = 0)
      ∧ a ≤ origin ∧ b ≤ host) ↔
    (service ≤ origin ∧ intake ≤ host) ∨ service + intake ≤ host := by
  constructor
  · rintro ⟨a, b, hsum, hmode, ha, hb⟩
    rcases hmode with h | h
    · left
      omega
    · right
      omega
  · intro h
    rcases h with ⟨ho, hh⟩ | hh
    · exact ⟨service, intake, rfl, Or.inl rfl, ho, hh⟩
    · exact ⟨0, service + intake, by simp, Or.inr rfl, Nat.zero_le _, hh⟩

/-- When both the pledge and the later draw fit separately, a draw reaching
    beyond unpledged cash exactly prevents payment from an unsecured quote. -/
theorem earmark_priority_interval (cash pledge draw : Nat) (backed : pledge ≤ cash) :
    (draw ≤ cash ∧ cash - draw < pledge) ↔
    (cash - pledge < draw ∧ draw ≤ cash) := by
  omega

/-- Releasing a full hold refunds the pledge, not a competing valid debit. -/
theorem earmark_refund_after_draw (cash pledge draw : Nat)
    (backed : pledge ≤ cash) (affordable : draw ≤ cash - pledge) :
    cash - pledge - draw + pledge = cash - draw := by
  omega

/-- A positive actor contrast and a negative opening-cohort contrast
    imply the other members lost more stock than the actor gained. This
    is an accounting identity for matched effects, not a welfare ordering. -/
theorem fixed_cohort_incidence_iff (actor focalOther elsewhere total : Int)
    (partition : total = actor + focalOther + elsewhere) :
    total < 0 ↔ focalOther + elsewhere < -actor := by
  omega

/-- A common prediction cannot be within an error allowance of both scopes
    when the two rounding enclosures are separated by more than twice it.
    Inputs are on a common integer scale; this does not address survey error. -/
theorem common_target_error_floor
    (actualA upperA lowerB actualB target allowance : Int)
    (a : actualA ≤ upperA) (b : lowerB ≤ actualB)
    (errA : target - actualA ≤ allowance) (errB : actualB - target ≤ allowance) :
    lowerB - upperA ≤ 2 * allowance := by
  omega

/-- A cross-scope positive share difference survives every reassignment
    of uncertain category counts exactly when the lowest cross share is
    above the highest local share. For positive denominators, compare
    shares by cross multiplication. The extremal assignment is feasible. -/
theorem reassignment_positive_iff
    (crossKnown crossUncertain localKnown localUncertain crossWeight localWeight : Nat) :
    (∀ c l : Nat, c ≤ crossUncertain → l ≤ localUncertain →
      (localKnown + l) * crossWeight < (crossKnown + c) * localWeight) ↔
      (localKnown + localUncertain) * crossWeight < crossKnown * localWeight := by
  constructor
  · intro all
    simpa using all 0 localUncertain (Nat.zero_le _) (Nat.le_refl _)
  · intro gap c l hc hl
    have localBound : (localKnown + l) * crossWeight ≤
        (localKnown + localUncertain) * crossWeight :=
      Nat.mul_le_mul_right _ (Nat.add_le_add_left hl _)
    have crossBound : crossKnown * localWeight ≤ (crossKnown + c) * localWeight :=
      Nat.mul_le_mul_right _ (by omega)
    omega

end OpenEndpoints
