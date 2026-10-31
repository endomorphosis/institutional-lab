# v0.8 complete condition and primary-contrast tables

This supplement contains **all 45 ecology/scenario cells**, all three initial
regimes in each cell, and every prespecified primary contrast. No row is
selected by sign or interval. Read [the protocol](RESISTANCE_EXPERIMENTS.md)
and [the interpretation](RESISTANCE_RESULTS.md) before drawing conclusions.

Frozen design: `830386a336d3d39d5fcd5b5f53e4b48c106ff3656e3336ceb14700c0793c9dae`. Recorded worlds: 1080.

Eight independent seeds; three assignment rotations are averaged within seed.
Means with any missing seed block are undefined under the declared complete-block
level summary. Paired intervals use the explicitly reported complete seed count.
An extinct population is a defined zero; a resident mean at extinction is undefined.
All intervals are approximate descriptive t95 intervals, unadjusted for multiplicity.
Grievance exposure is accumulated resident-weighted post-political grievance,
not a claim about human legitimacy. Food and demographic proxies are not a
single normative welfare score.

## extraction: every world-level condition

### abundant

| Scenario | Final population | Population-time/founder | Extinct fraction | Nutrition fraction | Bottom-quintile food | Extracted food | Grievance exposure | Funded participants | Failed contests/installations | Installed replacements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| extraction_off_favoritism_off | 75.625 | 101.76 | 0 | 0.972 | 0.512 | 0 | 23.137 | 0 | 0 | 0 |
| extraction_off_favoritism_on | 75.625 | 101.76 | 0 | 0.972 | 0.512 | 0 | 23.137 | 0 | 0 | 0 |
| extraction_on_favoritism_off | 85.625 | 108.704 | 0 | 0.977 | 0.432 | 969.875 | 349.249 | 8.917 | 4.667 | 1.75 |
| extraction_on_favoritism_on | 81.875 | 106.434 | 0 | 0.978 | 0.439 | 1,218.375 | 440.476 | 16.125 | 7.792 | 3.417 |

### constrained

| Scenario | Final population | Population-time/founder | Extinct fraction | Nutrition fraction | Bottom-quintile food | Extracted food | Grievance exposure | Funded participants | Failed contests/installations | Installed replacements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| extraction_off_favoritism_off | 11.708 | 38.719 | 0.042 | 0.905 | undefined (1/8 missing) | 0 | 30.094 | 0 | 0 | 0 |
| extraction_off_favoritism_on | 11.708 | 38.719 | 0.042 | 0.905 | undefined (1/8 missing) | 0 | 30.094 | 0 | 0 | 0 |
| extraction_on_favoritism_off | 12.292 | 39.61 | 0.167 | 0.911 | undefined (3/8 missing) | 223.333 | 106.705 | 16.542 | 9.792 | 3.333 |
| extraction_on_favoritism_on | 8.917 | 36.348 | 0.167 | 0.916 | undefined (4/8 missing) | 242.667 | 114.27 | 23.333 | 13.917 | 4.792 |

### scarce

| Scenario | Final population | Population-time/founder | Extinct fraction | Nutrition fraction | Bottom-quintile food | Extracted food | Grievance exposure | Funded participants | Failed contests/installations | Installed replacements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| extraction_off_favoritism_off | 0 | 6.727 | 1 | 0.581 | undefined (8/8 missing) | 0 | 16.71 | 0 | 0 | 0 |
| extraction_off_favoritism_on | 0 | 6.727 | 1 | 0.581 | undefined (8/8 missing) | 0 | 16.71 | 0 | 0 | 0 |
| extraction_on_favoritism_off | 0 | 6.832 | 1 | 0.59 | undefined (8/8 missing) | 28.208 | 26.669 | 0.667 | 0.5 | 0.083 |
| extraction_on_favoritism_on | 0 | 6.817 | 1 | 0.586 | undefined (8/8 missing) | 32.25 | 28.546 | 1 | 0.75 | 0.083 |

## extraction: every initial-regime site outcome

These are initial-assignment intent-to-treat sites, not outcomes relabeled
by the current procedure after political replacement or ordinary succession.

### abundant

| Scenario | Initial regime | Population | Population-time/founder | Nutrition | Bottom-quintile food | Political extraction | Replacements | Constitution changes | Occupied original rule retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| extraction_off_favoritism_off | neo_monarchy | 15.542 | 68.726 | 0.917 | undefined | 0 | 0 | 0 | 0.667 |
| extraction_off_favoritism_off | resident_vote | 31.083 | 116.938 | 0.99 | undefined | 0 | 0 | 0 | 0.958 |
| extraction_off_favoritism_off | hereditary | 29 | 119.618 | 0.974 | undefined | 0 | 0 | 0 | 0.958 |
| extraction_off_favoritism_on | neo_monarchy | 15.542 | 68.726 | 0.917 | undefined | 0 | 0 | 0 | 0.667 |
| extraction_off_favoritism_on | resident_vote | 31.083 | 116.938 | 0.99 | undefined | 0 | 0 | 0 | 0.958 |
| extraction_off_favoritism_on | hereditary | 29 | 119.618 | 0.974 | undefined | 0 | 0 | 0 | 0.958 |
| extraction_on_favoritism_off | neo_monarchy | 22.125 | 83.986 | 0.933 | undefined | 363.792 | 0.708 | 0.667 | 0.208 |
| extraction_on_favoritism_off | resident_vote | 30.667 | 118.792 | 0.986 | 1.697 | 0 | 0 | 0 | 1 |
| extraction_on_favoritism_off | hereditary | 32.833 | 123.333 | 0.979 | undefined | 606.083 | 1.042 | 0.375 | 0.583 |
| extraction_on_favoritism_on | neo_monarchy | 16.75 | 73.618 | 0.929 | undefined | 269 | 1.083 | 0.75 | 0.125 |
| extraction_on_favoritism_on | resident_vote | 32.917 | 124.458 | 0.986 | undefined | 219.917 | 0.875 | 0.5 | 0.625 |
| extraction_on_favoritism_on | hereditary | 32.208 | 121.226 | 0.98 | undefined | 729.458 | 1.458 | 0.375 | 0.833 |

### constrained

| Scenario | Initial regime | Population | Population-time/founder | Nutrition | Bottom-quintile food | Political extraction | Replacements | Constitution changes | Occupied original rule retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| extraction_off_favoritism_off | neo_monarchy | 4 | 40.115 | 0.883 | undefined | 0 | 0 | 0 | 0.542 |
| extraction_off_favoritism_off | resident_vote | 3.458 | 36.306 | 0.935 | undefined | 0 | 0 | 0 | 0.625 |
| extraction_off_favoritism_off | hereditary | 4.25 | 39.736 | 0.899 | undefined | 0 | 0 | 0 | 0.625 |
| extraction_off_favoritism_on | neo_monarchy | 4 | 40.115 | 0.883 | undefined | 0 | 0 | 0 | 0.542 |
| extraction_off_favoritism_on | resident_vote | 3.458 | 36.306 | 0.935 | undefined | 0 | 0 | 0 | 0.625 |
| extraction_off_favoritism_on | hereditary | 4.25 | 39.736 | 0.899 | undefined | 0 | 0 | 0 | 0.625 |
| extraction_on_favoritism_off | neo_monarchy | 3.917 | 37.108 | 0.885 | undefined | 103.5 | 1.542 | 0.667 | 0.125 |
| extraction_on_favoritism_off | resident_vote | 4.708 | 42.066 | 0.916 | undefined | 0 | 0 | 0 | 0.583 |
| extraction_on_favoritism_off | hereditary | 3.667 | 39.656 | 0.926 | undefined | 119.833 | 1.792 | 0.292 | 0.333 |
| extraction_on_favoritism_on | neo_monarchy | 2.875 | 34.014 | 0.898 | undefined | 85.25 | 2.083 | 1.125 | 0 |
| extraction_on_favoritism_on | resident_vote | 2.458 | 37.118 | 0.925 | undefined | 46.5 | 0.5 | 0.25 | 0.375 |
| extraction_on_favoritism_on | hereditary | 3.583 | 37.913 | 0.921 | undefined | 110.917 | 2.208 | 0.333 | 0.292 |

### scarce

| Scenario | Initial regime | Population | Population-time/founder | Nutrition | Bottom-quintile food | Political extraction | Replacements | Constitution changes | Occupied original rule retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| extraction_off_favoritism_off | neo_monarchy | 0 | 6.757 | 0.586 | undefined | 0 | 0 | 0 | 0 |
| extraction_off_favoritism_off | resident_vote | 0 | 6.764 | 0.588 | undefined | 0 | 0 | 0 | 0 |
| extraction_off_favoritism_off | hereditary | 0 | 6.66 | 0.567 | undefined | 0 | 0 | 0 | 0 |
| extraction_off_favoritism_on | neo_monarchy | 0 | 6.757 | 0.586 | undefined | 0 | 0 | 0 | 0 |
| extraction_off_favoritism_on | resident_vote | 0 | 6.764 | 0.588 | undefined | 0 | 0 | 0 | 0 |
| extraction_off_favoritism_on | hereditary | 0 | 6.66 | 0.567 | undefined | 0 | 0 | 0 | 0 |
| extraction_on_favoritism_off | neo_monarchy | 0 | 6.906 | 0.59 | undefined | 10.875 | 0 | 0 | 0 |
| extraction_on_favoritism_off | resident_vote | 0 | 6.809 | 0.582 | undefined | 0 | 0 | 0 | 0 |
| extraction_on_favoritism_off | hereditary | 0 | 6.781 | 0.596 | undefined | 17.333 | 0.083 | 0.042 | 0 |
| extraction_on_favoritism_on | neo_monarchy | 0 | 6.799 | 0.581 | undefined | 12.083 | 0.042 | 0.042 | 0 |
| extraction_on_favoritism_on | resident_vote | 0 | 6.861 | 0.586 | undefined | 3.458 | 0 | 0 | 0 |
| extraction_on_favoritism_on | hereditary | 0 | 6.792 | 0.591 | undefined | 16.708 | 0.042 | 0.042 | 0 |

