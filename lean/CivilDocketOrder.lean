import Lean

namespace CivilDocketOrder

def consistent (shown actual : Int) : Prop :=
  2 * shown - 1 ≤ actual ∧ actual ≤ 2 * shown + 1

theorem separated_printed_order (a b x y : Int)
    (ha : consistent a x) (hb : consistent b y) (h : a + 2 ≤ b) : x < y := by
  unfold consistent at ha hb
  omega

theorem opposite_orders_persist (ml mr al ar ml' mr' al' ar' : Int)
    (hml : consistent ml ml') (hmr : consistent mr mr')
    (hal : consistent al al') (har : consistent ar ar')
    (hm : ml + 2 ≤ mr) (ha : ar + 2 ≤ al) :
    ml' < mr' ∧ ar' < al' :=
  ⟨separated_printed_order ml mr ml' mr' hml hmr hm,
   separated_printed_order ar al ar' al' har hal ha⟩

theorem one_unit_order_can_tie (a : Int) :
    consistent a (2 * a + 1) ∧ consistent (a + 1) (2 * a + 1) := by
  unfold consistent
  omega

end CivilDocketOrder
