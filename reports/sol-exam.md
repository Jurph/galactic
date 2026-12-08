# Sol exam (200 draws per body)

Likeness = share of from-scratch draws a teacher would accept as the body (type on closed book, mass ×2, radius ×1.25, same atmosphere type, and planet temperature ±15%). Moon temperatures are not graded: the available yardsticks do not measure a common temperature statistic.
Albedo grades use bolometric Bond albedo, not catalog brightness.

Intrinsic heat flux (W/m²) is graded only for open-book giants, where the giant type is supplied. The reference is emitted heat minus absorbed sunlight; it does not enter the likeness score.

Triton is not examined individually: draws do not condition on a rare, massive capture. Neptune's satellite system is still graded.

Jupiter and Uranus spacing grades compare the median adjacent period ratio and median gap in mutual Hill radii among moons at least 200 km in radius, excluding captures. Draws with no eligible pair are omitted from spacing only; moon counts are graded separately. Spacing does not diagnose resonance or stability and does not enter likeness.

Rotation grades expose limits of the torque model: resonance capture uses fixed orbits and a nominal permanent figure, while ocean and atmospheric responses are approximate.

| Body | Open book | Closed book | Misses (open book) |
|---|---|---|---|
| Mercury | 18% | 0% | bond_albedo, axial_tilt_deg |
| Venus | 45% | 10% | rotation_h, axial_tilt_deg |
| Earth | 25% | 2% | — |
| Mars | 12% | 0% | — |
| Jupiter | 14% | 8% | — |
| Saturn | 10% | 6% | — |
| Uranus | 18% | 8% | bond_albedo |
| Neptune | 16% | 4% | bond_albedo |
| Luna | 28% | 32% | — |
| Io | 48% | 28% | — |
| Europa | 46% | 20% | bond_albedo |
| Ganymede | 26% | 10% | bond_albedo |
| Callisto | 42% | 16% | bond_albedo |
| Titan | 8% | 2% | radius_km, density_kg_m3 |
| Enceladus | 22% | 10% | density_kg_m3, bond_albedo |

## Giant temperatures at fixed effective temperature

Feed the measured global emission temperature into the 1-bar conversion. This isolates the atmospheric multiplier from the cooling law; it is not a likeness grade.

| Planet | Emitted effective (K) | Observed 1 bar (K) | Observed ratio | Model 1 bar (K) | Model − observed (K) |
|---|---:|---:|---:|---:|---:|
| Jupiter | 125.57 | 165 | 1.314 | 167.0 | +2.0 |
| Saturn | 96.67 | 134 | 1.386 | 128.6 | -5.4 |
| Uranus | 59.1 | 76 | 1.286 | 78.6 | +2.6 |
| Neptune | 59.3 | 72 | 1.214 | 78.9 | +6.9 |