## extraction: every prespecified primary contrast

Positive numbers mean the stated signed linear contrast, not “better.”
Factorial main effects average the other factor; interactions are differences
of differences. No confidence interval is an empirical political estimate.

### abundant

| Contrast | Metric | Difference | Approximate t95 | Complete seeds | Missing seeds |
| --- | --- | --- | --- | --- | --- |
| extraction_main | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| extraction_main | final_private_food_bottom_quintile_mean | -0.077 | [-0.301, 0.148] | 8 | 0 |
| extraction_main | nutrition_fraction | 0.005 | [0.001, 0.009] | 8 | 0 |
| extraction_main | population_time_per_founder | 5.808 | [-3.111, 14.728] | 8 | 0 |
| extraction_main | resistance.extracted_food | 1,094.125 | [970.247, 1,218.003] | 8 | 0 |
| extraction_main | resistance.failed_replacements | 6.229 | [5.244, 7.214] | 8 | 0 |
| extraction_main | resistance.grievance_exposure | 371.726 | [326.989, 416.462] | 8 | 0 |
| extraction_main | resistance.participants | 12.521 | [10.25, 14.791] | 8 | 0 |
| extraction_main | resistance.successful_replacements | 2.583 | [1.96, 3.206] | 8 | 0 |
| favoritism_main | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| favoritism_main | final_private_food_bottom_quintile_mean | 0.003 | [-0.142, 0.149] | 8 | 0 |
| favoritism_main | nutrition_fraction | 0 | [-0.002, 0.002] | 8 | 0 |
| favoritism_main | population_time_per_founder | -1.135 | [-8.543, 6.273] | 8 | 0 |
| favoritism_main | resistance.extracted_food | 124.25 | [-58.193, 306.693] | 8 | 0 |
| favoritism_main | resistance.failed_replacements | 1.562 | [-0.111, 3.236] | 8 | 0 |
| favoritism_main | resistance.grievance_exposure | 45.614 | [-15.574, 106.801] | 8 | 0 |
| favoritism_main | resistance.participants | 3.604 | [0.042, 7.167] | 8 | 0 |
| favoritism_main | resistance.successful_replacements | 0.833 | [-0.106, 1.772] | 8 | 0 |
| extraction_x_favoritism | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| extraction_x_favoritism | final_private_food_bottom_quintile_mean | 0.007 | [-0.285, 0.298] | 8 | 0 |
| extraction_x_favoritism | nutrition_fraction | 0.001 | [-0.004, 0.005] | 8 | 0 |
| extraction_x_favoritism | population_time_per_founder | -2.27 | [-17.085, 12.546] | 8 | 0 |
| extraction_x_favoritism | resistance.extracted_food | 248.5 | [-116.387, 613.387] | 8 | 0 |
| extraction_x_favoritism | resistance.failed_replacements | 3.125 | [-0.222, 6.472] | 8 | 0 |
| extraction_x_favoritism | resistance.grievance_exposure | 91.228 | [-31.148, 213.603] | 8 | 0 |
| extraction_x_favoritism | resistance.participants | 7.208 | [0.083, 14.333] | 8 | 0 |
| extraction_x_favoritism | resistance.successful_replacements | 1.667 | [-0.212, 3.545] | 8 | 0 |
| extraction_when_favoritism_off | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| extraction_when_favoritism_off | final_private_food_bottom_quintile_mean | -0.08 | [-0.374, 0.213] | 8 | 0 |
| extraction_when_favoritism_off | nutrition_fraction | 0.005 | [-0, 0.01] | 8 | 0 |
| extraction_when_favoritism_off | population_time_per_founder | 6.943 | [-2.587, 16.473] | 8 | 0 |
| extraction_when_favoritism_off | resistance.extracted_food | 969.875 | [780.931, 1,158.819] | 8 | 0 |
| extraction_when_favoritism_off | resistance.failed_replacements | 4.667 | [3.254, 6.08] | 8 | 0 |
| extraction_when_favoritism_off | resistance.grievance_exposure | 326.112 | [262.053, 390.171] | 8 | 0 |
| extraction_when_favoritism_off | resistance.participants | 8.917 | [6.959, 10.874] | 8 | 0 |
| extraction_when_favoritism_off | resistance.successful_replacements | 1.75 | [1.159, 2.341] | 8 | 0 |
| extraction_when_favoritism_on | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| extraction_when_favoritism_on | final_private_food_bottom_quintile_mean | -0.073 | [-0.313, 0.166] | 8 | 0 |
| extraction_when_favoritism_on | nutrition_fraction | 0.005 | [0.001, 0.01] | 8 | 0 |
| extraction_when_favoritism_on | population_time_per_founder | 4.674 | [-8.669, 18.016] | 8 | 0 |
| extraction_when_favoritism_on | resistance.extracted_food | 1,218.375 | [970.257, 1,466.493] | 8 | 0 |
| extraction_when_favoritism_on | resistance.failed_replacements | 7.792 | [5.437, 10.147] | 8 | 0 |
| extraction_when_favoritism_on | resistance.grievance_exposure | 417.34 | [331.392, 503.287] | 8 | 0 |
| extraction_when_favoritism_on | resistance.participants | 16.125 | [10.48, 21.77] | 8 | 0 |
| extraction_when_favoritism_on | resistance.successful_replacements | 3.417 | [1.936, 4.897] | 8 | 0 |
| favoritism_when_extraction_on | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| favoritism_when_extraction_on | final_private_food_bottom_quintile_mean | 0.007 | [-0.285, 0.298] | 8 | 0 |
| favoritism_when_extraction_on | nutrition_fraction | 0.001 | [-0.004, 0.005] | 8 | 0 |
| favoritism_when_extraction_on | population_time_per_founder | -2.27 | [-17.085, 12.546] | 8 | 0 |
| favoritism_when_extraction_on | resistance.extracted_food | 248.5 | [-116.387, 613.387] | 8 | 0 |
| favoritism_when_extraction_on | resistance.failed_replacements | 3.125 | [-0.222, 6.472] | 8 | 0 |
| favoritism_when_extraction_on | resistance.grievance_exposure | 91.228 | [-31.148, 213.603] | 8 | 0 |
| favoritism_when_extraction_on | resistance.participants | 7.208 | [0.083, 14.333] | 8 | 0 |
| favoritism_when_extraction_on | resistance.successful_replacements | 1.667 | [-0.212, 3.545] | 8 | 0 |

### constrained

| Contrast | Metric | Difference | Approximate t95 | Complete seeds | Missing seeds |
| --- | --- | --- | --- | --- | --- |
| extraction_main | extinct_by_horizon | 0.125 | [0.026, 0.224] | 8 | 0 |
| extraction_main | final_private_food_bottom_quintile_mean | 0.125 | [-1.463, 1.713] | 2 | 6 |
| extraction_main | nutrition_fraction | 0.009 | [0, 0.017] | 8 | 0 |
| extraction_main | population_time_per_founder | -0.74 | [-4.742, 3.263] | 8 | 0 |
| extraction_main | resistance.extracted_food | 233 | [199.691, 266.309] | 8 | 0 |
| extraction_main | resistance.failed_replacements | 11.854 | [9.949, 13.759] | 8 | 0 |
| extraction_main | resistance.grievance_exposure | 80.394 | [66.897, 93.891] | 8 | 0 |
| extraction_main | resistance.participants | 19.938 | [16.547, 23.328] | 8 | 0 |
| extraction_main | resistance.successful_replacements | 4.062 | [3.058, 5.067] | 8 | 0 |
| favoritism_main | extinct_by_horizon | 0 | [-0.149, 0.149] | 8 | 0 |
| favoritism_main | final_private_food_bottom_quintile_mean | -0.125 | [-1.713, 1.463] | 2 | 6 |
| favoritism_main | nutrition_fraction | 0.002 | [-0.004, 0.009] | 8 | 0 |
| favoritism_main | population_time_per_founder | -1.631 | [-3.651, 0.39] | 8 | 0 |
| favoritism_main | resistance.extracted_food | 9.667 | [-6.93, 26.263] | 8 | 0 |
| favoritism_main | resistance.failed_replacements | 2.062 | [0.64, 3.485] | 8 | 0 |
| favoritism_main | resistance.grievance_exposure | 3.782 | [-2.372, 9.937] | 8 | 0 |
| favoritism_main | resistance.participants | 3.396 | [1.254, 5.538] | 8 | 0 |
| favoritism_main | resistance.successful_replacements | 0.729 | [0.097, 1.361] | 8 | 0 |
| extraction_x_favoritism | extinct_by_horizon | 0 | [-0.298, 0.298] | 8 | 0 |
| extraction_x_favoritism | final_private_food_bottom_quintile_mean | -0.25 | [-3.427, 2.927] | 2 | 6 |
| extraction_x_favoritism | nutrition_fraction | 0.005 | [-0.008, 0.018] | 8 | 0 |
| extraction_x_favoritism | population_time_per_founder | -3.262 | [-7.302, 0.779] | 8 | 0 |
| extraction_x_favoritism | resistance.extracted_food | 19.333 | [-13.859, 52.526] | 8 | 0 |
| extraction_x_favoritism | resistance.failed_replacements | 4.125 | [1.279, 6.971] | 8 | 0 |
| extraction_x_favoritism | resistance.grievance_exposure | 7.565 | [-4.744, 19.873] | 8 | 0 |
| extraction_x_favoritism | resistance.participants | 6.792 | [2.508, 11.075] | 8 | 0 |
| extraction_x_favoritism | resistance.successful_replacements | 1.458 | [0.195, 2.722] | 8 | 0 |
| extraction_when_favoritism_off | extinct_by_horizon | 0.125 | [-0.019, 0.269] | 8 | 0 |
| extraction_when_favoritism_off | final_private_food_bottom_quintile_mean | -1.833 | [-7.277, 3.611] | 5 | 3 |
| extraction_when_favoritism_off | nutrition_fraction | 0.006 | [-0.006, 0.018] | 8 | 0 |
| extraction_when_favoritism_off | population_time_per_founder | 0.891 | [-3.452, 5.234] | 8 | 0 |
| extraction_when_favoritism_off | resistance.extracted_food | 223.333 | [179.417, 267.25] | 8 | 0 |
| extraction_when_favoritism_off | resistance.failed_replacements | 9.792 | [7.744, 11.839] | 8 | 0 |
| extraction_when_favoritism_off | resistance.grievance_exposure | 76.611 | [58.186, 95.036] | 8 | 0 |
| extraction_when_favoritism_off | resistance.participants | 16.542 | [12.638, 20.446] | 8 | 0 |
| extraction_when_favoritism_off | resistance.successful_replacements | 3.333 | [1.905, 4.762] | 8 | 0 |
| extraction_when_favoritism_on | extinct_by_horizon | 0.125 | [-0.082, 0.332] | 8 | 0 |
| extraction_when_favoritism_on | final_private_food_bottom_quintile_mean | 0.167 | [-0.55, 0.884] | 3 | 5 |
| extraction_when_favoritism_on | nutrition_fraction | 0.011 | [0.002, 0.02] | 8 | 0 |
| extraction_when_favoritism_on | population_time_per_founder | -2.37 | [-6.99, 2.25] | 8 | 0 |
| extraction_when_favoritism_on | resistance.extracted_food | 242.667 | [213.664, 271.67] | 8 | 0 |
| extraction_when_favoritism_on | resistance.failed_replacements | 13.917 | [11.249, 16.584] | 8 | 0 |
| extraction_when_favoritism_on | resistance.grievance_exposure | 84.176 | [74.145, 94.207] | 8 | 0 |
| extraction_when_favoritism_on | resistance.participants | 23.333 | [19.219, 27.448] | 8 | 0 |
| extraction_when_favoritism_on | resistance.successful_replacements | 4.792 | [3.911, 5.672] | 8 | 0 |
| favoritism_when_extraction_on | extinct_by_horizon | 0 | [-0.298, 0.298] | 8 | 0 |
| favoritism_when_extraction_on | final_private_food_bottom_quintile_mean | -0.25 | [-3.427, 2.927] | 2 | 6 |
| favoritism_when_extraction_on | nutrition_fraction | 0.005 | [-0.008, 0.018] | 8 | 0 |
| favoritism_when_extraction_on | population_time_per_founder | -3.262 | [-7.302, 0.779] | 8 | 0 |
| favoritism_when_extraction_on | resistance.extracted_food | 19.333 | [-13.859, 52.526] | 8 | 0 |
| favoritism_when_extraction_on | resistance.failed_replacements | 4.125 | [1.279, 6.971] | 8 | 0 |
| favoritism_when_extraction_on | resistance.grievance_exposure | 7.565 | [-4.744, 19.873] | 8 | 0 |
| favoritism_when_extraction_on | resistance.participants | 6.792 | [2.508, 11.075] | 8 | 0 |
| favoritism_when_extraction_on | resistance.successful_replacements | 1.458 | [0.195, 2.722] | 8 | 0 |

