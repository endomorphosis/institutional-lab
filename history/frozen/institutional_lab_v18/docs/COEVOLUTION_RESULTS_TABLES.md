# v0.7 complete primary outcome tables

All means use eight seed blocks after averaging three site assignments. Approximate
t95 intervals describe model-seed variation only; they are unadjusted across many
comparisons. Full metrics and missing-block counts remain in the JSON summaries.

## All multichannel conditions

| Ecology / condition | Final population | Births | Population-time/founder | Cultural copies | Institution adoptions |
|---|---:|---:|---:|---:|---:|
| abundant/reference | 97.92 | 609.75 | 193.41 | 546.50 | 0.83 |
| abundant/zero_genetic_expression | 88.62 | 555.58 | 177.22 | 499.46 | 0.42 |
| abundant/zero_horizontal_cultural_learning | 76.50 | 506.92 | 162.71 | 0.00 | 0.75 |
| abundant/both_zero | 76.50 | 500.50 | 160.82 | 0.00 | 0.83 |
| abundant/zero_institutional_imitation | 80.88 | 525.38 | 168.12 | 477.67 | 0.00 |
| constrained/reference | 7.17 | 119.79 | 42.85 | 107.58 | 0.54 |
| constrained/zero_genetic_expression | 11.67 | 145.08 | 50.57 | 126.62 | 0.54 |
| constrained/zero_horizontal_cultural_learning | 6.25 | 119.04 | 42.98 | 0.00 | 0.46 |
| constrained/both_zero | 8.83 | 136.08 | 48.10 | 0.00 | 0.54 |
| constrained/zero_institutional_imitation | 8.00 | 128.12 | 46.06 | 115.50 | 0.00 |
| scarce/reference | 0.00 | 11.08 | 6.72 | 16.67 | 0.04 |
| scarce/zero_genetic_expression | 0.00 | 9.88 | 6.57 | 16.21 | 0.12 |
| scarce/zero_horizontal_cultural_learning | 0.00 | 10.67 | 6.75 | 0.00 | 0.04 |
| scarce/both_zero | 0.00 | 10.00 | 6.68 | 0.00 | 0.08 |
| scarce/zero_institutional_imitation | 0.00 | 11.08 | 6.73 | 17.12 | 0.00 |

## Every prespecified mutant versus its matched neutral marker

Final mass counts inherited locus origins for genetic arms and fractional learned-profile influence for cultural arms. These units are not interchangeable.

| Ecology / mutant | Mutant / neutral final mass | Paired difference [t95] | Mutant / neutral loss before world extinction | Mutant / neutral right-censoring |
|---|---:|---|---|---|
| abundant/rare_help_allele | 5.17 / 3.42 | 1.75 [-3.04, 6.54] | 0.71 / 0.79 | 0.29 / 0.21 |
| abundant/rare_low_help_allele | 4.08 / 2.17 | 1.92 [-0.44, 4.28] | 0.79 / 0.88 | 0.21 / 0.12 |
| abundant/rare_hostility_allele | 3.33 / 4.67 | -1.33 [-6.03, 3.36] | 0.75 / 0.75 | 0.25 / 0.25 |
| abundant/rare_low_hostility_allele | 4.54 / 1.00 | 3.54 [-0.64, 7.73] | 0.75 / 0.88 | 0.25 / 0.12 |
| abundant/rare_cultural_bias | 2.69 / 3.02 | -0.33 [-1.99, 1.32] | 0.50 / 0.50 | 0.50 / 0.50 |
| abundant/rare_low_cultural_bias | 3.61 / 3.02 | 0.59 [-1.56, 2.73] | 0.46 / 0.50 | 0.54 / 0.50 |
| constrained/rare_help_allele | 0.00 / 0.00 | 0.00 [0.00, 0.00] | 0.96 / 0.96 | 0.00 / 0.00 |
| constrained/rare_low_help_allele | 0.12 / 0.12 | 0.00 [0.00, 0.00] | 0.96 / 0.96 | 0.00 / 0.00 |
| constrained/rare_hostility_allele | 0.21 / 0.21 | 0.00 [0.00, 0.00] | 0.96 / 0.96 | 0.04 / 0.04 |
| constrained/rare_low_hostility_allele | 0.00 / 0.00 | 0.00 [0.00, 0.00] | 1.00 / 1.00 | 0.00 / 0.00 |
| constrained/rare_cultural_bias | 0.02 / 0.06 | -0.04 [-0.16, 0.09] | 0.88 / 0.88 | 0.08 / 0.08 |
| constrained/rare_low_cultural_bias | 0.00 / 0.06 | -0.06 [-0.17, 0.05] | 0.96 / 0.88 | 0.00 / 0.08 |
| scarce/rare_help_allele | 0.00 / 0.00 | 0.00 [0.00, 0.00] | 1.00 / 1.00 | 0.00 / 0.00 |
| scarce/rare_low_help_allele | 0.00 / 0.00 | 0.00 [0.00, 0.00] | 0.96 / 1.00 | 0.00 / 0.00 |
| scarce/rare_hostility_allele | 0.00 / 0.00 | 0.00 [0.00, 0.00] | 1.00 / 1.00 | 0.00 / 0.00 |
| scarce/rare_low_hostility_allele | 0.00 / 0.00 | 0.00 [0.00, 0.00] | 1.00 / 0.96 | 0.00 / 0.00 |
| scarce/rare_cultural_bias | 0.00 / 0.00 | 0.00 [0.00, 0.00] | 1.00 / 1.00 | 0.00 / 0.00 |
| scarce/rare_low_cultural_bias | 0.00 / 0.00 | 0.00 [0.00, 0.00] | 0.96 / 1.00 | 0.00 / 0.00 |

