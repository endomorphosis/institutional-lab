import ParcoursupReofferClock

namespace PartialReofferBounds

open ParcoursupReofferClock (timely)

theorem audited_count_bounds (early late minLinked maxLinked lateCapacity earlyCapacity : Nat)
    (hmin : minLinked ≤ early + late) (hmax : early + late ≤ maxLinked)
    (hlate : late ≤ lateCapacity) (hearly : early ≤ earlyCapacity) :
    minLinked - lateCapacity ≤ early ∧ early ≤ min maxLinked earlyCapacity := by
  constructor
  · omega
  · exact Nat.le_min.mpr ⟨by omega, hearly⟩

theorem tighter_count_window_refines (linked lo hi lo' hi' : Nat)
    (hlo : lo ≤ lo') (hhi : hi' ≤ hi) (h : lo' ≤ linked ∧ linked ≤ hi') :
    lo ≤ linked ∧ linked ≤ hi :=
  ⟨Nat.le_trans hlo h.1, Nat.le_trans h.2 hhi⟩

theorem cutoff_coverage_monotone (releases : List Nat) (limit cutoff cutoff' : Nat)
    (covered : ∀ r ∈ releases, r + limit ≤ cutoff) (h : cutoff ≤ cutoff') :
    ∀ r ∈ releases, r + limit ≤ cutoff' :=
  fun r hr => Nat.le_trans (covered r hr) h

abbrev Choice := Option (Fin 2)
abbrev World := Choice × Choice

def distinct (a b : Choice) : Bool :=
  match a, b with
  | some i, some j => decide (i ≠ j)
  | _, _ => true

def ordered (offers : Fin 2 → Nat) (r : Nat) (x : Choice) : Bool :=
  match x with
  | none => true
  | some j => decide (r ≤ offers j)

def hits (offers : Fin 2 → Nat) (r : Nat) (x : Choice) : Nat :=
  match x with
  | none => 0
  | some j => if timely r (offers j) 2 then 1 else 0

def feasible (offers : Fin 2 → Nat) (w : World) : Bool :=
  distinct w.1 w.2 && ordered offers 0 w.1 && ordered offers 1 w.2

def earlyCount (offers : Fin 2 → Nat) (w : World) : Nat :=
  hits offers 0 w.1 + hits offers 1 w.2

def validWorlds (offers : Fin 2 → Nat) (worlds : List World) : List World :=
  worlds.filter (feasible offers)

def allWorlds : List World :=
  let ids : List Choice := [none, some 0, some 1]
  ids.flatMap fun a => ids.map fun b => (a, b)

def earlyOffers (i : Fin 2) : Nat := i.val + 1
def lateOffers (i : Fin 2) : Nat := i.val + 2
def noneLinked : World := (none, none)
def inOrder : World := (some 0, some 1)
def reversed : World := (some 1, some 0)

theorem open_observables_allow_both_contrast_signs :
    feasible earlyOffers noneLinked = true ∧ feasible earlyOffers inOrder = true ∧
    feasible lateOffers noneLinked = true ∧ feasible lateOffers inOrder = true ∧
    earlyCount earlyOffers noneLinked = 0 ∧ earlyCount earlyOffers inOrder = 2 ∧
    earlyCount lateOffers noneLinked = 0 ∧ earlyCount lateOffers inOrder = 2 := by decide

theorem one_late_link_does_not_establish_a_timely_dispatch :
    feasible lateOffers (some 1, none) = true ∧
    earlyCount lateOffers (some 1, none) = 0 := by decide

theorem full_link_contrast_is_nonnegative_in_toy :
    feasible earlyOffers inOrder = true ∧ feasible earlyOffers reversed = true ∧
    feasible lateOffers inOrder = true ∧ feasible lateOffers reversed = true ∧
    (earlyCount earlyOffers inOrder, earlyCount earlyOffers reversed,
      earlyCount lateOffers inOrder, earlyCount lateOffers reversed) = (2, 2, 2, 1) := by
  decide

end PartialReofferBounds