### scarce

| Contrast | Metric | Difference | Approximate t95 | Complete seeds | Missing seeds |
| --- | --- | --- | --- | --- | --- |
| extraction_main | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| extraction_main | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| extraction_main | nutrition_fraction | 0.007 | [-0.007, 0.021] | 8 | 0 |
| extraction_main | population_time_per_founder | 0.098 | [-0.147, 0.343] | 8 | 0 |
| extraction_main | resistance.extracted_food | 30.229 | [26.368, 34.091] | 8 | 0 |
| extraction_main | resistance.failed_replacements | 0.625 | [0.105, 1.145] | 8 | 0 |
| extraction_main | resistance.grievance_exposure | 10.898 | [9.267, 12.528] | 8 | 0 |
| extraction_main | resistance.participants | 0.833 | [0.242, 1.424] | 8 | 0 |
| extraction_main | resistance.successful_replacements | 0.083 | [-0.022, 0.189] | 8 | 0 |
| favoritism_main | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| favoritism_main | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| favoritism_main | nutrition_fraction | -0.002 | [-0.006, 0.002] | 8 | 0 |
| favoritism_main | population_time_per_founder | -0.008 | [-0.08, 0.065] | 8 | 0 |
| favoritism_main | resistance.extracted_food | 2.021 | [0.698, 3.344] | 8 | 0 |
| favoritism_main | resistance.failed_replacements | 0.125 | [-0.095, 0.345] | 8 | 0 |
| favoritism_main | resistance.grievance_exposure | 0.939 | [0.161, 1.716] | 8 | 0 |
| favoritism_main | resistance.participants | 0.167 | [-0.14, 0.474] | 8 | 0 |
| favoritism_main | resistance.successful_replacements | 0 | [-0.074, 0.074] | 8 | 0 |
| extraction_x_favoritism | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| extraction_x_favoritism | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| extraction_x_favoritism | nutrition_fraction | -0.004 | [-0.012, 0.004] | 8 | 0 |
| extraction_x_favoritism | population_time_per_founder | -0.015 | [-0.16, 0.13] | 8 | 0 |
| extraction_x_favoritism | resistance.extracted_food | 4.042 | [1.396, 6.687] | 8 | 0 |
| extraction_x_favoritism | resistance.failed_replacements | 0.25 | [-0.191, 0.691] | 8 | 0 |
| extraction_x_favoritism | resistance.grievance_exposure | 1.878 | [0.323, 3.432] | 8 | 0 |
| extraction_x_favoritism | resistance.participants | 0.333 | [-0.281, 0.948] | 8 | 0 |
| extraction_x_favoritism | resistance.successful_replacements | 0 | [-0.149, 0.149] | 8 | 0 |
| extraction_when_favoritism_off | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| extraction_when_favoritism_off | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| extraction_when_favoritism_off | nutrition_fraction | 0.009 | [-0.005, 0.023] | 8 | 0 |
| extraction_when_favoritism_off | population_time_per_founder | 0.105 | [-0.16, 0.37] | 8 | 0 |
| extraction_when_favoritism_off | resistance.extracted_food | 28.208 | [24.361, 32.055] | 8 | 0 |
| extraction_when_favoritism_off | resistance.failed_replacements | 0.5 | [-0.057, 1.057] | 8 | 0 |
| extraction_when_favoritism_off | resistance.grievance_exposure | 9.959 | [8.33, 11.588] | 8 | 0 |
| extraction_when_favoritism_off | resistance.participants | 0.667 | [0.052, 1.281] | 8 | 0 |
| extraction_when_favoritism_off | resistance.successful_replacements | 0.083 | [-0.046, 0.212] | 8 | 0 |
| extraction_when_favoritism_on | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| extraction_when_favoritism_on | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| extraction_when_favoritism_on | nutrition_fraction | 0.005 | [-0.011, 0.021] | 8 | 0 |
| extraction_when_favoritism_on | population_time_per_founder | 0.09 | [-0.156, 0.336] | 8 | 0 |
| extraction_when_favoritism_on | resistance.extracted_food | 32.25 | [27.946, 36.554] | 8 | 0 |
| extraction_when_favoritism_on | resistance.failed_replacements | 0.75 | [0.178, 1.322] | 8 | 0 |
| extraction_when_favoritism_on | resistance.grievance_exposure | 11.837 | [9.868, 13.805] | 8 | 0 |
| extraction_when_favoritism_on | resistance.participants | 1 | [0.286, 1.714] | 8 | 0 |
| extraction_when_favoritism_on | resistance.successful_replacements | 0.083 | [-0.046, 0.212] | 8 | 0 |
| favoritism_when_extraction_on | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| favoritism_when_extraction_on | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| favoritism_when_extraction_on | nutrition_fraction | -0.004 | [-0.012, 0.004] | 8 | 0 |
| favoritism_when_extraction_on | population_time_per_founder | -0.015 | [-0.16, 0.13] | 8 | 0 |
| favoritism_when_extraction_on | resistance.extracted_food | 4.042 | [1.396, 6.687] | 8 | 0 |
| favoritism_when_extraction_on | resistance.failed_replacements | 0.25 | [-0.191, 0.691] | 8 | 0 |
| favoritism_when_extraction_on | resistance.grievance_exposure | 1.878 | [0.323, 3.432] | 8 | 0 |
| favoritism_when_extraction_on | resistance.participants | 0.333 | [-0.281, 0.948] | 8 | 0 |
| favoritism_when_extraction_on | resistance.successful_replacements | 0 | [-0.149, 0.149] | 8 | 0 |

## collective_action: every world-level condition

### abundant

| Scenario | Final population | Population-time/founder | Extinct fraction | Nutrition fraction | Bottom-quintile food | Extracted food | Grievance exposure | Funded participants | Failed contests/installations | Installed replacements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| coordination_local_security_off | 90.458 | 116.031 | 0 | 0.981 | 0.635 | 992.625 | 372.698 | 24.375 | 11.333 | 5.708 |
| coordination_local_security_on | 91.25 | 118.77 | 0 | 0.98 | 0.677 | 1,446.417 | 525.508 | 13.75 | 6.958 | 3.083 |
| coordination_bridged_security_off | 89.083 | 116.235 | 0 | 0.981 | 0.578 | 964.792 | 362.971 | 33.083 | 12.917 | 7.708 |
| coordination_bridged_security_on | 87.667 | 112.49 | 0 | 0.978 | 0.465 | 1,462.708 | 525.613 | 17.25 | 8.25 | 3.917 |

### constrained

| Scenario | Final population | Population-time/founder | Extinct fraction | Nutrition fraction | Bottom-quintile food | Extracted food | Grievance exposure | Funded participants | Failed contests/installations | Installed replacements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| coordination_local_security_off | 12.208 | 38.936 | 0.083 | 0.906 | undefined (2/8 missing) | 214.167 | 109.526 | 18.708 | 10.917 | 3.917 |
| coordination_local_security_on | 10.542 | 38.435 | 0.083 | 0.904 | undefined (2/8 missing) | 216.417 | 110.846 | 17.625 | 11.125 | 3.292 |
| coordination_bridged_security_off | 10.292 | 38.411 | 0 | 0.908 | 0.354 | 198.5 | 102.781 | 15.542 | 8.833 | 3.208 |
| coordination_bridged_security_on | 11.125 | 39.374 | 0.125 | 0.906 | undefined (2/8 missing) | 224.583 | 114.547 | 20.333 | 12.083 | 3.833 |