## All institutional robustness conditions

NM = neo-monarchy; RV = resident voting; H = hereditary. Population differences are paired within seed after assignment averaging.

| Ecology / condition | NM population | RV population | H population | RV−NM [t95] | H−NM [t95] |
|---|---:|---:|---:|---|---|
| abundant/reference | 27.17 | 34.04 | 36.71 | 6.88 [-3.06, 16.81] | 9.54 [0.25, 18.84] |
| abundant/cheap_exit | 17.54 | 43.17 | 31.96 | 25.62 [16.21, 35.04] | 14.42 [3.69, 25.14] |
| abundant/costly_exit | 20.42 | 41.54 | 36.12 | 21.12 [11.89, 30.36] | 15.71 [5.37, 26.04] |
| abundant/short_owner_horizon | 11.17 | 45.25 | 37.75 | 34.08 [26.80, 41.37] | 26.58 [16.72, 36.45] |
| abundant/weak_accountability | 23.92 | 42.29 | 39.38 | 18.38 [8.22, 28.53] | 15.46 [8.03, 22.89] |
| abundant/strong_accountability | 18.42 | 44.12 | 37.00 | 25.71 [19.32, 32.10] | 18.58 [10.57, 26.59] |
| constrained/reference | 3.38 | 2.29 | 1.50 | -1.08 [-3.83, 1.66] | -1.88 [-2.90, -0.85] |
| constrained/cheap_exit | 4.25 | 4.38 | 3.79 | 0.12 [-2.20, 2.45] | -0.46 [-3.35, 2.43] |
| constrained/costly_exit | 1.62 | 3.17 | 1.88 | 1.54 [-0.81, 3.89] | 0.25 [-1.19, 1.69] |
| constrained/short_owner_horizon | 2.42 | 2.25 | 3.79 | -0.17 [-1.66, 1.33] | 1.38 [-0.82, 3.57] |
| constrained/weak_accountability | 2.88 | 4.33 | 4.33 | 1.46 [-1.06, 3.97] | 1.46 [-0.98, 3.90] |
| constrained/strong_accountability | 3.62 | 4.67 | 4.08 | 1.04 [-0.82, 2.90] | 0.46 [-1.14, 2.06] |
| scarce/reference | 0.00 | 0.00 | 0.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| scarce/cheap_exit | 0.00 | 0.00 | 0.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| scarce/costly_exit | 0.00 | 0.00 | 0.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| scarce/short_owner_horizon | 0.00 | 0.00 | 0.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| scarce/weak_accountability | 0.00 | 0.00 | 0.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| scarce/strong_accountability | 0.00 | 0.00 | 0.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |

### Population-time and reproduction, all three governments

