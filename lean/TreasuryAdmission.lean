import Std

namespace TreasuryAdmission

def deficit (buffer food : Int) : Int := max 0 (buffer - food)

/-- Each pair contains the incumbent's opening food and a nonnegative credit. -/
def totalCredits : List (Int × Int) → Int
  | [] => 0
  | (_, c) :: rest => c + totalCredits rest

def openingNeed (buffer : Int) : List (Int × Int) → Int
  | [] => 0
  | (food, _) :: rest => deficit buffer food + openingNeed buffer rest

def creditedNeed (buffer : Int) : List (Int × Int) → Int
  | [] => 0
  | (food, c) :: rest => deficit buffer (food + c) + creditedNeed buffer rest

def slack (bank fixed need : Int) : Int := bank - fixed - need

def residentNeed (buffer : Int) : List Int → Int
  | [] => 0
  | food :: rest => deficit buffer food + residentNeed buffer rest

theorem credit_bounds (buffer food c : Int) (hc : 0 ≤ c) :
    0 ≤ deficit buffer food - deficit buffer (food + c) ∧
    deficit buffer food - deficit buffer (food + c) ≤ c := by
  unfold deficit
  omega

theorem total_credit_bounds (buffer : Int) (xs : List (Int × Int))
    (h : ∀ p ∈ xs, 0 ≤ p.2) :
    0 ≤ openingNeed buffer xs - creditedNeed buffer xs ∧
    openingNeed buffer xs - creditedNeed buffer xs ≤ totalCredits xs := by
  induction xs with
  | nil => simp [openingNeed, creditedNeed, totalCredits]
  | cons p rest ih =>
    have hp := h p (List.mem_cons_self)
    have hr := ih (fun q hq => h q (List.mem_cons_of_mem p hq))
    rcases p with ⟨food, c⟩
    have hh := credit_bounds buffer food c hp
    simp only [openingNeed, creditedNeed, totalCredits]
    omega

/-- A debit fully paid to incumbents loses only the part not filling their buffers. -/
theorem own_treasury_slack_loss (bank fixed buffer : Int) (xs : List (Int × Int))
    (h : ∀ p ∈ xs, 0 ≤ p.2) :
    let baseline := slack bank fixed (openingNeed buffer xs)
    let treasury := slack (bank - totalCredits xs) fixed (creditedNeed buffer xs)
    baseline - treasury = totalCredits xs - (openingNeed buffer xs - creditedNeed buffer xs) ∧
    0 ≤ baseline - treasury := by
  have hb := total_credit_bounds buffer xs h
  simp only [slack]
  omega

/-- Both arms receive identical credits; only the domestic arm pays from its bank. -/
theorem matched_external_flip_iff (bank fixed buffer : Int) (xs : List (Int × Int)) :
    let external := slack bank fixed (creditedNeed buffer xs)
    let treasury := slack (bank - totalCredits xs) fixed (creditedNeed buffer xs)
    (0 ≤ external ∧ treasury < 0) ↔ 0 ≤ external ∧ external < totalCredits xs := by
  simp only [slack]
  omega

theorem adequately_funded_need_zero (buffer : Int) (xs : List Int)
    (h : ∀ food ∈ xs, buffer ≤ food) : residentNeed buffer xs = 0 := by
  induction xs with
  | nil => rfl
  | cons food rest ih =>
    have hh := h food List.mem_cons_self
    have ht := ih (fun q hq => h q (List.mem_cons_of_mem food hq))
    simp only [residentNeed, ht, deficit]
    omega

theorem funded_move_preserves_needs (buffer : Int)
    (originKeep destinationKeep before after : List Int)
    (hbefore : ∀ food ∈ before, buffer ≤ food)
    (hafter : ∀ food ∈ after, buffer ≤ food) :
    residentNeed buffer (originKeep ++ before) = residentNeed buffer originKeep ∧
    residentNeed buffer (destinationKeep ++ after) = residentNeed buffer destinationKeep := by
  have aux (keep move : List Int) :
      residentNeed buffer (keep ++ move) =
        residentNeed buffer keep + residentNeed buffer move := by
    induction keep with
    | nil => simp [residentNeed]
    | cons x rest ih =>
      simp only [List.cons_append, residentNeed, ih]
      omega
  rw [aux originKeep before, aux destinationKeep after,
    adequately_funded_need_zero buffer before hbefore,
    adequately_funded_need_zero buffer after hafter]
  simp

end TreasuryAdmission