### scarce

| Scenario | Final population | Population-time/founder | Extinct fraction | Nutrition fraction | Bottom-quintile food | Extracted food | Grievance exposure | Funded participants | Failed contests/installations | Installed replacements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| coordination_local_security_off | 0 | 6.854 | 1 | 0.587 | undefined (8/8 missing) | 29.375 | 27.756 | 0.708 | 0.542 | 0.042 |
| coordination_local_security_on | 0 | 6.854 | 1 | 0.587 | undefined (8/8 missing) | 29.375 | 27.756 | 0.708 | 0.542 | 0.042 |
| coordination_bridged_security_off | 0 | 6.858 | 1 | 0.59 | undefined (8/8 missing) | 29.583 | 27.826 | 0.875 | 0.625 | 0.083 |
| coordination_bridged_security_on | 0 | 6.858 | 1 | 0.59 | undefined (8/8 missing) | 29.583 | 27.826 | 0.875 | 0.625 | 0.083 |

## collective_action: every initial-regime site outcome

These are initial-assignment intent-to-treat sites, not outcomes relabeled
by the current procedure after political replacement or ordinary succession.

### abundant

| Scenario | Initial regime | Population | Population-time/founder | Nutrition | Bottom-quintile food | Political extraction | Replacements | Constitution changes | Occupied original rule retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| coordination_local_security_off | neo_monarchy | 20.125 | 84.396 | 0.942 | undefined | 342.5 | 1.792 | 1.167 | 0 |
| coordination_local_security_off | resident_vote | 33.667 | 127.549 | 0.982 | 0.962 | 204.958 | 1.375 | 0.708 | 0.625 |
| coordination_local_security_off | hereditary | 36.667 | 136.149 | 0.985 | 0.837 | 445.167 | 2.542 | 0.875 | 0.375 |
| coordination_local_security_on | neo_monarchy | 19.542 | 80.747 | 0.932 | undefined | 443.667 | 1.167 | 0.625 | 0.167 |
| coordination_local_security_on | resident_vote | 35.917 | 134 | 0.988 | undefined | 197.208 | 0.458 | 0.333 | 0.708 |
| coordination_local_security_on | hereditary | 35.792 | 141.562 | 0.982 | undefined | 805.542 | 1.458 | 0.333 | 0.792 |
| coordination_bridged_security_off | neo_monarchy | 22.25 | 85.264 | 0.944 | undefined | 338.208 | 2.5 | 1.625 | 0.042 |
| coordination_bridged_security_off | resident_vote | 33.417 | 125.594 | 0.989 | 0.973 | 171.5 | 1.625 | 0.875 | 0.708 |
| coordination_bridged_security_off | hereditary | 33.417 | 137.847 | 0.981 | undefined | 455.083 | 3.583 | 1.333 | 0.5 |
| coordination_bridged_security_on | neo_monarchy | 22.042 | 84.91 | 0.946 | undefined | 370.375 | 1.917 | 1 | 0.292 |
| coordination_bridged_security_on | resident_vote | 32.375 | 122.524 | 0.986 | undefined | 304.458 | 0.958 | 0.5 | 0.583 |
| coordination_bridged_security_on | hereditary | 33.25 | 130.035 | 0.979 | undefined | 787.875 | 1.042 | 0.292 | 0.833 |

### constrained

| Scenario | Initial regime | Population | Population-time/founder | Nutrition | Bottom-quintile food | Political extraction | Replacements | Constitution changes | Occupied original rule retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| coordination_local_security_off | neo_monarchy | 3.5 | 38.139 | 0.877 | undefined | 85.833 | 1.292 | 0.792 | 0.125 |
| coordination_local_security_off | resident_vote | 4.125 | 39.688 | 0.921 | undefined | 17.333 | 0.375 | 0.167 | 0.667 |
| coordination_local_security_off | hereditary | 4.583 | 38.983 | 0.913 | undefined | 111 | 2.25 | 0.458 | 0.292 |
| coordination_local_security_on | neo_monarchy | 3.25 | 37.479 | 0.883 | undefined | 87.708 | 1.042 | 0.708 | 0.208 |
| coordination_local_security_on | resident_vote | 3.25 | 39.375 | 0.919 | undefined | 16.708 | 0.25 | 0.167 | 0.625 |
| coordination_local_security_on | hereditary | 4.042 | 38.451 | 0.905 | undefined | 112 | 2 | 0.333 | 0.292 |
| coordination_bridged_security_off | neo_monarchy | 3.958 | 38.875 | 0.888 | undefined | 81.5 | 0.833 | 0.458 | 0.25 |
| coordination_bridged_security_off | resident_vote | 3.458 | 38.438 | 0.923 | undefined | 15.75 | 0.208 | 0.167 | 0.542 |
| coordination_bridged_security_off | hereditary | 2.875 | 37.92 | 0.912 | undefined | 101.25 | 2.167 | 0.458 | 0.292 |
| coordination_bridged_security_on | neo_monarchy | 3.958 | 39.698 | 0.884 | undefined | 95 | 1.292 | 0.792 | 0.25 |
| coordination_bridged_security_on | resident_vote | 4.167 | 41.299 | 0.919 | undefined | 23.125 | 0.625 | 0.292 | 0.542 |
| coordination_bridged_security_on | hereditary | 3 | 37.125 | 0.907 | undefined | 106.458 | 1.917 | 0.458 | 0.25 |

### scarce

| Scenario | Initial regime | Population | Population-time/founder | Nutrition | Bottom-quintile food | Political extraction | Replacements | Constitution changes | Occupied original rule retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| coordination_local_security_off | neo_monarchy | 0 | 7.097 | 0.588 | undefined | 11.875 | 0 | 0 | 0 |
| coordination_local_security_off | resident_vote | 0 | 6.99 | 0.581 | undefined | 1.083 | 0 | 0 | 0 |
| coordination_local_security_off | hereditary | 0 | 6.476 | 0.591 | undefined | 16.417 | 0.042 | 0.042 | 0 |
| coordination_local_security_on | neo_monarchy | 0 | 7.097 | 0.588 | undefined | 11.875 | 0 | 0 | 0 |
| coordination_local_security_on | resident_vote | 0 | 6.99 | 0.581 | undefined | 1.083 | 0 | 0 | 0 |
| coordination_local_security_on | hereditary | 0 | 6.476 | 0.591 | undefined | 16.417 | 0.042 | 0.042 | 0 |
| coordination_bridged_security_off | neo_monarchy | 0 | 7.101 | 0.592 | undefined | 11.833 | 0.042 | 0.042 | 0 |
| coordination_bridged_security_off | resident_vote | 0 | 6.99 | 0.581 | undefined | 1.083 | 0 | 0 | 0 |
| coordination_bridged_security_off | hereditary | 0 | 6.483 | 0.594 | undefined | 16.667 | 0.042 | 0.042 | 0 |
| coordination_bridged_security_on | neo_monarchy | 0 | 7.101 | 0.592 | undefined | 11.833 | 0.042 | 0.042 | 0 |
| coordination_bridged_security_on | resident_vote | 0 | 6.99 | 0.581 | undefined | 1.083 | 0 | 0 | 0 |
| coordination_bridged_security_on | hereditary | 0 | 6.483 | 0.594 | undefined | 16.667 | 0.042 | 0.042 | 0 |

## collective_action: every prespecified primary contrast

Positive numbers mean the stated signed linear contrast, not “better.”
Factorial main effects average the other factor; interactions are differences
of differences. No confidence interval is an empirical political estimate.

### abundant

