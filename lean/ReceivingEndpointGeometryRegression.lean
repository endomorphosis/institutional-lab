import ReceivingEndpointGeometry
open ReceivingEndpointGeometry

example : originPart 0 2 0 = 1 := by decide
example : destinationPart 0 2 2 = 1 := by decide
example : otherPart 0 2 1 = 1 := by decide
example : originPart 1 1 1 + destinationPart 1 1 1 + otherPart 1 1 1 = 0 := by decide
-- Pooled count-numerators share denominator 3 * 480.
example : (-11 : Int) + (-4) + (-11) = -26 := by decide
example : (-17 : Int) + (-2) + (-12) = -31 := by decide
