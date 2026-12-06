import VoucherLeaseupTiming

open VoucherLeaseupTiming

example : (652 : Nat) * 1314 < 932 * 1146 :=
  day90_bands_exclude_same_shape 932 1314 652 1146
    (by decide) (by decide) (by decide) (by decide)

example : absCount (-12) + absCount (-2) + absCount 6 + absCount 8 = 28 :=
  twice_tv_at_boundary (-12) (-2) 6 8 (by decide) (by decide) (by decide) (by decide) (by decide)