| Contrast | Metric | Difference | Approximate t95 | Complete seeds | Missing seeds |
| --- | --- | --- | --- | --- | --- |
| cross_group_coordination_main | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| cross_group_coordination_main | final_private_food_bottom_quintile_mean | -0.134 | [-0.347, 0.078] | 8 | 0 |
| cross_group_coordination_main | nutrition_fraction | -0.001 | [-0.006, 0.003] | 8 | 0 |
| cross_group_coordination_main | population_time_per_founder | -3.038 | [-11.974, 5.897] | 8 | 0 |
| cross_group_coordination_main | resistance.extracted_food | -5.771 | [-190.979, 179.437] | 8 | 0 |
| cross_group_coordination_main | resistance.failed_replacements | 1.437 | [-0.878, 3.753] | 8 | 0 |
| cross_group_coordination_main | resistance.grievance_exposure | -4.811 | [-66.783, 57.161] | 8 | 0 |
| cross_group_coordination_main | resistance.participants | 6.104 | [1.632, 10.577] | 8 | 0 |
| cross_group_coordination_main | resistance.successful_replacements | 1.417 | [0.356, 2.478] | 8 | 0 |
| security_capacity_main | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| security_capacity_main | final_private_food_bottom_quintile_mean | -0.036 | [-0.454, 0.382] | 8 | 0 |
| security_capacity_main | nutrition_fraction | -0.002 | [-0.005, 0.001] | 8 | 0 |
| security_capacity_main | population_time_per_founder | -0.503 | [-5.916, 4.909] | 8 | 0 |
| security_capacity_main | resistance.extracted_food | 475.854 | [245.607, 706.101] | 8 | 0 |
| security_capacity_main | resistance.failed_replacements | -4.521 | [-6.605, -2.436] | 8 | 0 |
| security_capacity_main | resistance.grievance_exposure | 157.726 | [74.891, 240.562] | 8 | 0 |
| security_capacity_main | resistance.participants | -13.229 | [-17.583, -8.875] | 8 | 0 |
| security_capacity_main | resistance.successful_replacements | -3.208 | [-4.381, -2.036] | 8 | 0 |
| coordination_x_security | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| coordination_x_security | final_private_food_bottom_quintile_mean | -0.156 | [-0.829, 0.518] | 8 | 0 |
| coordination_x_security | nutrition_fraction | -0.001 | [-0.008, 0.005] | 8 | 0 |
| coordination_x_security | population_time_per_founder | -6.484 | [-24.935, 11.967] | 8 | 0 |
| coordination_x_security | resistance.extracted_food | 44.125 | [-427.215, 515.465] | 8 | 0 |
| coordination_x_security | resistance.failed_replacements | -0.292 | [-4.709, 4.126] | 8 | 0 |
| coordination_x_security | resistance.grievance_exposure | 9.832 | [-148.457, 168.121] | 8 | 0 |
| coordination_x_security | resistance.participants | -5.208 | [-14.292, 3.876] | 8 | 0 |
| coordination_x_security | resistance.successful_replacements | -1.167 | [-3.401, 1.068] | 8 | 0 |
| coordination_without_security | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| coordination_without_security | final_private_food_bottom_quintile_mean | -0.056 | [-0.383, 0.27] | 8 | 0 |
| coordination_without_security | nutrition_fraction | -0.001 | [-0.006, 0.004] | 8 | 0 |
| coordination_without_security | population_time_per_founder | 0.204 | [-11.738, 12.145] | 8 | 0 |
| coordination_without_security | resistance.extracted_food | -27.833 | [-260.43, 204.763] | 8 | 0 |
| coordination_without_security | resistance.failed_replacements | 1.583 | [-1.178, 4.345] | 8 | 0 |
| coordination_without_security | resistance.grievance_exposure | -9.727 | [-88.209, 68.755] | 8 | 0 |
| coordination_without_security | resistance.participants | 8.708 | [2.299, 15.118] | 8 | 0 |
| coordination_without_security | resistance.successful_replacements | 2 | [0.51, 3.49] | 8 | 0 |
| coordination_with_security | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| coordination_with_security | final_private_food_bottom_quintile_mean | -0.212 | [-0.671, 0.247] | 8 | 0 |
| coordination_with_security | nutrition_fraction | -0.002 | [-0.008, 0.004] | 8 | 0 |
| coordination_with_security | population_time_per_founder | -6.28 | [-19.966, 7.406] | 8 | 0 |
| coordination_with_security | resistance.extracted_food | 16.292 | [-338.086, 370.669] | 8 | 0 |
| coordination_with_security | resistance.failed_replacements | 1.292 | [-2.294, 4.877] | 8 | 0 |
| coordination_with_security | resistance.grievance_exposure | 0.105 | [-118.424, 118.635] | 8 | 0 |
| coordination_with_security | resistance.participants | 3.5 | [-2.839, 9.839] | 8 | 0 |
| coordination_with_security | resistance.successful_replacements | 0.833 | [-0.757, 2.424] | 8 | 0 |

### constrained

| Contrast | Metric | Difference | Approximate t95 | Complete seeds | Missing seeds |
| --- | --- | --- | --- | --- | --- |
| cross_group_coordination_main | extinct_by_horizon | -0.021 | [-0.137, 0.095] | 8 | 0 |
| cross_group_coordination_main | final_private_food_bottom_quintile_mean | -0.367 | [-2.05, 1.317] | 5 | 3 |
| cross_group_coordination_main | nutrition_fraction | 0.002 | [-0.002, 0.006] | 8 | 0 |
| cross_group_coordination_main | population_time_per_founder | 0.207 | [-3.45, 3.863] | 8 | 0 |
| cross_group_coordination_main | resistance.extracted_food | -3.75 | [-27.155, 19.655] | 8 | 0 |
| cross_group_coordination_main | resistance.failed_replacements | -0.562 | [-2.32, 1.195] | 8 | 0 |
| cross_group_coordination_main | resistance.grievance_exposure | -1.522 | [-12.61, 9.566] | 8 | 0 |
| cross_group_coordination_main | resistance.participants | -0.229 | [-2.813, 2.355] | 8 | 0 |
| cross_group_coordination_main | resistance.successful_replacements | -0.083 | [-0.817, 0.65] | 8 | 0 |
| security_capacity_main | extinct_by_horizon | 0.062 | [-0.041, 0.166] | 8 | 0 |
| security_capacity_main | final_private_food_bottom_quintile_mean | 0.433 | [-2.091, 2.958] | 5 | 3 |
| security_capacity_main | nutrition_fraction | -0.002 | [-0.009, 0.004] | 8 | 0 |
| security_capacity_main | population_time_per_founder | 0.231 | [-2.913, 3.374] | 8 | 0 |
| security_capacity_main | resistance.extracted_food | 14.167 | [-30.87, 59.203] | 8 | 0 |
| security_capacity_main | resistance.failed_replacements | 1.729 | [0.041, 3.418] | 8 | 0 |
| security_capacity_main | resistance.grievance_exposure | 6.543 | [-10.575, 23.661] | 8 | 0 |
| security_capacity_main | resistance.participants | 1.854 | [-2.676, 6.385] | 8 | 0 |
| security_capacity_main | resistance.successful_replacements | 0 | [-1.456, 1.456] | 8 | 0 |
| coordination_x_security | extinct_by_horizon | 0.125 | [-0.082, 0.332] | 8 | 0 |
| coordination_x_security | final_private_food_bottom_quintile_mean | -0.133 | [-3.361, 3.094] | 5 | 3 |
| coordination_x_security | nutrition_fraction | -0 | [-0.007, 0.006] | 8 | 0 |
| coordination_x_security | population_time_per_founder | 1.464 | [-2.77, 5.698] | 8 | 0 |
| coordination_x_security | resistance.extracted_food | 23.833 | [-34.655, 82.322] | 8 | 0 |
| coordination_x_security | resistance.failed_replacements | 3.042 | [-2.893, 8.977] | 8 | 0 |
| coordination_x_security | resistance.grievance_exposure | 10.445 | [-13.161, 34.052] | 8 | 0 |
| coordination_x_security | resistance.participants | 5.875 | [-2.098, 13.848] | 8 | 0 |
| coordination_x_security | resistance.successful_replacements | 1.25 | [-0.536, 3.036] | 8 | 0 |
| coordination_without_security | extinct_by_horizon | -0.083 | [-0.212, 0.046] | 8 | 0 |
| coordination_without_security | final_private_food_bottom_quintile_mean | -0.25 | [-1.919, 1.419] | 6 | 2 |
| coordination_without_security | nutrition_fraction | 0.002 | [-0.003, 0.008] | 8 | 0 |
| coordination_without_security | population_time_per_founder | -0.525 | [-3.486, 2.435] | 8 | 0 |
| coordination_without_security | resistance.extracted_food | -15.667 | [-51.262, 19.929] | 8 | 0 |
| coordination_without_security | resistance.failed_replacements | -2.083 | [-6.17, 2.004] | 8 | 0 |
| coordination_without_security | resistance.grievance_exposure | -6.745 | [-21.426, 7.936] | 8 | 0 |
| coordination_without_security | resistance.participants | -3.167 | [-8.976, 2.643] | 8 | 0 |
| coordination_without_security | resistance.successful_replacements | -0.708 | [-2.101, 0.685] | 8 | 0 |
| coordination_with_security | extinct_by_horizon | 0.042 | [-0.137, 0.22] | 8 | 0 |
| coordination_with_security | final_private_food_bottom_quintile_mean | -0.433 | [-2.889, 2.022] | 5 | 3 |
| coordination_with_security | nutrition_fraction | 0.002 | [-0.002, 0.006] | 8 | 0 |
| coordination_with_security | population_time_per_founder | 0.939 | [-4.252, 6.129] | 8 | 0 |
| coordination_with_security | resistance.extracted_food | 8.167 | [-31.063, 47.396] | 8 | 0 |
| coordination_with_security | resistance.failed_replacements | 0.958 | [-1.704, 3.621] | 8 | 0 |
| coordination_with_security | resistance.grievance_exposure | 3.701 | [-13.878, 21.279] | 8 | 0 |
| coordination_with_security | resistance.participants | 2.708 | [-0.667, 6.084] | 8 | 0 |
| coordination_with_security | resistance.successful_replacements | 0.542 | [-0.313, 1.397] | 8 | 0 |

### scarce

| Contrast | Metric | Difference | Approximate t95 | Complete seeds | Missing seeds |
| --- | --- | --- | --- | --- | --- |
| cross_group_coordination_main | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| cross_group_coordination_main | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| cross_group_coordination_main | nutrition_fraction | 0.003 | [-0.003, 0.008] | 8 | 0 |
| cross_group_coordination_main | population_time_per_founder | 0.003 | [-0.025, 0.032] | 8 | 0 |
| cross_group_coordination_main | resistance.extracted_food | 0.208 | [-0.423, 0.839] | 8 | 0 |
| cross_group_coordination_main | resistance.failed_replacements | 0.083 | [-0.357, 0.524] | 8 | 0 |
| cross_group_coordination_main | resistance.grievance_exposure | 0.071 | [-0.204, 0.345] | 8 | 0 |
| cross_group_coordination_main | resistance.participants | 0.167 | [-0.391, 0.724] | 8 | 0 |
| cross_group_coordination_main | resistance.successful_replacements | 0.042 | [-0.057, 0.14] | 8 | 0 |
| security_capacity_main | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| security_capacity_main | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| security_capacity_main | nutrition_fraction | 0 | [0, 0] | 8 | 0 |
| security_capacity_main | population_time_per_founder | 0 | [0, 0] | 8 | 0 |
| security_capacity_main | resistance.extracted_food | 0 | [0, 0] | 8 | 0 |
| security_capacity_main | resistance.failed_replacements | 0 | [0, 0] | 8 | 0 |
| security_capacity_main | resistance.grievance_exposure | 0 | [0, 0] | 8 | 0 |
| security_capacity_main | resistance.participants | 0 | [0, 0] | 8 | 0 |
| security_capacity_main | resistance.successful_replacements | 0 | [0, 0] | 8 | 0 |
| coordination_x_security | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| coordination_x_security | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| coordination_x_security | nutrition_fraction | 0 | [0, 0] | 8 | 0 |
| coordination_x_security | population_time_per_founder | 0 | [0, 0] | 8 | 0 |
| coordination_x_security | resistance.extracted_food | 0 | [0, 0] | 8 | 0 |
| coordination_x_security | resistance.failed_replacements | 0 | [0, 0] | 8 | 0 |
| coordination_x_security | resistance.grievance_exposure | 0 | [0, 0] | 8 | 0 |
| coordination_x_security | resistance.participants | 0 | [0, 0] | 8 | 0 |
| coordination_x_security | resistance.successful_replacements | 0 | [0, 0] | 8 | 0 |
| coordination_without_security | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| coordination_without_security | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| coordination_without_security | nutrition_fraction | 0.003 | [-0.003, 0.008] | 8 | 0 |
| coordination_without_security | population_time_per_founder | 0.003 | [-0.025, 0.032] | 8 | 0 |
| coordination_without_security | resistance.extracted_food | 0.208 | [-0.423, 0.839] | 8 | 0 |
| coordination_without_security | resistance.failed_replacements | 0.083 | [-0.357, 0.524] | 8 | 0 |
| coordination_without_security | resistance.grievance_exposure | 0.071 | [-0.204, 0.345] | 8 | 0 |
| coordination_without_security | resistance.participants | 0.167 | [-0.391, 0.724] | 8 | 0 |
| coordination_without_security | resistance.successful_replacements | 0.042 | [-0.057, 0.14] | 8 | 0 |
| coordination_with_security | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| coordination_with_security | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| coordination_with_security | nutrition_fraction | 0.003 | [-0.003, 0.008] | 8 | 0 |
| coordination_with_security | population_time_per_founder | 0.003 | [-0.025, 0.032] | 8 | 0 |
| coordination_with_security | resistance.extracted_food | 0.208 | [-0.423, 0.839] | 8 | 0 |
| coordination_with_security | resistance.failed_replacements | 0.083 | [-0.357, 0.524] | 8 | 0 |
| coordination_with_security | resistance.grievance_exposure | 0.071 | [-0.204, 0.345] | 8 | 0 |
| coordination_with_security | resistance.participants | 0.167 | [-0.391, 0.724] | 8 | 0 |
| coordination_with_security | resistance.successful_replacements | 0.042 | [-0.057, 0.14] | 8 | 0 |

