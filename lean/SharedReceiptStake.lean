import Std

namespace SharedReceiptStake

def jointOK (den removed exited joint : Int) : Prop :=
  0 ≤ joint ∧ 0 ≤ removed - joint ∧ 0 ≤ exited - joint ∧
  0 ≤ den - removed - exited + joint

def minJoint (den removed exited : Int) : Int := max 0 (removed + exited - den)

def maxJoint (removed exited : Int) : Int := min removed exited

theorem jointRange (den removed exited joint : Int) :
    jointOK den removed exited joint ↔
    minJoint den removed exited ≤ joint ∧ joint ≤ maxJoint removed exited := by
  unfold jointOK minJoint maxJoint
  omega

theorem endpointsFeasible (den removed exited : Int)
    (hc : 0 ≤ removed) (hcd : removed ≤ den) (he : 0 ≤ exited) (hed : exited ≤ den) :
    jointOK den removed exited (minJoint den removed exited) ∧
    jointOK den removed exited (maxJoint removed exited) := by
  rw [jointRange, jointRange]
  unfold minJoint maxJoint
  omega

def loss (stake shift removed exited joint : Int) : Int :=
  stake * removed + shift * (exited - joint)

theorem cellAccounting (stake shift removed exited joint : Int) :
    loss stake shift removed exited joint =
      stake * (removed - joint) + stake * joint + shift * (exited - joint) := by
  simp only [loss, Int.mul_sub]
  omega

theorem additiveOvercount (stake shift removed exited joint : Int) :
    (stake * removed + shift * exited) - loss stake shift removed exited joint = shift * joint := by
  simp only [loss, Int.mul_sub]
  omega

theorem lossBounds (den stake shift removed exited joint : Int)
    (hshift : 0 ≤ shift) (hjoint : jointOK den removed exited joint) :
    loss stake shift removed exited (maxJoint removed exited) ≤ loss stake shift removed exited joint ∧
    loss stake shift removed exited joint ≤ loss stake shift removed exited (minJoint den removed exited) := by
  obtain ⟨lo, hi⟩ := (jointRange den removed exited joint).1 hjoint
  have h1 := Int.mul_le_mul_of_nonneg_left (show exited - maxJoint removed exited ≤ exited - joint by omega) hshift
  have h2 := Int.mul_le_mul_of_nonneg_left (show exited - joint ≤ exited - minJoint den removed exited by omega) hshift
  unfold loss
  omega

theorem sharedStakeContrastBounds (den stake shift cb eb jb ch eh jh : Int)
    (hshift : 0 ≤ shift) (bad : jointOK den cb eb jb) (honest : jointOK den ch eh jh) :
    loss stake shift cb eb (maxJoint cb eb) - loss stake shift ch eh (minJoint den ch eh) ≤
      loss stake shift cb eb jb - loss stake shift ch eh jh ∧
    loss stake shift cb eb jb - loss stake shift ch eh jh ≤
      loss stake shift cb eb (minJoint den cb eb) - loss stake shift ch eh (maxJoint ch eh) := by
  obtain ⟨b1, b2⟩ := lossBounds den stake shift cb eb jb hshift bad
  obtain ⟨h1, h2⟩ := lossBounds den stake shift ch eh jh hshift honest
  omega

end SharedReceiptStake