## Mercury — open book (likeness 18%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 3.28e+23 | 2.23e+23 – 1.02e+25 | 0.12 | ok |
| radius_km | 2.44e+03 | 2.54e+03 – 7.1e+03 | 0.03 | edge |
| density_kg_m3 | 5.43e+03 | 3.08e+03 – 6.86e+03 | 0.74 | ok |
| atmosphere | NONE | NONE 74%, CO2_THICK 26% | 0.73 | ok |
| pressure_bar | 0 | 0 – 87.7 | 0.37 | ok |
| bond_albedo | 0.068 | 0.0789 – 0.785 | 0.01 | miss |
| surface_temp_k | 440 | 433 – 998 | 0.72 | ok |
| largest_basin_frac | 0.32 | 0 – 1.12 | 0.56 | ok |
| rotation_h | 1.41e+03 | 30.2 – 1.43e+03 | 0.95 | ok |
| axial_tilt_deg | 0.034 | 1.5 – 143 | 0.01 | miss |
| major_moons | 0 | 0 – 1 | 0.42 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.39 | ok |
| moon_mass_ratio | 0 | 0 – 0.0144 | 0.39 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Venus — open book (likeness 45%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 4.87e+24 | 2.07e+24 – 2.60e+25 | 0.30 | ok |
| radius_km | 6.05e+03 | 4.82e+03 – 9.46e+03 | 0.31 | ok |
| density_kg_m3 | 5.24e+03 | 4.11e+03 – 7.55e+03 | 0.35 | ok |
| atmosphere | CO2_THICK | CO2_THICK 96%, NONE 4% | 0.96 | ok |
| pressure_bar | 92 | 51.8 – 97.7 | 0.86 | ok |
| bond_albedo | 0.77 | 0.693 – 0.8 | 0.68 | ok |
| surface_temp_k | 737 | 632 – 782 | 0.66 | ok |
| largest_basin_frac | 0 | 0 – 0.242 | 0.37 | ok |
| rotation_h | 5.83e+03 | 1.58 – 69 | 1.00 | miss |
| axial_tilt_deg | 177 | 3.49 – 151 | 1.00 | miss |
| major_moons | 0 | 0 – 1 | 0.28 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.14 | ok |
| moon_mass_ratio | 0 | 0 – 0.0206 | 0.14 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Earth — open book (likeness 25%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 5.97e+24 | 2.00e+24 – 2.50e+25 | 0.39 | ok |
| radius_km | 6.37e+03 | 4.78e+03 – 9.63e+03 | 0.38 | ok |
| density_kg_m3 | 5.51e+03 | 4.1e+03 – 7.32e+03 | 0.47 | ok |
| atmosphere | N2_O2 | N2_O2 49%, CO2_THIN 30%, N2 16% | 0.49 | ok |
| pressure_bar | 1.01 | 1.51e-03 – 1.46 | 0.64 | ok |
| bond_albedo | 0.294 | 0.201 – 0.466 | 0.32 | ok |
| surface_temp_k | 288 | 248 – 321 | 0.84 | ok |
| largest_basin_frac | 0 | 0 – 0.199 | 0.41 | ok |
| rotation_h | 23.9 | 1.67 – 62.9 | 0.80 | ok |
| axial_tilt_deg | 23.4 | 3.61 – 126 | 0.30 | ok |
| major_moons | 1 | 0 – 1 | 0.77 | ok |
| largest_moon_share | 1 | 0 – 1 | 0.81 | ok |
| moon_mass_ratio | 0.0123 | 0 – 0.0255 | 0.87 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Mars — open book (likeness 12%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 6.39e+23 | 2.34e+23 – 1.07e+25 | 0.32 | ok |
| radius_km | 3.39e+03 | 2.53e+03 – 7.26e+03 | 0.30 | ok |
| density_kg_m3 | 3.93e+03 | 3.06e+03 – 7.07e+03 | 0.33 | ok |
| atmosphere | CO2_THIN | CO2_THIN 70%, NONE 30% | 0.70 | ok |
| pressure_bar | 6.00e-03 | 0 – 0.0192 | 0.46 | ok |
| bond_albedo | 0.25 | 0.0889 – 0.461 | 0.34 | ok |
| surface_temp_k | 210 | 194 – 221 | 0.61 | ok |
| largest_basin_frac | 0.49 | 0 – 1.1 | 0.82 | ok |
| rotation_h | 24.6 | 1.98 – 99.6 | 0.69 | ok |
| axial_tilt_deg | 25.2 | 1.43 – 114 | 0.53 | ok |
| major_moons | 0 | 0 – 1 | 0.35 | ok |
| largest_moon_share | 0.88 | 0 – 1 | 0.61 | ok |
| moon_mass_ratio | 1.90e-08 | 0 – 0.0189 | 0.61 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Jupiter — open book (likeness 14%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.90e+27 | 4.19e+26 – 2.27e+28 | 0.39 | ok |
| radius_km | 6.99e+04 | 5.22e+04 – 9.33e+04 | 0.41 | ok |
| density_kg_m3 | 1.33e+03 | 190 – 1.94e+04 | 0.39 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 8.4 | 0.709 – 9.62 | 0.81 | ok |
| bond_albedo | 0.503 | 0.309 – 0.503 | 0.94 | ok |
| surface_temp_k | 165 | 143 – 306 | 0.45 | ok |
| rotation_h | 9.93 | 9.43 – 17.7 | 0.10 | ok |
| axial_tilt_deg | 3.13 | 1.55 – 31.1 | 0.16 | ok |
| major_moons | 4 | 2 – 6 | 0.53 | ok |
| largest_moon_share | 0.377 | 0.236 – 0.993 | 0.47 | ok |
| moon_mass_ratio | 2.07e-04 | 5.28e-05 – 2.66e-04 | 0.82 | ok |
| massive_rings | False | False 68%, True 32% | 0.69 | ok |
| retrograde_major_moon | False | False 98%, True 2% | 0.97 | ok |
| median_moon_period_ratio | 2.02 | 1.29 – 3.57 | 0.44 | ok |
| median_moon_gap_hill | 15.5 | 11.1 – 40.7 | 0.32 | ok |
| intrinsic_heat_flux_w_m2 | 7.49 | 0.408 – 150 | 0.47 | ok |

## Saturn — open book (likeness 10%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 5.68e+26 | 4.07e+26 – 2.53e+28 | 0.12 | ok |
| radius_km | 5.82e+04 | 5.36e+04 – 9.37e+04 | 0.12 | ok |
| density_kg_m3 | 687 | 214 – 2.26e+04 | 0.29 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 3.55 | 0.912 – 9.27 | 0.32 | ok |
| bond_albedo | 0.41 | 0.312 – 0.502 | 0.55 | ok |
| surface_temp_k | 134 | 112 – 303 | 0.34 | ok |
| rotation_h | 10.7 | 9.33 – 17.8 | 0.22 | ok |
| axial_tilt_deg | 26.7 | 1.15 – 33 | 0.90 | ok |
| major_moons | 6 | 3 – 7 | 0.87 | ok |
| largest_moon_share | 0.957 | 0.247 – 0.99 | 0.78 | ok |
| moon_mass_ratio | 2.47e-04 | 5.18e-05 – 2.52e-04 | 0.95 | ok |
| massive_rings | True | False 70%, True 30% | 0.30 | ok |
| retrograde_major_moon | False | False 82%, True 18% | 0.82 | ok |
| intrinsic_heat_flux_w_m2 | 2.84 | 0.662 – 151 | 0.29 | ok |

## Uranus — open book (likeness 18%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 8.68e+25 | 3.40e+25 – 6.35e+26 | 0.30 | ok |
| radius_km | 2.54e+04 | 1.73e+04 – 3.73e+04 | 0.45 | ok |
| density_kg_m3 | 1.27e+03 | 265 – 1.26e+04 | 0.36 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 8.58 | 0.668 – 9.41 | 0.91 | ok |
| bond_albedo | 0.3 | 0.349 – 0.604 | 0.00 | miss |
| surface_temp_k | 76 | 70.7 – 123 | 0.29 | ok |
| rotation_h | 17.2 | 2.27 – 20.9 | 0.76 | ok |
| axial_tilt_deg | 97.8 | 3.16 – 109 | 0.93 | ok |
| major_moons | 5 | 2 – 6 | 0.82 | ok |
| largest_moon_share | 0.375 | 0.254 – 0.683 | 0.45 | ok |
| moon_mass_ratio | 1.04e-04 | 3.38e-05 – 2.53e-04 | 0.58 | ok |
| massive_rings | False | False 92%, True 8% | 0.92 | ok |
| retrograde_major_moon | False | False 91%, True 9% | 0.91 | ok |
| median_moon_period_ratio | 1.71 | 1.74 – 2.53 | 0.04 | edge |
| median_moon_gap_hill | 16.9 | 10.7 – 30.4 | 0.42 | ok |
| intrinsic_heat_flux_w_m2 | 0.078 | 0.019 – 3.65 | 0.27 | ok |

## Neptune — open book (likeness 16%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.02e+26 | 3.79e+25 – 6.15e+26 | 0.36 | ok |
| radius_km | 2.46e+04 | 1.78e+04 – 3.67e+04 | 0.33 | ok |
| density_kg_m3 | 1.64e+03 | 288 – 1.41e+04 | 0.45 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 9.24 | 0.706 – 9.71 | 0.91 | ok |
| bond_albedo | 0.29 | 0.383 – 0.612 | 0.00 | miss |
| surface_temp_k | 72 | 58.5 – 103 | 0.59 | ok |
| rotation_h | 16.1 | 3.35 – 21.6 | 0.67 | ok |
| axial_tilt_deg | 28.3 | 3.37 – 121 | 0.58 | ok |
| major_moons | 2 | 2 – 7 | 0.05 | edge |
| largest_moon_share | 0.995 | 0.255 – 0.685 | 0.99 | edge |
| moon_mass_ratio | 2.09e-04 | 3.87e-05 – 2.60e-04 | 0.91 | ok |
| massive_rings | False | False 95%, True 5% | 0.95 | ok |
| retrograde_major_moon | True | False 78%, True 22% | 0.23 | edge |
| intrinsic_heat_flux_w_m2 | 0.433 | 0.0254 – 1.89 | 0.69 | ok |

## Luna — open book (likeness 28%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 7.34e+22 | 7.90e+15 – 1.28e+23 | 0.81 | ok |
| radius_km | 1.74e+03 | 7.82 – 2.04e+03 | 0.85 | ok |
| density_kg_m3 | 3.34e+03 | 3.3e+03 – 4.24e+03 | 0.07 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| bond_albedo | 0.11 | 0.0803 – 0.139 | 0.52 | ok |
| largest_basin_frac | 0.72 | 0.288 – 1.41 | 0.57 | ok |
| origin | impact_debris | impact_debris 48%, disruption_debris 31%, unknown 21% | 0.48 | ok |

## Io — open book (likeness 48%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 8.93e+22 | 7.89e+20 – 1.58e+23 | 0.79 | ok |
| radius_km | 1.82e+03 | 359 – 2.14e+03 | 0.82 | ok |
| density_kg_m3 | 3.53e+03 | 3.34e+03 – 4.24e+03 | 0.24 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| bond_albedo | 0.52 | 0.0895 – 0.683 | 0.51 | ok |
| largest_basin_frac | 0 | 0 – 1.33 | 0.26 | ok |
| origin | native | native 88%, ring_spawned 12% | 0.89 | ok |

## Europa — open book (likeness 46%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 4.80e+22 | 1.70e+20 – 1.61e+23 | 0.47 | ok |
| radius_km | 1.56e+03 | 266 – 2.56e+03 | 0.30 | ok |
| density_kg_m3 | 3.01e+03 | 1.72e+03 – 2.93e+03 | 0.97 | edge |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| bond_albedo | 0.55 | 0.592 – 0.739 | 0.00 | miss |
| largest_basin_frac | 0 | 0 – 1.13 | 0.42 | ok |
| origin | native | native 90%, ring_spawned 10% | 0.90 | ok |

## Ganymede — open book (likeness 26%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.48e+23 | 2.33e+22 – 1.80e+23 | 0.91 | ok |
| radius_km | 2.63e+03 | 1.36e+03 – 2.71e+03 | 0.93 | ok |
| density_kg_m3 | 1.94e+03 | 1.71e+03 – 2.81e+03 | 0.20 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| bond_albedo | 0.32 | 0.603 – 0.743 | 0.00 | miss |
| largest_basin_frac | 0.11 | 0 – 0.781 | 0.60 | ok |
| origin | native | native 100%, ring_spawned 0% | 0.99 | ok |

## Callisto — open book (likeness 42%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.08e+23 | 2.28e+22 – 2.47e+23 | 0.79 | ok |
| radius_km | 2.41e+03 | 1.32e+03 – 3.08e+03 | 0.84 | ok |
| density_kg_m3 | 1.83e+03 | 1.71e+03 – 2.81e+03 | 0.11 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| bond_albedo | 0.2 | 0.603 – 0.744 | 0.00 | miss |
| largest_basin_frac | 0.79 | 0 – 0.775 | 0.95 | edge |
| origin | native | native 100% | 1.00 | ok |

## Titan — open book (likeness 8%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.34e+23 | 8.68e+21 – 1.27e+23 | 0.96 | edge |
| radius_km | 2.57e+03 | 944 – 2.28e+03 | 1.00 | miss |
| density_kg_m3 | 1.88e+03 | 2.09e+03 – 3.04e+03 | 0.00 | miss |
| atmosphere | N2_CH4 | NONE 52%, N2_CH4 48% | 0.48 | ok |
| pressure_bar | 1.47 | 0 – 1.93 | 0.73 | ok |
| bond_albedo | 0.265 | 0.224 – 0.534 | 0.48 | ok |
| largest_basin_frac | 0.083 | 0 – 1.01 | 0.35 | ok |
| origin | native | native 100%, captured 0% | 0.99 | ok |

## Enceladus — open book (likeness 22%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.08e+20 | 7.09e+19 – 3.03e+22 | 0.14 | ok |
| radius_km | 252 | 193 – 1.5e+03 | 0.21 | ok |
| density_kg_m3 | 1.61e+03 | 1.74e+03 – 2.82e+03 | 0.01 | miss |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| bond_albedo | 0.76 | 0.545 – 0.733 | 0.99 | miss |
| largest_basin_frac | 0.08 | 0 – 1.41 | 0.39 | ok |

## Mercury — closed book (likeness 0%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | TE | IG 71%, TE 21%, GG 6% | 0.21 | edge |
| mass_kg | 3.28e+23 | 8.10e+23 – 1.24e+27 | 0.00 | miss |
| radius_km | 2.44e+03 | 3.7e+03 – 6.06e+04 | 0.00 | miss |
| density_kg_m3 | 5.43e+03 | 654 – 5.71e+03 | 0.94 | ok |
| atmosphere | NONE | H2_HE 77%, NONE 18%, CO2_THICK 5% | 0.18 | edge |
| pressure_bar | 0 | 0 – 50.9 | 0.09 | ok |
| bond_albedo | 0.068 | 0.0752 – 0.712 | 0.04 | edge |
| surface_temp_k | 440 | 436 – 883 | 0.14 | ok |
| largest_basin_frac | 0.32 | 0 – 0.594 | 0.90 | ok |
| rotation_h | 1.41e+03 | 5.35 – 735 | 0.99 | miss |
| axial_tilt_deg | 0.034 | 2.02 – 119 | 0.00 | miss |
| major_moons | 0 | 0 – 4 | 0.08 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.06 | ok |
| moon_mass_ratio | 0 | 0 – 3.54e-03 | 0.06 | ok |
| massive_rings | False | False 94%, True 6% | 0.94 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Venus — closed book (likeness 10%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | TE | TE 66%, IG 29%, GG 4% | 0.66 | ok |
| mass_kg | 4.87e+24 | 5.55e+23 – 2.31e+26 | 0.62 | ok |
| radius_km | 6.05e+03 | 3.32e+03 – 4.94e+04 | 0.62 | ok |
| density_kg_m3 | 5.24e+03 | 430 – 5.76e+03 | 0.88 | ok |
| atmosphere | CO2_THICK | NONE 43%, H2_HE 32%, CO2_THICK 24% | 0.24 | edge |
| pressure_bar | 92 | 0 – 91.9 | 0.95 | edge |
| bond_albedo | 0.77 | 0.061 – 0.797 | 0.91 | ok |
| surface_temp_k | 737 | 318 – 746 | 0.94 | ok |
| largest_basin_frac | 0 | 0 – 1.12 | 0.21 | ok |
| rotation_h | 5.83e+03 | 2.69 – 43.1 | 1.00 | miss |
| axial_tilt_deg | 177 | 3.58 – 132 | 1.00 | miss |
| major_moons | 0 | 0 – 4 | 0.19 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.15 | ok |
| moon_mass_ratio | 0 | 0 – 0.0169 | 0.15 | ok |
| massive_rings | False | False 96%, True 4% | 0.95 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Earth — closed book (likeness 2%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | TE | TE 62%, IG 32%, GG 4% | 0.61 | ok |
| mass_kg | 5.97e+24 | 6.37e+23 – 2.40e+26 | 0.58 | ok |
| radius_km | 6.37e+03 | 3.4e+03 – 5.03e+04 | 0.59 | ok |
| density_kg_m3 | 5.51e+03 | 411 – 6.04e+03 | 0.92 | ok |
| atmosphere | N2_O2 | H2_HE 38%, NONE 27%, N2_O2 21% | 0.21 | edge |
| pressure_bar | 1.01 | 0 – 8.45 | 0.49 | ok |
| bond_albedo | 0.294 | 0.0747 – 0.582 | 0.39 | ok |
| surface_temp_k | 288 | 258 – 348 | 0.56 | ok |
| largest_basin_frac | 0 | 0 – 0.672 | 0.29 | ok |
| rotation_h | 23.9 | 2.17 – 41.2 | 0.84 | ok |
| axial_tilt_deg | 23.4 | 2.27 – 138 | 0.47 | ok |
| major_moons | 1 | 0 – 5 | 0.49 | ok |
| largest_moon_share | 1 | 0 – 1 | 0.86 | ok |
| moon_mass_ratio | 0.0123 | 0 – 0.0192 | 0.93 | ok |
| massive_rings | False | False 98%, True 2% | 0.97 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Mars — closed book (likeness 0%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | TE | SE 32%, IG 24%, AB 22% | 0.14 | edge |
| mass_kg | 6.39e+23 | 1.23e+21 – 1.08e+27 | 0.23 | ok |
| radius_km | 3.39e+03 | 412 – 6.92e+04 | 0.23 | ok |
| density_kg_m3 | 3.93e+03 | 372 – 1.03e+04 | 0.33 | ok |
| atmosphere | CO2_THIN | H2_HE 35%, N2_O2 22%, NONE 22% | 0.20 | edge |
| pressure_bar | 6.00e-03 | 0 – 8.66 | 0.26 | ok |
| bond_albedo | 0.25 | 0.115 – 0.544 | 0.21 | ok |
| surface_temp_k | 210 | 192 – 269 | 0.34 | ok |
| largest_basin_frac | 0.49 | 0 – 1 | 0.85 | ok |
| rotation_h | 24.6 | 1.74 – 76.2 | 0.79 | ok |
| axial_tilt_deg | 25.2 | 1.67 – 114 | 0.58 | ok |
| major_moons | 0 | 0 – 5 | 0.24 | ok |
| largest_moon_share | 0.88 | 0 – 1 | 0.69 | ok |
| moon_mass_ratio | 1.90e-08 | 0 – 0.016 | 0.47 | ok |
| massive_rings | False | False 96%, True 4% | 0.95 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Jupiter — closed book (likeness 8%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | GG | IG 42%, GG 40%, SE 12% | 0.40 | ok |
| mass_kg | 1.90e+27 | 3.44e+22 – 1.15e+28 | 0.82 | ok |
| radius_km | 6.99e+04 | 1.22e+03 – 9.12e+04 | 0.77 | ok |
| density_kg_m3 | 1.33e+03 | 221 – 1.05e+04 | 0.39 | ok |
| atmosphere | H2_HE | H2_HE 94%, NONE 6% | 0.94 | ok |
| pressure_bar | 8.4 | 0 – 9.67 | 0.86 | ok |
| bond_albedo | 0.503 | 0.26 – 0.592 | 0.80 | ok |
| surface_temp_k | 165 | 118 – 249 | 0.82 | ok |
| rotation_h | 9.93 | 2.46 – 31.4 | 0.26 | ok |
| axial_tilt_deg | 3.13 | 1.03 – 107 | 0.10 | ok |
| major_moons | 4 | 0 – 5 | 0.65 | ok |
| largest_moon_share | 0.377 | 0 – 1 | 0.43 | ok |
| moon_mass_ratio | 2.07e-04 | 0 – 4.23e-03 | 0.86 | ok |
| massive_rings | False | False 77%, True 23% | 0.77 | ok |
| retrograde_major_moon | False | False 98%, True 2% | 0.98 | ok |
| median_moon_period_ratio | 2.02 | 1.72 – 3.73 | 0.38 | ok |
| median_moon_gap_hill | 15.5 | 11.1 – 35.1 | 0.21 | ok |

## Saturn — closed book (likeness 6%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | GG | GG 43%, IG 32%, SE 16% | 0.43 | ok |
| mass_kg | 5.68e+26 | 7.12e+21 – 1.78e+28 | 0.60 | ok |
| radius_km | 5.82e+04 | 733 – 8.85e+04 | 0.67 | ok |
| density_kg_m3 | 687 | 256 – 1.56e+04 | 0.20 | ok |
| atmosphere | H2_HE | H2_HE 92%, NONE 8% | 0.92 | ok |
| pressure_bar | 3.55 | 0 – 9.31 | 0.41 | ok |
| bond_albedo | 0.41 | 0.199 – 0.569 | 0.52 | ok |
| surface_temp_k | 134 | 86.6 – 279 | 0.69 | ok |
| rotation_h | 10.7 | 4 – 23 | 0.34 | ok |
| axial_tilt_deg | 26.7 | 1.42 – 107 | 0.71 | ok |
| major_moons | 6 | 0 – 6 | 0.92 | ok |
| largest_moon_share | 0.957 | 0 – 1 | 0.80 | ok |
| moon_mass_ratio | 2.47e-04 | 0 – 5.13e-03 | 0.84 | ok |
| massive_rings | True | False 84%, True 16% | 0.15 | edge |
| retrograde_major_moon | False | False 94%, True 6% | 0.94 | ok |

## Uranus — closed book (likeness 8%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | IG | IG 46%, GG 38%, AB 15% | 0.47 | ok |
| mass_kg | 8.68e+25 | 1.56e+21 – 1.85e+28 | 0.30 | ok |
| radius_km | 2.54e+04 | 473 – 8.86e+04 | 0.41 | ok |
| density_kg_m3 | 1.27e+03 | 300 – 1.42e+04 | 0.27 | ok |
| atmosphere | H2_HE | H2_HE 85%, NONE 15% | 0.85 | ok |
| pressure_bar | 8.58 | 0 – 9.17 | 0.91 | ok |
| bond_albedo | 0.3 | 0.133 – 0.597 | 0.12 | ok |
| surface_temp_k | 76 | 59.7 – 265 | 0.32 | ok |
| rotation_h | 17.2 | 4.93 – 39 | 0.73 | ok |
| axial_tilt_deg | 97.8 | 0.96 – 94 | 0.95 | edge |
| major_moons | 5 | 0 – 9 | 0.59 | ok |
| largest_moon_share | 0.375 | 0 – 0.968 | 0.58 | ok |
| moon_mass_ratio | 1.04e-04 | 0 – 2.54e-04 | 0.55 | ok |
| massive_rings | False | False 90%, True 10% | 0.90 | ok |
| retrograde_major_moon | False | False 74%, True 26% | 0.73 | ok |
| median_moon_period_ratio | 1.71 | 1.66 – 2.43 | 0.09 | ok |
| median_moon_gap_hill | 16.9 | 10.9 – 28.6 | 0.40 | ok |

## Neptune — closed book (likeness 4%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | IG | AB 50%, IG 28%, GG 18% | 0.28 | ok |
| mass_kg | 1.02e+26 | 9.29e+20 – 8.17e+27 | 0.65 | ok |
| radius_km | 2.46e+04 | 373 – 8.32e+04 | 0.67 | ok |
| density_kg_m3 | 1.64e+03 | 316 – 1.3e+04 | 0.21 | ok |
| atmosphere | H2_HE | NONE 50%, H2_HE 46%, N2_CH4 4% | 0.46 | ok |
| pressure_bar | 9.24 | 0 – 9.24 | 0.95 | ok |
| bond_albedo | 0.29 | 0.114 – 0.803 | 0.36 | ok |
| surface_temp_k | 72 | 34.3 – 195 | 0.70 | ok |
| rotation_h | 16.1 | 4.37 – 76.6 | 0.52 | ok |
| axial_tilt_deg | 28.3 | 1.33 – 80.7 | 0.79 | ok |
| major_moons | 2 | 0 – 9 | 0.56 | ok |
| largest_moon_share | 0.995 | 0 – 0.977 | 0.96 | edge |
| moon_mass_ratio | 2.09e-04 | 0 – 2.23e-04 | 0.94 | ok |
| massive_rings | False | False 91%, True 9% | 0.91 | ok |
| retrograde_major_moon | True | False 78%, True 22% | 0.22 | edge |

## Luna — closed book (likeness 32%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | R | R 84%, O 9%, M 5% | 0.84 | ok |
| mass_kg | 7.34e+22 | 9.09e+15 – 1.29e+23 | 0.79 | ok |
| radius_km | 1.74e+03 | 8.14 – 2.05e+03 | 0.81 | ok |
| density_kg_m3 | 3.34e+03 | 2.55e+03 – 6.05e+03 | 0.17 | ok |
| atmosphere | NONE | NONE 100%, N2_CH4 0% | 0.99 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| bond_albedo | 0.11 | 0.0808 – 0.45 | 0.46 | ok |
| largest_basin_frac | 0.72 | 0.249 – 1.33 | 0.56 | ok |
| origin | impact_debris | impact_debris 45%, disruption_debris 31%, unknown 24% | 0.45 | ok |

## Io — closed book (likeness 28%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | R | R 50%, I 38%, O 10% | 0.50 | ok |
| mass_kg | 8.93e+22 | 1.27e+21 – 1.52e+23 | 0.77 | ok |
| radius_km | 1.82e+03 | 492 – 2.44e+03 | 0.68 | ok |
| density_kg_m3 | 3.53e+03 | 1.92e+03 – 4.15e+03 | 0.61 | ok |
| atmosphere | NONE | NONE 96%, N2_CH4 4%, N2 0% | 0.95 | ok |
| pressure_bar | 0 | 0 – 0 | 0.48 | ok |
| bond_albedo | 0.52 | 0.0999 – 0.697 | 0.31 | ok |
| largest_basin_frac | 0 | 0 – 0.992 | 0.37 | ok |
| origin | native | native 92%, ring_spawned 8% | 0.92 | ok |

## Europa — closed book (likeness 20%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 48%, I 43%, O 8% | 0.43 | ok |
| mass_kg | 4.80e+22 | 4.79e+20 – 1.45e+23 | 0.48 | ok |
| radius_km | 1.56e+03 | 342 – 2.27e+03 | 0.47 | ok |
| density_kg_m3 | 3.01e+03 | 1.85e+03 – 4.16e+03 | 0.49 | ok |
| atmosphere | NONE | NONE 98%, N2_CH4 2% | 0.97 | ok |
| pressure_bar | 0 | 0 – 0 | 0.49 | ok |
| bond_albedo | 0.55 | 0.0883 – 0.724 | 0.57 | ok |
| largest_basin_frac | 0 | 0 – 1.39 | 0.19 | ok |
| origin | native | native 86%, ring_spawned 14% | 0.85 | ok |

## Ganymede — closed book (likeness 10%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 47%, I 42%, O 10% | 0.42 | ok |
| mass_kg | 1.48e+23 | 1.72e+22 – 1.81e+23 | 0.92 | ok |
| radius_km | 2.63e+03 | 1.09e+03 – 2.61e+03 | 0.96 | edge |
| density_kg_m3 | 1.94e+03 | 1.91e+03 – 4.14e+03 | 0.06 | ok |
| atmosphere | NONE | NONE 96%, N2_CH4 4% | 0.96 | ok |
| pressure_bar | 0 | 0 – 0 | 0.48 | ok |
| bond_albedo | 0.32 | 0.0902 – 0.731 | 0.53 | ok |
| largest_basin_frac | 0.11 | 0 – 1.35 | 0.33 | ok |
| origin | native | native 96%, ring_spawned 4% | 0.96 | ok |

## Callisto — closed book (likeness 16%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 48%, I 40%, O 9% | 0.40 | ok |
| mass_kg | 1.08e+23 | 2.18e+22 – 2.94e+23 | 0.73 | ok |
| radius_km | 2.41e+03 | 1.17e+03 – 2.9e+03 | 0.89 | ok |
| density_kg_m3 | 1.83e+03 | 1.77e+03 – 4.21e+03 | 0.07 | ok |
| atmosphere | NONE | NONE 96%, N2_CH4 4% | 0.96 | ok |
| pressure_bar | 0 | 0 – 0 | 0.48 | ok |
| bond_albedo | 0.2 | 0.0846 – 0.726 | 0.52 | ok |
| largest_basin_frac | 0.79 | 0 – 1.21 | 0.80 | ok |
| origin | native | native 100% | 1.00 | ok |

## Titan — closed book (likeness 2%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | O | R 55%, I 34%, O 10% | 0.10 | edge |
| mass_kg | 1.34e+23 | 9.36e+21 – 1.40e+23 | 0.94 | ok |
| radius_km | 2.57e+03 | 938 – 2.28e+03 | 0.99 | miss |
| density_kg_m3 | 1.88e+03 | 1.96e+03 – 4.16e+03 | 0.04 | edge |
| atmosphere | N2_CH4 | NONE 96%, N2_CH4 4% | 0.04 | miss |
| pressure_bar | 1.47 | 0 – 0 | 0.97 | edge |
| bond_albedo | 0.265 | 0.09 – 0.727 | 0.59 | ok |
| largest_basin_frac | 0.083 | 0 – 1.17 | 0.24 | ok |
| origin | native | native 100% | 1.00 | ok |

## Enceladus — closed book (likeness 10%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 50%, I 42%, O 7% | 0.41 | ok |
| mass_kg | 1.08e+20 | 8.14e+19 – 3.57e+22 | 0.10 | ok |
| radius_km | 252 | 188 – 1.4e+03 | 0.21 | ok |
| density_kg_m3 | 1.61e+03 | 1.85e+03 – 4.2e+03 | 0.01 | miss |
| atmosphere | NONE | NONE 98%, N2_CH4 2% | 0.98 | ok |
| pressure_bar | 0 | 0 – 0 | 0.49 | ok |
| bond_albedo | 0.76 | 0.0866 – 0.718 | 1.00 | miss |
| largest_basin_frac | 0.08 | 0 – 1.41 | 0.28 | ok |