## institutions: every world-level condition

### abundant

| Scenario | Final population | Population-time/founder | Extinct fraction | Nutrition fraction | Bottom-quintile food | Extracted food | Grievance exposure | Funded participants | Failed contests/installations | Installed replacements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reference | 91.375 | 117.34 | 0 | 0.979 | 0.331 | 1,412.292 | 517.351 | 15 | 7.25 | 3.708 |
| cheap_exit | 102.083 | 123.2 | 0 | 0.982 | 0.57 | 1,560.833 | 564.817 | 14.583 | 7.417 | 3.417 |
| costly_exit | 88.792 | 109.846 | 0 | 0.98 | 0.254 | 1,298.125 | 467.821 | 17.333 | 8.375 | 3.917 |
| resistance_disabled | 75.625 | 101.76 | 0 | 0.972 | 0.512 | 0 | undefined (8/8 missing) | 0 | 0 | 0 |
| political_social_learning_off | 89.958 | 117.472 | 0 | 0.98 | 0.482 | 1,447.083 | 553.935 | 29.542 | 13.833 | 6.167 |
| zero_voice_preference | 91.375 | 117.34 | 0 | 0.979 | 0.331 | 1,412.292 | 517.351 | 15 | 7.25 | 3.708 |
| genetic_expression_off | 94 | 119.594 | 0 | 0.982 | 0.655 | 1,355.458 | 495.548 | 18.292 | 8.75 | 3.833 |

### constrained

| Scenario | Final population | Population-time/founder | Extinct fraction | Nutrition fraction | Bottom-quintile food | Extracted food | Grievance exposure | Funded participants | Failed contests/installations | Installed replacements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reference | 11.167 | 36.765 | 0.125 | 0.9 | undefined (3/8 missing) | 191.167 | 102.021 | 16.167 | 9.375 | 2.917 |
| cheap_exit | 16.25 | 43.035 | 0 | 0.915 | 0.014 | 267.792 | 129.828 | 31 | 16.292 | 6.875 |
| costly_exit | 9.292 | 34.995 | 0.167 | 0.91 | undefined (4/8 missing) | 196.375 | 98.731 | 20.042 | 10.875 | 4.625 |
| resistance_disabled | 11.208 | 38.744 | 0.042 | 0.905 | undefined (1/8 missing) | 0 | undefined (8/8 missing) | 0 | 0 | 0 |
| political_social_learning_off | 12.708 | 38.987 | 0.083 | 0.912 | undefined (2/8 missing) | 206.458 | 112.149 | 34.083 | 19.25 | 6.875 |
| zero_voice_preference | 11.167 | 36.765 | 0.125 | 0.9 | undefined (3/8 missing) | 191.167 | 102.021 | 16.167 | 9.375 | 2.917 |
| genetic_expression_off | 15.25 | 42.499 | 0 | 0.918 | 0.264 | 261.708 | 126.846 | 22.667 | 12.583 | 4.125 |

### scarce

| Scenario | Final population | Population-time/founder | Extinct fraction | Nutrition fraction | Bottom-quintile food | Extracted food | Grievance exposure | Funded participants | Failed contests/installations | Installed replacements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reference | 0 | 6.87 | 1 | 0.589 | undefined (8/8 missing) | 29.5 | 27.939 | 0.917 | 0.75 | 0.042 |
| cheap_exit | 0 | 6.889 | 1 | 0.588 | undefined (8/8 missing) | 28.708 | 27.88 | 0.5 | 0.417 | 0 |
| costly_exit | 0 | 6.764 | 1 | 0.583 | undefined (8/8 missing) | 27.75 | 27.054 | 0.25 | 0.25 | 0 |
| resistance_disabled | 0 | 6.727 | 1 | 0.581 | undefined (8/8 missing) | 0 | undefined (8/8 missing) | 0 | 0 | 0 |
| political_social_learning_off | 0 | 6.803 | 1 | 0.593 | undefined (8/8 missing) | 28.292 | 30.394 | 1.792 | 1.125 | 0.167 |
| zero_voice_preference | 0 | 6.87 | 1 | 0.589 | undefined (8/8 missing) | 29.5 | 27.939 | 0.917 | 0.75 | 0.042 |
| genetic_expression_off | 0 | 6.7 | 1 | 0.584 | undefined (8/8 missing) | 26.542 | 26.531 | 0.333 | 0.333 | 0 |

## institutions: every initial-regime site outcome

These are initial-assignment intent-to-treat sites, not outcomes relabeled
by the current procedure after political replacement or ordinary succession.

### abundant

| Scenario | Initial regime | Population | Population-time/founder | Nutrition | Bottom-quintile food | Political extraction | Replacements | Constitution changes | Occupied original rule retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reference | neo_monarchy | 21.75 | 88.156 | 0.938 | undefined | 357.125 | 1.625 | 0.875 | 0.208 |
| reference | resident_vote | 33.958 | 126.927 | 0.987 | 0.95 | 202.958 | 0.792 | 0.458 | 0.708 |
| reference | hereditary | 35.667 | 136.938 | 0.985 | 0.802 | 852.208 | 1.292 | 0.25 | 0.917 |
| cheap_exit | neo_monarchy | 26.667 | 87.733 | 0.951 | undefined | 414.042 | 1.833 | 1.125 | 0 |
| cheap_exit | resident_vote | 39.875 | 144.194 | 0.99 | 0.856 | 278.5 | 0.75 | 0.458 | 0.625 |
| cheap_exit | hereditary | 35.542 | 137.674 | 0.979 | 0.862 | 868.292 | 0.833 | 0.25 | 0.833 |
| costly_exit | neo_monarchy | 19.667 | 68.74 | 0.927 | undefined | 292.625 | 1.667 | 1.167 | 0.083 |
| costly_exit | resident_vote | 35.5 | 131.747 | 0.987 | undefined | 191.458 | 0.667 | 0.375 | 0.667 |
| costly_exit | hereditary | 33.625 | 129.052 | 0.984 | undefined | 814.042 | 1.583 | 0.375 | 0.833 |
| resistance_disabled | neo_monarchy | 15.542 | 68.726 | 0.917 | undefined | 0 | 0 | 0 | 0.667 |
| resistance_disabled | resident_vote | 31.083 | 116.938 | 0.99 | undefined | 0 | 0 | 0 | 0.958 |
| resistance_disabled | hereditary | 29 | 119.618 | 0.974 | undefined | 0 | 0 | 0 | 0.958 |
| political_social_learning_off | neo_monarchy | 23.5 | 94.67 | 0.94 | undefined | 400.583 | 1.375 | 1 | 0.125 |
| political_social_learning_off | resident_vote | 34.333 | 130.833 | 0.988 | 0.884 | 457.667 | 1.542 | 0.958 | 0.458 |
| political_social_learning_off | hereditary | 32.125 | 126.913 | 0.981 | undefined | 588.833 | 3.25 | 1.292 | 0.708 |
| zero_voice_preference | neo_monarchy | 21.75 | 88.156 | 0.938 | undefined | 357.125 | 1.625 | 0.875 | 0.208 |
| zero_voice_preference | resident_vote | 33.958 | 126.927 | 0.987 | 0.95 | 202.958 | 0.792 | 0.458 | 0.708 |
| zero_voice_preference | hereditary | 35.667 | 136.938 | 0.985 | 0.802 | 852.208 | 1.292 | 0.25 | 0.917 |
| genetic_expression_off | neo_monarchy | 29.5 | 106.583 | 0.961 | undefined | 546 | 1.542 | 0.958 | 0.375 |
| genetic_expression_off | resident_vote | 31.417 | 118.875 | 0.985 | undefined | 163.375 | 0.583 | 0.417 | 0.583 |
| genetic_expression_off | hereditary | 33.083 | 133.323 | 0.984 | undefined | 646.083 | 1.708 | 0.708 | 0.667 |

### constrained

