import Std

/-! Sum of rate bases retained after common proportional compression, in exact
common units. Shares and book amounts are already in comparable units. These
identities do not assert that a budget transfer is an observed assessment loss. -/
namespace RecipientLossAnchor

structure Book where
  oldBase : Int
  newBase : Int

def oldJoint (a : Int) (x : Book) : Int := a * x.oldBase
def newJoint (b : Int) (x : Book) : Int := b * x.newBase
def protectedLoss (c : Int) (x : Book) : Int := c * x.oldBase - c * x.newBase
def increment (a b : Int) (x : Book) : Int := newJoint b x - oldJoint a x

/-- Cross-multiplied identity: the old bill is the current bill translated
to the old rate plus the old-rate value of lost retained base. -/
theorem old_bill_from_recipient (a b c : Int) (x : Book) :
    b * (c * oldJoint a x) =
      a * (c * newJoint b x) + a * (b * protectedLoss c x) := by
  simp only [oldJoint, newJoint, protectedLoss, Int.mul_sub]
  rw [Int.mul_left_comm b c, Int.mul_left_comm b a, ← Int.mul_left_comm a c,
      Int.mul_left_comm c b x.oldBase, Int.mul_left_comm c b x.newBase]
  omega

/-- The same current joint bill and same isolated positive-rate recipient loss
identify the old joint bill and the increment, even if parcels differ. -/
theorem identifies_increment (a b c : Int) (x y : Book)
    (hb : b ≠ 0) (hc : c ≠ 0)
    (sameNew : newJoint b x = newJoint b y)
    (sameLoss : protectedLoss c x = protectedLoss c y) :
    increment a b x = increment a b y := by
  have hx := old_bill_from_recipient a b c x
  have hy := old_bill_from_recipient a b c y
  rw [sameNew, sameLoss, ← hy] at hx
  have hold := Int.eq_of_mul_eq_mul_left hc (Int.eq_of_mul_eq_mul_left hb hx)
  simp only [increment, sameNew, hold]

/-- With a fixed current retained base, more recipient displacement means
less of the gross City rate uplift is new City assessment. -/
theorem displacement_reduces_increment (a b c : Int) (x y : Book)
    (ha : 0 ≤ a) (hc : 0 < c) (sameBase : x.newBase = y.newBase)
    (lossOrder : protectedLoss c x ≤ protectedLoss c y) :
    increment a b y ≤ increment a b x := by
  unfold protectedLoss at lossOrder
  rw [sameBase] at lossOrder
  have hcold : c * x.oldBase ≤ c * y.oldBase := by omega
  have ho : x.oldBase ≤ y.oldBase := by
    by_cases h : x.oldBase ≤ y.oldBase
    · exact h
    · have ht : y.oldBase < x.oldBase := by omega
      have hh := Int.mul_lt_mul_of_pos_left ht hc
      omega
  have h := Int.mul_le_mul_of_nonneg_left ho ha
  simp only [increment, newJoint, oldJoint, sameBase]
  exact Int.sub_le_sub_left h _

/-- Reported payment as a fraction of a comparable loss, using a shared
share denominator. No minimum share is presumed unless supplied. -/
theorem payment_envelope (scale payment loss lo hi : Int)
    (hl : 0 ≤ loss) (share : Int) (hlo : lo ≤ share) (hhi : share ≤ hi)
    (linked : scale * payment = share * loss) :
    lo * loss ≤ scale * payment ∧ scale * payment ≤ hi * loss := by
  rw [linked]
  exact ⟨Int.mul_le_mul_of_nonneg_right hlo hl, Int.mul_le_mul_of_nonneg_right hhi hl⟩

end RecipientLossAnchor
