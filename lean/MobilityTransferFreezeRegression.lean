import MobilityTransferFreeze
example : (2*4 + (3-2)*6) + (2*6 + (3-2)*4) = (3*10 : Int) :=
  MobilityTransferFreeze.two_category_blend_preserves_mass 2 3 10 4 6 6 4 (by decide) (by decide)