| Scenario | Initial regime | Population | Population-time/founder | Nutrition | Bottom-quintile food | Political extraction | Replacements | Constitution changes | Occupied original rule retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reference | neo_monarchy | 4.333 | 38.608 | 0.882 | undefined | 82.042 | 1.292 | 0.875 | 0.125 |
| reference | resident_vote | 2.917 | 35.403 | 0.916 | undefined | 12 | 0.042 | 0.042 | 0.458 |
| reference | hereditary | 3.917 | 36.285 | 0.901 | undefined | 97.125 | 1.583 | 0.292 | 0.25 |
| cheap_exit | neo_monarchy | 3.25 | 33.677 | 0.885 | undefined | 76.625 | 1.958 | 1.083 | 0.083 |
| cheap_exit | resident_vote | 6.208 | 48.021 | 0.927 | undefined | 46.708 | 1.625 | 0.583 | 0.792 |
| cheap_exit | hereditary | 6.792 | 47.406 | 0.919 | undefined | 144.458 | 3.292 | 1.083 | 0.292 |
| costly_exit | neo_monarchy | 1.667 | 27.663 | 0.87 | undefined | 68.5 | 1.583 | 0.833 | 0.042 |
| costly_exit | resident_vote | 2.5 | 35.108 | 0.923 | undefined | 9.875 | 0.083 | 0.083 | 0.417 |
| costly_exit | hereditary | 5.125 | 42.215 | 0.917 | undefined | 118 | 2.958 | 0.458 | 0.375 |
| resistance_disabled | neo_monarchy | 3.167 | 38.861 | 0.885 | undefined | 0 | 0 | 0 | 0.458 |
| resistance_disabled | resident_vote | 3.125 | 35.927 | 0.932 | undefined | 0 | 0 | 0 | 0.583 |
| resistance_disabled | hereditary | 4.917 | 41.444 | 0.901 | undefined | 0 | 0 | 0 | 0.667 |
| political_social_learning_off | neo_monarchy | 3.833 | 35.389 | 0.877 | undefined | 83.708 | 2.5 | 0.958 | 0 |
| political_social_learning_off | resident_vote | 4.667 | 41.781 | 0.927 | undefined | 38.458 | 1.458 | 0.667 | 0.417 |
| political_social_learning_off | hereditary | 4.208 | 39.792 | 0.922 | undefined | 84.292 | 2.917 | 1.042 | 0.167 |
| zero_voice_preference | neo_monarchy | 4.333 | 38.608 | 0.882 | undefined | 82.042 | 1.292 | 0.875 | 0.125 |
| zero_voice_preference | resident_vote | 2.917 | 35.403 | 0.916 | undefined | 12 | 0.042 | 0.042 | 0.458 |
| zero_voice_preference | hereditary | 3.917 | 36.285 | 0.901 | undefined | 97.125 | 1.583 | 0.292 | 0.25 |
| genetic_expression_off | neo_monarchy | 5.583 | 43.618 | 0.898 | undefined | 119.708 | 1.875 | 1.125 | 0.042 |
| genetic_expression_off | resident_vote | 4.875 | 41.41 | 0.927 | undefined | 24.167 | 0.542 | 0.333 | 0.542 |
| genetic_expression_off | hereditary | 4.792 | 42.469 | 0.922 | undefined | 117.833 | 1.708 | 0.542 | 0.292 |

### scarce

| Scenario | Initial regime | Population | Population-time/founder | Nutrition | Bottom-quintile food | Political extraction | Replacements | Constitution changes | Occupied original rule retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reference | neo_monarchy | 0 | 7.108 | 0.595 | undefined | 12 | 0 | 0 | 0 |
| reference | resident_vote | 0 | 6.972 | 0.578 | undefined | 1.083 | 0 | 0 | 0 |
| reference | hereditary | 0 | 6.531 | 0.591 | undefined | 16.417 | 0.042 | 0.042 | 0 |
| cheap_exit | neo_monarchy | 0 | 6.382 | 0.605 | undefined | 11.208 | 0 | 0 | 0 |
| cheap_exit | resident_vote | 0 | 6.917 | 0.584 | undefined | 1.083 | 0 | 0 | 0 |
| cheap_exit | hereditary | 0 | 7.368 | 0.58 | undefined | 16.417 | 0 | 0 | 0 |
| costly_exit | neo_monarchy | 0 | 6.865 | 0.594 | undefined | 10.792 | 0 | 0 | 0 |
| costly_exit | resident_vote | 0 | 6.618 | 0.57 | undefined | 1.042 | 0 | 0 | 0 |
| costly_exit | hereditary | 0 | 6.809 | 0.585 | undefined | 15.917 | 0 | 0 | 0 |
| resistance_disabled | neo_monarchy | 0 | 6.757 | 0.586 | undefined | 0 | 0 | 0 | 0 |
| resistance_disabled | resident_vote | 0 | 6.764 | 0.588 | undefined | 0 | 0 | 0 | 0 |
| resistance_disabled | hereditary | 0 | 6.66 | 0.567 | undefined | 0 | 0 | 0 | 0 |
| political_social_learning_off | neo_monarchy | 0 | 6.917 | 0.599 | undefined | 11.125 | 0.125 | 0.125 | 0 |
| political_social_learning_off | resident_vote | 0 | 6.892 | 0.589 | undefined | 1.083 | 0 | 0 | 0 |
| political_social_learning_off | hereditary | 0 | 6.601 | 0.588 | undefined | 16.083 | 0.042 | 0 | 0 |
| zero_voice_preference | neo_monarchy | 0 | 7.108 | 0.595 | undefined | 12 | 0 | 0 | 0 |
| zero_voice_preference | resident_vote | 0 | 6.972 | 0.578 | undefined | 1.083 | 0 | 0 | 0 |
| zero_voice_preference | hereditary | 0 | 6.531 | 0.591 | undefined | 16.417 | 0.042 | 0.042 | 0 |
| genetic_expression_off | neo_monarchy | 0 | 6.663 | 0.576 | undefined | 9.792 | 0 | 0 | 0 |
| genetic_expression_off | resident_vote | 0 | 6.764 | 0.584 | undefined | 1.5 | 0 | 0 | 0 |
| genetic_expression_off | hereditary | 0 | 6.674 | 0.59 | undefined | 15.25 | 0 | 0 | 0 |

## institutions: every prespecified primary contrast

Positive numbers mean the stated signed linear contrast, not “better.”
Factorial main effects average the other factor; interactions are differences
of differences. No confidence interval is an empirical political estimate.

### abundant

| Contrast | Metric | Difference | Approximate t95 | Complete seeds | Missing seeds |
| --- | --- | --- | --- | --- | --- |
| cheap_exit_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| cheap_exit_minus_reference | final_private_food_bottom_quintile_mean | 0.238 | [0.051, 0.425] | 8 | 0 |
| cheap_exit_minus_reference | nutrition_fraction | 0.003 | [-0.003, 0.008] | 8 | 0 |
| cheap_exit_minus_reference | population_time_per_founder | 5.86 | [-14.012, 25.732] | 8 | 0 |
| cheap_exit_minus_reference | resistance.extracted_food | 148.542 | [-308.641, 605.724] | 8 | 0 |
| cheap_exit_minus_reference | resistance.failed_replacements | 0.167 | [-2.76, 3.093] | 8 | 0 |
| cheap_exit_minus_reference | resistance.grievance_exposure | 47.466 | [-102.819, 197.752] | 8 | 0 |
| cheap_exit_minus_reference | resistance.participants | -0.417 | [-6.507, 5.674] | 8 | 0 |
| cheap_exit_minus_reference | resistance.successful_replacements | -0.292 | [-1.619, 1.036] | 8 | 0 |
| costly_exit_minus_cheap_exit | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| costly_exit_minus_cheap_exit | final_private_food_bottom_quintile_mean | -0.315 | [-0.705, 0.074] | 8 | 0 |
| costly_exit_minus_cheap_exit | nutrition_fraction | -0.002 | [-0.007, 0.003] | 8 | 0 |
| costly_exit_minus_cheap_exit | population_time_per_founder | -13.354 | [-27.214, 0.505] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.extracted_food | -262.708 | [-682.178, 156.761] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.failed_replacements | 0.958 | [-3.718, 5.634] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.grievance_exposure | -96.997 | [-232.646, 38.653] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.participants | 2.75 | [-5.829, 11.329] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.successful_replacements | 0.5 | [-1.674, 2.674] | 8 | 0 |
| resistance_disabled_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| resistance_disabled_minus_reference | final_private_food_bottom_quintile_mean | 0.181 | [-0.15, 0.512] | 8 | 0 |
| resistance_disabled_minus_reference | nutrition_fraction | -0.007 | [-0.015, 0.001] | 8 | 0 |
| resistance_disabled_minus_reference | population_time_per_founder | -15.58 | [-31.037, -0.123] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.extracted_food | -1,412.292 | [-1,643.39, -1,181.194] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.failed_replacements | -7.25 | [-8.947, -5.553] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.grievance_exposure | undefined | undefined | 0 | 8 |
| resistance_disabled_minus_reference | resistance.participants | -15 | [-18.347, -11.653] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.successful_replacements | -3.708 | [-4.274, -3.142] | 8 | 0 |
| political_social_learning_off_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| political_social_learning_off_minus_reference | final_private_food_bottom_quintile_mean | 0.15 | [-0.077, 0.378] | 8 | 0 |
| political_social_learning_off_minus_reference | nutrition_fraction | 0.001 | [-0.005, 0.008] | 8 | 0 |
| political_social_learning_off_minus_reference | population_time_per_founder | 0.132 | [-23.82, 24.084] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.extracted_food | 34.792 | [-310.769, 380.353] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.failed_replacements | 6.583 | [2.405, 10.761] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.grievance_exposure | 36.584 | [-85.72, 158.888] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.participants | 14.542 | [4.691, 24.392] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.successful_replacements | 2.458 | [-0.13, 5.047] | 8 | 0 |
| zero_voice_preference_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | final_private_food_bottom_quintile_mean | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | nutrition_fraction | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | population_time_per_founder | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.extracted_food | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.failed_replacements | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.grievance_exposure | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.participants | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.successful_replacements | 0 | [0, 0] | 8 | 0 |
| genetic_expression_off_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| genetic_expression_off_minus_reference | final_private_food_bottom_quintile_mean | 0.323 | [0.041, 0.606] | 8 | 0 |
| genetic_expression_off_minus_reference | nutrition_fraction | 0.003 | [-0.003, 0.009] | 8 | 0 |
| genetic_expression_off_minus_reference | population_time_per_founder | 2.253 | [-16.426, 20.933] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.extracted_food | -56.833 | [-333.041, 219.375] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.failed_replacements | 1.5 | [-3.177, 6.177] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.grievance_exposure | -21.803 | [-123.584, 79.978] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.participants | 3.292 | [-4.462, 11.045] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.successful_replacements | 0.125 | [-1.103, 1.353] | 8 | 0 |