| Ecology / condition | NM / RV / H population-time per founder | NM / RV / H matured offspring |
|---|---|---|
| abundant/reference | 156.47 / 209.36 / 214.40 | 159.79 / 213.17 / 219.83 |
| abundant/cheap_exit | 108.44 / 258.21 / 207.36 | 112.88 / 260.92 / 209.92 |
| abundant/costly_exit | 119.05 / 233.30 / 215.76 | 120.38 / 239.71 / 221.42 |
| abundant/short_owner_horizon | 78.14 / 273.83 / 221.82 | 79.17 / 277.08 / 230.12 |
| abundant/weak_accountability | 129.76 / 257.23 / 231.47 | 133.83 / 261.33 / 238.33 |
| abundant/strong_accountability | 103.97 / 262.39 / 231.79 | 106.96 / 266.46 / 236.88 |
| constrained/reference | 45.67 / 43.38 / 39.50 | 43.58 / 39.29 / 35.25 |
| constrained/cheap_exit | 51.55 / 54.65 / 56.02 | 49.08 / 51.12 / 53.62 |
| constrained/costly_exit | 38.98 / 51.57 / 41.91 | 35.83 / 47.83 / 37.33 |
| constrained/short_owner_horizon | 40.15 / 47.99 / 58.48 | 36.71 / 43.96 / 56.46 |
| constrained/weak_accountability | 40.51 / 60.72 / 51.58 | 39.12 / 57.54 / 48.83 |
| constrained/strong_accountability | 44.13 / 57.60 / 55.96 | 42.12 / 55.71 / 51.83 |
| scarce/reference | 6.74 / 6.70 / 6.74 | 3.58 / 3.88 / 3.62 |
| scarce/cheap_exit | 6.88 / 6.62 / 6.72 | 3.88 / 3.46 / 3.79 |
| scarce/costly_exit | 6.60 / 6.64 / 6.75 | 3.54 / 3.67 / 3.62 |
| scarce/short_owner_horizon | 6.79 / 6.66 / 6.76 | 3.79 / 3.54 / 3.79 |
| scarce/weak_accountability | 7.00 / 6.79 / 6.86 | 3.79 / 3.67 / 3.62 |
| scarce/strong_accountability | 6.68 / 6.57 / 6.65 | 3.12 / 3.79 / 3.46 |

### Marker-time and fate contrasts, including extinct endpoints

| Ecology / mutant | Cumulative marker-time difference [t95] | Loss-before-world-extinction difference [t95] | Local-fixation-observed difference [t95] |
|---|---|---|---|
| abundant/rare_help_allele | 96.17 [-101.53, 293.86] | -0.08 [-0.28, 0.11] | 0.08 [-0.21, 0.37] |
| abundant/rare_low_help_allele | 82.71 [-34.54, 199.96] | -0.08 [-0.21, 0.05] | -0.08 [-0.21, 0.05] |
| abundant/rare_hostility_allele | -49.33 [-341.71, 243.05] | 0.00 [-0.21, 0.21] | -0.04 [-0.22, 0.14] |
| abundant/rare_low_hostility_allele | 197.12 [-23.87, 418.12] | -0.12 [-0.27, 0.02] | 0.12 [-0.13, 0.38] |
| abundant/rare_cultural_bias | -35.89 [-118.94, 47.17] | 0.00 [-0.21, 0.21] | 0.00 [-0.15, 0.15] |
| abundant/rare_low_cultural_bias | 38.39 [-91.98, 168.76] | -0.04 [-0.14, 0.06] | 0.00 [-0.15, 0.15] |
| constrained/rare_help_allele | 5.42 [-13.82, 24.66] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| constrained/rare_low_help_allele | 0.46 [-0.74, 1.66] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| constrained/rare_hostility_allele | -12.08 [-32.75, 8.58] | 0.00 [0.00, 0.00] | -0.08 [-0.28, 0.11] |
| constrained/rare_low_hostility_allele | 0.71 [-25.16, 26.58] | 0.00 [0.00, 0.00] | 0.08 [-0.11, 0.28] |
| constrained/rare_cultural_bias | -0.64 [-19.15, 17.87] | 0.00 [-0.21, 0.21] | 0.00 [0.00, 0.00] |
| constrained/rare_low_cultural_bias | -12.35 [-29.60, 4.89] | 0.08 [-0.11, 0.28] | 0.04 [-0.06, 0.14] |
| scarce/rare_help_allele | 0.33 [-0.26, 0.93] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| scarce/rare_low_help_allele | 0.12 [-0.17, 0.42] | -0.04 [-0.14, 0.06] | 0.04 [-0.06, 0.14] |
| scarce/rare_hostility_allele | -0.25 [-0.64, 0.14] | 0.00 [0.00, 0.00] | 0.00 [-0.15, 0.15] |
| scarce/rare_low_hostility_allele | -0.37 [-1.57, 0.82] | 0.04 [-0.06, 0.14] | 0.00 [-0.15, 0.15] |
| scarce/rare_cultural_bias | -0.03 [-0.34, 0.28] | 0.00 [0.00, 0.00] | 0.04 [-0.06, 0.14] |
| scarce/rare_low_cultural_bias | 0.52 [-0.74, 1.78] | -0.04 [-0.14, 0.06] | 0.00 [0.00, 0.00] |