### constrained

| Contrast | Metric | Difference | Approximate t95 | Complete seeds | Missing seeds |
| --- | --- | --- | --- | --- | --- |
| cheap_exit_minus_reference | extinct_by_horizon | -0.125 | [-0.269, 0.019] | 8 | 0 |
| cheap_exit_minus_reference | final_private_food_bottom_quintile_mean | -0.378 | [-1.505, 0.75] | 5 | 3 |
| cheap_exit_minus_reference | nutrition_fraction | 0.015 | [0.002, 0.027] | 8 | 0 |
| cheap_exit_minus_reference | population_time_per_founder | 6.27 | [1.606, 10.933] | 8 | 0 |
| cheap_exit_minus_reference | resistance.extracted_food | 76.625 | [41.137, 112.113] | 8 | 0 |
| cheap_exit_minus_reference | resistance.failed_replacements | 6.917 | [3.797, 10.037] | 8 | 0 |
| cheap_exit_minus_reference | resistance.grievance_exposure | 27.807 | [10.436, 45.177] | 8 | 0 |
| cheap_exit_minus_reference | resistance.participants | 14.833 | [8.759, 20.908] | 8 | 0 |
| cheap_exit_minus_reference | resistance.successful_replacements | 3.958 | [2.473, 5.444] | 8 | 0 |
| costly_exit_minus_cheap_exit | extinct_by_horizon | 0.167 | [0.018, 0.316] | 8 | 0 |
| costly_exit_minus_cheap_exit | final_private_food_bottom_quintile_mean | 0.042 | [-0.091, 0.174] | 4 | 4 |
| costly_exit_minus_cheap_exit | nutrition_fraction | -0.005 | [-0.021, 0.011] | 8 | 0 |
| costly_exit_minus_cheap_exit | population_time_per_founder | -8.039 | [-11.931, -4.147] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.extracted_food | -71.417 | [-123.443, -19.39] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.failed_replacements | -5.417 | [-9.413, -1.42] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.grievance_exposure | -31.097 | [-55.343, -6.851] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.participants | -10.958 | [-17.733, -4.184] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.successful_replacements | -2.25 | [-4.103, -0.397] | 8 | 0 |
| resistance_disabled_minus_reference | extinct_by_horizon | -0.083 | [-0.212, 0.046] | 8 | 0 |
| resistance_disabled_minus_reference | final_private_food_bottom_quintile_mean | -0.4 | [-1.511, 0.711] | 5 | 3 |
| resistance_disabled_minus_reference | nutrition_fraction | 0.005 | [-0.006, 0.017] | 8 | 0 |
| resistance_disabled_minus_reference | population_time_per_founder | 1.979 | [-2.174, 6.132] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.extracted_food | -191.167 | [-218.043, -164.29] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.failed_replacements | -9.375 | [-11.526, -7.224] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.grievance_exposure | undefined | undefined | 0 | 8 |
| resistance_disabled_minus_reference | resistance.participants | -16.167 | [-19.732, -12.601] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.successful_replacements | -2.917 | [-3.924, -1.909] | 8 | 0 |
| political_social_learning_off_minus_reference | extinct_by_horizon | -0.042 | [-0.14, 0.057] | 8 | 0 |
| political_social_learning_off_minus_reference | final_private_food_bottom_quintile_mean | -0.4 | [-1.511, 0.711] | 5 | 3 |
| political_social_learning_off_minus_reference | nutrition_fraction | 0.012 | [-0.003, 0.026] | 8 | 0 |
| political_social_learning_off_minus_reference | population_time_per_founder | 2.222 | [-0.759, 5.204] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.extracted_food | 15.292 | [-31.669, 62.252] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.failed_replacements | 9.875 | [5.33, 14.42] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.grievance_exposure | 10.128 | [-9.433, 29.688] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.participants | 17.917 | [9.824, 26.01] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.successful_replacements | 3.958 | [1.381, 6.536] | 8 | 0 |
| zero_voice_preference_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | final_private_food_bottom_quintile_mean | 0 | [0, 0] | 5 | 3 |
| zero_voice_preference_minus_reference | nutrition_fraction | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | population_time_per_founder | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.extracted_food | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.failed_replacements | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.grievance_exposure | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.participants | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.successful_replacements | 0 | [0, 0] | 8 | 0 |
| genetic_expression_off_minus_reference | extinct_by_horizon | -0.125 | [-0.269, 0.019] | 8 | 0 |
| genetic_expression_off_minus_reference | final_private_food_bottom_quintile_mean | -0.244 | [-1.441, 0.952] | 5 | 3 |
| genetic_expression_off_minus_reference | nutrition_fraction | 0.017 | [0.005, 0.029] | 8 | 0 |
| genetic_expression_off_minus_reference | population_time_per_founder | 5.734 | [1.476, 9.992] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.extracted_food | 70.542 | [13.114, 127.969] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.failed_replacements | 3.208 | [-0.788, 7.205] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.grievance_exposure | 24.825 | [1.747, 47.903] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.participants | 6.5 | [0.781, 12.219] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.successful_replacements | 1.208 | [-0.01, 2.427] | 8 | 0 |

### scarce

| Contrast | Metric | Difference | Approximate t95 | Complete seeds | Missing seeds |
| --- | --- | --- | --- | --- | --- |
| cheap_exit_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| cheap_exit_minus_reference | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| cheap_exit_minus_reference | nutrition_fraction | -0 | [-0.015, 0.014] | 8 | 0 |
| cheap_exit_minus_reference | population_time_per_founder | 0.019 | [-0.152, 0.189] | 8 | 0 |
| cheap_exit_minus_reference | resistance.extracted_food | -0.792 | [-3.99, 2.406] | 8 | 0 |
| cheap_exit_minus_reference | resistance.failed_replacements | -0.333 | [-0.727, 0.061] | 8 | 0 |
| cheap_exit_minus_reference | resistance.grievance_exposure | -0.059 | [-1.652, 1.535] | 8 | 0 |
| cheap_exit_minus_reference | resistance.participants | -0.417 | [-0.857, 0.024] | 8 | 0 |
| cheap_exit_minus_reference | resistance.successful_replacements | -0.042 | [-0.14, 0.057] | 8 | 0 |
| costly_exit_minus_cheap_exit | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| costly_exit_minus_cheap_exit | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| costly_exit_minus_cheap_exit | nutrition_fraction | -0.005 | [-0.018, 0.009] | 8 | 0 |
| costly_exit_minus_cheap_exit | population_time_per_founder | -0.125 | [-0.204, -0.046] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.extracted_food | -0.958 | [-3.654, 1.737] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.failed_replacements | -0.167 | [-0.425, 0.091] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.grievance_exposure | -0.826 | [-2.226, 0.574] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.participants | -0.25 | [-0.665, 0.165] | 8 | 0 |
| costly_exit_minus_cheap_exit | resistance.successful_replacements | 0 | [0, 0] | 8 | 0 |
| resistance_disabled_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| resistance_disabled_minus_reference | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| resistance_disabled_minus_reference | nutrition_fraction | -0.008 | [-0.022, 0.006] | 8 | 0 |
| resistance_disabled_minus_reference | population_time_per_founder | -0.144 | [-0.444, 0.157] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.extracted_food | -29.5 | [-33.338, -25.662] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.failed_replacements | -0.75 | [-1.322, -0.178] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.grievance_exposure | undefined | undefined | 0 | 8 |
| resistance_disabled_minus_reference | resistance.participants | -0.917 | [-1.627, -0.206] | 8 | 0 |
| resistance_disabled_minus_reference | resistance.successful_replacements | -0.042 | [-0.14, 0.057] | 8 | 0 |
| political_social_learning_off_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| political_social_learning_off_minus_reference | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| political_social_learning_off_minus_reference | nutrition_fraction | 0.004 | [-0.003, 0.011] | 8 | 0 |
| political_social_learning_off_minus_reference | population_time_per_founder | -0.067 | [-0.241, 0.106] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.extracted_food | -1.208 | [-2.853, 0.437] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.failed_replacements | 0.375 | [-0.058, 0.808] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.grievance_exposure | 2.455 | [1.484, 3.426] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.participants | 0.875 | [0.299, 1.451] | 8 | 0 |
| political_social_learning_off_minus_reference | resistance.successful_replacements | 0.125 | [-0.13, 0.38] | 8 | 0 |
| zero_voice_preference_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| zero_voice_preference_minus_reference | nutrition_fraction | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | population_time_per_founder | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.extracted_food | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.failed_replacements | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.grievance_exposure | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.participants | 0 | [0, 0] | 8 | 0 |
| zero_voice_preference_minus_reference | resistance.successful_replacements | 0 | [0, 0] | 8 | 0 |
| genetic_expression_off_minus_reference | extinct_by_horizon | 0 | [0, 0] | 8 | 0 |
| genetic_expression_off_minus_reference | final_private_food_bottom_quintile_mean | undefined | undefined | 0 | 8 |
| genetic_expression_off_minus_reference | nutrition_fraction | -0.004 | [-0.024, 0.015] | 8 | 0 |
| genetic_expression_off_minus_reference | population_time_per_founder | -0.17 | [-0.379, 0.039] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.extracted_food | -2.958 | [-6.587, 0.67] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.failed_replacements | -0.417 | [-1.095, 0.262] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.grievance_exposure | -1.408 | [-2.928, 0.112] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.participants | -0.583 | [-1.396, 0.229] | 8 | 0 |
| genetic_expression_off_minus_reference | resistance.successful_replacements | -0.042 | [-0.14, 0.057] | 8 | 0 |

