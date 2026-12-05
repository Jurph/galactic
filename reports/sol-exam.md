# Sol exam (200 draws per body)

Likeness = share of from-scratch draws a teacher would accept as the body (type on closed book, mass ×2, radius ×1.25, same atmosphere type, surface temperature ±15%).

| Body | Open book | Closed book | Misses (open book) |
|---|---|---|---|
| Mercury | 18% | 4% | — |
| Venus | 45% | 17% | — |
| Earth | 3% | 0% | atmosphere |
| Mars | 12% | 0% | — |
| Jupiter | 14% | 10% | — |
| Saturn | 11% | 6% | — |
| Uranus | 19% | 8% | — |
| Neptune | 16% | 4% | largest_moon_share |
| Luna | 28% | 32% | surface_temp_k |
| Io | 36% | 22% | — |
| Europa | 44% | 20% | surface_temp_k |
| Ganymede | 10% | 4% | albedo, surface_temp_k |
| Callisto | 0% | 0% | albedo, surface_temp_k |
| Titan | 8% | 2% | radius_km, density_kg_m3, albedo |
| Enceladus | 20% | 10% | density_kg_m3, albedo |
| Triton | 3% | 0% | mass_kg, radius_km, largest_basin_frac, origin |

## Mercury — open book (likeness 18%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 3.28e+23 | 2.23e+23 – 1.02e+25 | 0.12 | ok |
| radius_km | 2.44e+03 | 2.54e+03 – 7.1e+03 | 0.03 | edge |
| density_kg_m3 | 5.43e+03 | 3.08e+03 – 6.86e+03 | 0.74 | ok |
| albedo | 0.088 | 0.0789 – 0.785 | 0.17 | ok |
| atmosphere | NONE | NONE 74%, CO2_THICK 26% | 0.73 | ok |
| pressure_bar | 0 | 0 – 87.7 | 0.37 | ok |
| surface_temp_k | 440 | 433 – 998 | 0.72 | ok |
| largest_basin_frac | 0.32 | 0 – 1.21 | 0.53 | ok |
| rotation_h | 1.41e+03 | 724 – 6.04e+03 | 0.35 | ok |
| axial_tilt_deg | 0.034 | 0.105 – 180 | 0.01 | edge |
| major_moons | 0 | 0 – 1 | 0.43 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.37 | ok |
| moon_mass_ratio | 0 | 0 – 6.16e-03 | 0.37 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Venus — open book (likeness 45%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 4.87e+24 | 2.07e+24 – 2.60e+25 | 0.30 | ok |
| radius_km | 6.05e+03 | 4.82e+03 – 9.46e+03 | 0.31 | ok |
| density_kg_m3 | 5.24e+03 | 4.11e+03 – 7.55e+03 | 0.35 | ok |
| albedo | 0.76 | 0.693 – 0.8 | 0.60 | ok |
| atmosphere | CO2_THICK | CO2_THICK 96%, NONE 4% | 0.96 | ok |
| pressure_bar | 92 | 51.8 – 97.7 | 0.86 | ok |
| surface_temp_k | 737 | 632 – 782 | 0.66 | ok |
| largest_basin_frac | 0 | 0 – 0.215 | 0.36 | ok |
| rotation_h | 5.83e+03 | 1.77e+03 – 1.46e+04 | 0.54 | ok |
| axial_tilt_deg | 177 | 0.125 – 180 | 0.75 | ok |
| major_moons | 0 | 0 – 1 | 0.28 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.13 | ok |
| moon_mass_ratio | 0 | 0 – 0.0176 | 0.13 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Earth — open book (likeness 3%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 5.97e+24 | 2.00e+24 – 2.50e+25 | 0.39 | ok |
| radius_km | 6.37e+03 | 4.78e+03 – 9.63e+03 | 0.38 | ok |
| density_kg_m3 | 5.51e+03 | 4.1e+03 – 7.32e+03 | 0.47 | ok |
| albedo | 0.306 | 0.201 – 0.466 | 0.36 | ok |
| atmosphere | N2_O2 | CO2_THIN 56%, N2 36%, NONE 4% | 0.04 | miss |
| pressure_bar | 1.01 | 1.51e-03 – 1.56 | 0.76 | ok |
| surface_temp_k | 288 | 243 – 307 | 0.88 | ok |
| largest_basin_frac | 0 | 0 – 0.176 | 0.40 | ok |
| rotation_h | 23.9 | 7.94 – 110 | 0.48 | ok |
| axial_tilt_deg | 23.4 | 3.42 – 135 | 0.37 | ok |
| major_moons | 1 | 0 – 1 | 0.81 | ok |
| largest_moon_share | 1 | 0 – 1 | 0.82 | ok |
| moon_mass_ratio | 0.0123 | 0 – 0.0161 | 0.93 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Mars — open book (likeness 12%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 6.39e+23 | 2.34e+23 – 1.07e+25 | 0.32 | ok |
| radius_km | 3.39e+03 | 2.53e+03 – 7.26e+03 | 0.30 | ok |
| density_kg_m3 | 3.93e+03 | 3.06e+03 – 7.07e+03 | 0.33 | ok |
| albedo | 0.25 | 0.0889 – 0.461 | 0.34 | ok |
| atmosphere | CO2_THIN | CO2_THIN 70%, NONE 30% | 0.70 | ok |
| pressure_bar | 6.00e-03 | 0 – 0.0192 | 0.46 | ok |
| surface_temp_k | 210 | 194 – 221 | 0.61 | ok |
| largest_basin_frac | 0.49 | 0 – 1.19 | 0.81 | ok |
| rotation_h | 24.6 | 5.32 – 109 | 0.51 | ok |
| axial_tilt_deg | 25.2 | 1.73 – 126 | 0.47 | ok |
| major_moons | 0 | 0 – 1 | 0.35 | ok |
| largest_moon_share | 0.88 | 0 – 1 | 0.58 | ok |
| moon_mass_ratio | 1.90e-08 | 0 – 0.014 | 0.59 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Jupiter — open book (likeness 14%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.90e+27 | 4.19e+26 – 2.27e+28 | 0.39 | ok |
| radius_km | 6.99e+04 | 5.22e+04 – 9.33e+04 | 0.41 | ok |
| density_kg_m3 | 1.33e+03 | 190 – 1.94e+04 | 0.39 | ok |
| albedo | 0.503 | 0.309 – 0.503 | 0.94 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 8.4 | 0.709 – 9.62 | 0.81 | ok |
| surface_temp_k | 165 | 144 – 308 | 0.42 | ok |
| rotation_h | 9.93 | 9.4 – 17.7 | 0.10 | ok |
| axial_tilt_deg | 3.13 | 1.31 – 30.4 | 0.17 | ok |
| major_moons | 4 | 2 – 6 | 0.51 | ok |
| largest_moon_share | 0.377 | 0.243 – 0.994 | 0.56 | ok |
| moon_mass_ratio | 2.07e-04 | 5.39e-05 – 2.72e-04 | 0.79 | ok |
| massive_rings | False | False 72%, True 28% | 0.71 | ok |
| retrograde_major_moon | False | False 98%, True 2% | 0.98 | ok |

## Saturn — open book (likeness 11%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 5.68e+26 | 4.07e+26 – 2.53e+28 | 0.12 | ok |
| radius_km | 5.82e+04 | 5.36e+04 – 9.37e+04 | 0.12 | ok |
| density_kg_m3 | 687 | 214 – 2.26e+04 | 0.29 | ok |
| albedo | 0.499 | 0.312 – 0.502 | 0.95 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 3.55 | 0.912 – 9.27 | 0.32 | ok |
| surface_temp_k | 134 | 110 – 320 | 0.34 | ok |
| rotation_h | 10.7 | 9.34 – 17.4 | 0.23 | ok |
| axial_tilt_deg | 26.7 | 1.31 – 34.3 | 0.88 | ok |
| major_moons | 6 | 2 – 7 | 0.85 | ok |
| largest_moon_share | 0.957 | 0.255 – 0.994 | 0.76 | ok |
| moon_mass_ratio | 2.47e-04 | 5.19e-05 – 2.58e-04 | 0.92 | ok |
| massive_rings | True | False 70%, True 30% | 0.30 | ok |
| retrograde_major_moon | False | False 82%, True 18% | 0.81 | ok |

## Uranus — open book (likeness 19%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 8.68e+25 | 3.40e+25 – 6.35e+26 | 0.30 | ok |
| radius_km | 2.54e+04 | 1.73e+04 – 3.73e+04 | 0.45 | ok |
| density_kg_m3 | 1.27e+03 | 265 – 1.26e+04 | 0.36 | ok |
| albedo | 0.51 | 0.349 – 0.604 | 0.69 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 8.58 | 0.668 – 9.41 | 0.91 | ok |
| surface_temp_k | 76 | 71.4 – 111 | 0.30 | ok |
| rotation_h | 17.2 | 13.4 – 19.7 | 0.55 | ok |
| axial_tilt_deg | 97.8 | 3.33 – 121 | 0.92 | ok |
| major_moons | 5 | 2 – 6 | 0.80 | ok |
| largest_moon_share | 0.375 | 0.254 – 0.634 | 0.49 | ok |
| moon_mass_ratio | 1.04e-04 | 3.55e-05 – 2.41e-04 | 0.59 | ok |
| massive_rings | False | False 90%, True 10% | 0.91 | ok |
| retrograde_major_moon | False | False 92%, True 8% | 0.92 | ok |

## Neptune — open book (likeness 16%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.02e+26 | 3.79e+25 – 6.15e+26 | 0.36 | ok |
| radius_km | 2.46e+04 | 1.78e+04 – 3.67e+04 | 0.33 | ok |
| density_kg_m3 | 1.64e+03 | 288 – 1.41e+04 | 0.45 | ok |
| albedo | 0.41 | 0.383 – 0.612 | 0.15 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 9.24 | 0.706 – 9.71 | 0.91 | ok |
| surface_temp_k | 72 | 58 – 106 | 0.60 | ok |
| rotation_h | 16.1 | 13.6 – 19.8 | 0.42 | ok |
| axial_tilt_deg | 28.3 | 2.72 – 103 | 0.57 | ok |
| major_moons | 2 | 2 – 7 | 0.04 | edge |
| largest_moon_share | 0.995 | 0.252 – 0.679 | 1.00 | miss |
| moon_mass_ratio | 2.09e-04 | 3.65e-05 – 2.62e-04 | 0.89 | ok |
| massive_rings | False | False 90%, True 10% | 0.90 | ok |
| retrograde_major_moon | True | False 75%, True 25% | 0.25 | ok |

## Luna — open book (likeness 28%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 7.34e+22 | 7.90e+15 – 1.28e+23 | 0.81 | ok |
| radius_km | 1.74e+03 | 7.82 – 2.04e+03 | 0.85 | ok |
| density_kg_m3 | 3.34e+03 | 3.3e+03 – 4.24e+03 | 0.07 | ok |
| albedo | 0.12 | 0.0803 – 0.139 | 0.71 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 250 | 269 – 273 | 0.00 | miss |
| largest_basin_frac | 0.72 | 0.294 – 1.24 | 0.59 | ok |
| origin | impact_debris | impact_debris 48%, disruption_debris 31%, unknown 21% | 0.48 | ok |

## Io — open book (likeness 36%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 8.93e+22 | 7.89e+20 – 1.58e+23 | 0.79 | ok |
| radius_km | 1.82e+03 | 359 – 2.14e+03 | 0.82 | ok |
| density_kg_m3 | 3.53e+03 | 3.34e+03 – 4.24e+03 | 0.24 | ok |
| albedo | 0.63 | 0.0895 – 0.683 | 0.83 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 110 | 91.9 – 119 | 0.55 | ok |
| largest_basin_frac | 0 | 0 – 1.28 | 0.27 | ok |
| origin | native | native 88%, ring_spawned 12% | 0.89 | ok |

## Europa — open book (likeness 44%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 4.80e+22 | 1.70e+20 – 1.61e+23 | 0.47 | ok |
| radius_km | 1.56e+03 | 266 – 2.56e+03 | 0.30 | ok |
| density_kg_m3 | 3.01e+03 | 1.72e+03 – 2.93e+03 | 0.97 | edge |
| albedo | 0.67 | 0.592 – 0.739 | 0.52 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 102 | 87.4 – 97.7 | 1.00 | miss |
| largest_basin_frac | 0 | 0 – 1.05 | 0.43 | ok |
| origin | native | native 90%, ring_spawned 10% | 0.90 | ok |

## Ganymede — open book (likeness 10%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.48e+23 | 2.33e+22 – 1.80e+23 | 0.91 | ok |
| radius_km | 2.63e+03 | 1.36e+03 – 2.71e+03 | 0.93 | ok |
| density_kg_m3 | 1.94e+03 | 1.71e+03 – 2.81e+03 | 0.20 | ok |
| albedo | 0.43 | 0.603 – 0.743 | 0.00 | miss |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 110 | 87.5 – 97.3 | 1.00 | miss |
| largest_basin_frac | 0.11 | 0 – 0.847 | 0.65 | ok |
| origin | native | native 100%, ring_spawned 0% | 0.99 | ok |

## Callisto — open book (likeness 0%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.08e+23 | 2.28e+22 – 2.47e+23 | 0.79 | ok |
| radius_km | 2.41e+03 | 1.32e+03 – 3.08e+03 | 0.84 | ok |
| density_kg_m3 | 1.83e+03 | 1.71e+03 – 2.81e+03 | 0.11 | ok |
| albedo | 0.22 | 0.603 – 0.744 | 0.00 | miss |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 134 | 87.1 – 97.2 | 1.00 | miss |
| largest_basin_frac | 0.79 | 0 – 0.67 | 0.97 | edge |
| origin | native | native 100% | 1.00 | ok |

## Titan — open book (likeness 8%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.34e+23 | 8.68e+21 – 1.27e+23 | 0.96 | edge |
| radius_km | 2.57e+03 | 944 – 2.28e+03 | 1.00 | miss |
| density_kg_m3 | 1.88e+03 | 2.09e+03 – 3.04e+03 | 0.00 | miss |
| albedo | 0.22 | 0.224 – 0.534 | 0.00 | miss |
| atmosphere | N2_CH4 | NONE 52%, N2_CH4 48% | 0.48 | ok |
| pressure_bar | 1.47 | 0 – 1.93 | 0.73 | ok |
| surface_temp_k | 94 | 74.6 – 95.5 | 0.77 | ok |
| largest_basin_frac | 0.083 | 0 – 0.946 | 0.40 | ok |
| origin | native | native 100%, captured 0% | 0.99 | ok |

## Enceladus — open book (likeness 20%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.08e+20 | 7.09e+19 – 3.03e+22 | 0.14 | ok |
| radius_km | 252 | 193 – 1.5e+03 | 0.21 | ok |
| density_kg_m3 | 1.61e+03 | 1.74e+03 – 2.82e+03 | 0.01 | miss |
| albedo | 0.99 | 0.545 – 0.733 | 1.00 | miss |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 75 | 65.1 – 74.2 | 0.97 | edge |
| largest_basin_frac | 0.08 | 0 – 1.31 | 0.39 | ok |

## Triton — open book (likeness 3%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 2.14e+22 | 7.85e+20 – 1.07e+22 | 1.00 | miss |
| radius_km | 1.35e+03 | 436 – 1.03e+03 | 1.00 | miss |
| density_kg_m3 | 2.06e+03 | 1.74e+03 – 2.8e+03 | 0.29 | ok |
| albedo | 0.76 | 0.61 – 0.834 | 0.68 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 38 | 32.5 – 40.2 | 0.65 | ok |
| largest_basin_frac | 0 | 0.211 – 1.18 | 0.00 | miss |
| origin | captured | impact_debris 52%, native 48%, captured 0% | 0.01 | miss |

## Mercury — closed book (likeness 4%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | SI | TE 39%, SE 36%, SI 14% | 0.14 | edge |
| mass_kg | 3.28e+23 | 4.46e+23 – 4.31e+26 | 0.03 | edge |
| radius_km | 2.44e+03 | 3.2e+03 – 5.46e+04 | 0.00 | miss |
| density_kg_m3 | 5.43e+03 | 1.18e+03 – 9.82e+03 | 0.35 | ok |
| albedo | 0.088 | 0.0779 – 0.802 | 0.09 | ok |
| atmosphere | NONE | CO2_THICK 64%, NONE 25%, H2_HE 12% | 0.25 | ok |
| pressure_bar | 0 | 0 – 96.3 | 0.12 | ok |
| surface_temp_k | 440 | 435 – 1.04e+03 | 0.23 | ok |
| largest_basin_frac | 0.32 | 0 – 0.595 | 0.91 | ok |
| rotation_h | 1.41e+03 | 14.5 – 5.32e+03 | 0.41 | ok |
| axial_tilt_deg | 0.034 | 0.144 – 180 | 0.01 | miss |
| major_moons | 0 | 0 – 3 | 0.35 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.17 | ok |
| moon_mass_ratio | 0 | 0 – 6.91e-03 | 0.17 | ok |
| massive_rings | False | False 99%, True 1% | 0.99 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Venus — closed book (likeness 17%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | TE | SE 45%, TE 36%, IG 8% | 0.36 | ok |
| mass_kg | 4.87e+24 | 1.92e+24 – 4.21e+26 | 0.20 | ok |
| radius_km | 6.05e+03 | 4.53e+03 – 3.06e+04 | 0.20 | ok |
| density_kg_m3 | 5.24e+03 | 1.8e+03 – 9.98e+03 | 0.27 | ok |
| albedo | 0.76 | 0.105 – 0.803 | 0.67 | ok |
| atmosphere | CO2_THICK | CO2_THICK 82%, H2_HE 12%, NONE 7% | 0.81 | ok |
| pressure_bar | 92 | 0 – 96.9 | 0.86 | ok |
| surface_temp_k | 737 | 321 – 776 | 0.78 | ok |
| largest_basin_frac | 0 | 0 – 0.229 | 0.42 | ok |
| rotation_h | 5.83e+03 | 14.1 – 1.47e+04 | 0.59 | ok |
| axial_tilt_deg | 177 | 0.0983 – 180 | 0.70 | ok |
| major_moons | 0 | 0 – 4 | 0.24 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.06 | ok |
| moon_mass_ratio | 0 | 0 – 0.0215 | 0.06 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Earth — closed book (likeness 0%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | TE | SE 40%, TE 36%, SI 12% | 0.35 | ok |
| mass_kg | 5.97e+24 | 1.18e+24 – 4.78e+26 | 0.26 | ok |
| radius_km | 6.37e+03 | 4.08e+03 – 3.72e+04 | 0.25 | ok |
| density_kg_m3 | 5.51e+03 | 1.37e+03 – 1.01e+04 | 0.35 | ok |
| albedo | 0.306 | 0.132 – 0.496 | 0.30 | ok |
| atmosphere | N2_O2 | CO2_THIN 42%, N2 30%, H2_HE 20% | 0.01 | miss |
| pressure_bar | 1.01 | 0 – 7.15 | 0.61 | ok |
| surface_temp_k | 288 | 240 – 341 | 0.72 | ok |
| largest_basin_frac | 0 | 0 – 0.335 | 0.41 | ok |
| rotation_h | 23.9 | 7.52 – 90.8 | 0.53 | ok |
| axial_tilt_deg | 23.4 | 2.43 – 134 | 0.40 | ok |
| major_moons | 1 | 0 – 5 | 0.69 | ok |
| largest_moon_share | 1 | 0 – 1 | 0.84 | ok |
| moon_mass_ratio | 0.0123 | 0 – 0.0167 | 0.89 | ok |
| massive_rings | False | False 98%, True 2% | 0.98 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Mars — closed book (likeness 0%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | SI | SE 26%, IG 24%, AB 22% | 0.00 | miss |
| mass_kg | 6.39e+23 | 1.23e+21 – 1.08e+27 | 0.23 | ok |
| radius_km | 3.39e+03 | 412 – 6.92e+04 | 0.23 | ok |
| density_kg_m3 | 3.93e+03 | 372 – 1.03e+04 | 0.33 | ok |
| albedo | 0.25 | 0.115 – 0.544 | 0.19 | ok |
| atmosphere | CO2_THIN | H2_HE 40%, CO2_THIN 38%, NONE 22% | 0.38 | ok |
| pressure_bar | 6.00e-03 | 0 – 8.96 | 0.30 | ok |
| surface_temp_k | 210 | 192 – 273 | 0.42 | ok |
| largest_basin_frac | 0.49 | 0 – 0.76 | 0.87 | ok |
| rotation_h | 24.6 | 4.84 – 101 | 0.70 | ok |
| axial_tilt_deg | 25.2 | 1.86 – 119 | 0.50 | ok |
| major_moons | 0 | 0 – 5 | 0.23 | ok |
| largest_moon_share | 0.88 | 0 – 1 | 0.68 | ok |
| moon_mass_ratio | 1.90e-08 | 0 – 0.0102 | 0.45 | ok |
| massive_rings | False | False 95%, True 5% | 0.95 | ok |
| retrograde_major_moon | False | False 100% | 1.00 | ok |

## Jupiter — closed book (likeness 10%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | GG | IG 42%, GG 40%, SE 12% | 0.40 | ok |
| mass_kg | 1.90e+27 | 3.44e+22 – 1.15e+28 | 0.82 | ok |
| radius_km | 6.99e+04 | 1.22e+03 – 9.12e+04 | 0.77 | ok |
| density_kg_m3 | 1.33e+03 | 221 – 1.05e+04 | 0.39 | ok |
| albedo | 0.503 | 0.26 – 0.592 | 0.80 | ok |
| atmosphere | H2_HE | H2_HE 94%, NONE 6% | 0.94 | ok |
| pressure_bar | 8.4 | 0 – 9.67 | 0.86 | ok |
| surface_temp_k | 165 | 118 – 247 | 0.81 | ok |
| rotation_h | 9.93 | 9.67 – 56.3 | 0.09 | ok |
| axial_tilt_deg | 3.13 | 2.27 – 98.4 | 0.07 | ok |
| major_moons | 4 | 0 – 5 | 0.69 | ok |
| largest_moon_share | 0.377 | 0 – 1 | 0.40 | ok |
| moon_mass_ratio | 2.07e-04 | 0 – 2.97e-04 | 0.86 | ok |
| massive_rings | False | False 82%, True 18% | 0.81 | ok |
| retrograde_major_moon | False | False 98%, True 2% | 0.98 | ok |

## Saturn — closed book (likeness 6%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | GG | GG 43%, IG 32%, SE 16% | 0.43 | ok |
| mass_kg | 5.68e+26 | 7.12e+21 – 1.78e+28 | 0.60 | ok |
| radius_km | 5.82e+04 | 733 – 8.85e+04 | 0.67 | ok |
| density_kg_m3 | 687 | 256 – 1.56e+04 | 0.20 | ok |
| albedo | 0.499 | 0.199 – 0.569 | 0.82 | ok |
| atmosphere | H2_HE | H2_HE 92%, NONE 8% | 0.92 | ok |
| pressure_bar | 3.55 | 0 – 9.31 | 0.41 | ok |
| surface_temp_k | 134 | 86.6 – 264 | 0.72 | ok |
| rotation_h | 10.7 | 9.48 – 50 | 0.12 | ok |
| axial_tilt_deg | 26.7 | 1.35 – 119 | 0.73 | ok |
| major_moons | 6 | 0 – 6 | 0.93 | ok |
| largest_moon_share | 0.957 | 0 – 1 | 0.80 | ok |
| moon_mass_ratio | 2.47e-04 | 0 – 4.70e-03 | 0.84 | ok |
| massive_rings | True | False 86%, True 14% | 0.14 | edge |
| retrograde_major_moon | False | False 92%, True 8% | 0.92 | ok |

## Uranus — closed book (likeness 8%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | IG | IG 46%, GG 38%, AB 15% | 0.47 | ok |
| mass_kg | 8.68e+25 | 1.56e+21 – 1.85e+28 | 0.30 | ok |
| radius_km | 2.54e+04 | 473 – 8.86e+04 | 0.41 | ok |
| density_kg_m3 | 1.27e+03 | 300 – 1.42e+04 | 0.27 | ok |
| albedo | 0.51 | 0.133 – 0.597 | 0.81 | ok |
| atmosphere | H2_HE | H2_HE 85%, NONE 15% | 0.85 | ok |
| pressure_bar | 8.58 | 0 – 9.17 | 0.91 | ok |
| surface_temp_k | 76 | 59.7 – 261 | 0.30 | ok |
| rotation_h | 17.2 | 10 – 33.1 | 0.72 | ok |
| axial_tilt_deg | 97.8 | 1.64 – 89.2 | 0.97 | edge |
| major_moons | 5 | 0 – 9 | 0.64 | ok |
| largest_moon_share | 0.375 | 0 – 0.976 | 0.58 | ok |
| moon_mass_ratio | 1.04e-04 | 0 – 2.51e-04 | 0.57 | ok |
| massive_rings | False | False 84%, True 16% | 0.84 | ok |
| retrograde_major_moon | False | False 72%, True 28% | 0.72 | ok |

## Neptune — closed book (likeness 4%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | IG | AB 50%, IG 28%, GG 18% | 0.28 | ok |
| mass_kg | 1.02e+26 | 9.29e+20 – 8.17e+27 | 0.65 | ok |
| radius_km | 2.46e+04 | 373 – 8.32e+04 | 0.67 | ok |
| density_kg_m3 | 1.64e+03 | 316 – 1.3e+04 | 0.21 | ok |
| albedo | 0.41 | 0.114 – 0.803 | 0.55 | ok |
| atmosphere | H2_HE | NONE 50%, H2_HE 46%, N2_CH4 4% | 0.46 | ok |
| pressure_bar | 9.24 | 0 – 9.24 | 0.95 | ok |
| surface_temp_k | 72 | 34.3 – 192 | 0.70 | ok |
| rotation_h | 16.1 | 6.2 – 68.3 | 0.48 | ok |
| axial_tilt_deg | 28.3 | 0.819 – 92.9 | 0.77 | ok |
| major_moons | 2 | 0 – 9 | 0.56 | ok |
| largest_moon_share | 0.995 | 0 – 0.983 | 0.96 | edge |
| moon_mass_ratio | 2.09e-04 | 0 – 2.36e-04 | 0.93 | ok |
| massive_rings | False | False 92%, True 8% | 0.92 | ok |
| retrograde_major_moon | True | False 82%, True 18% | 0.18 | edge |

## Luna — closed book (likeness 32%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | R | R 84%, O 9%, M 5% | 0.84 | ok |
| mass_kg | 7.34e+22 | 9.09e+15 – 1.29e+23 | 0.79 | ok |
| radius_km | 1.74e+03 | 8.14 – 2.05e+03 | 0.81 | ok |
| density_kg_m3 | 3.34e+03 | 2.55e+03 – 6.05e+03 | 0.17 | ok |
| albedo | 0.12 | 0.0808 – 0.45 | 0.63 | ok |
| atmosphere | NONE | NONE 100%, N2_CH4 0% | 0.99 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 250 | 240 – 273 | 0.10 | ok |
| largest_basin_frac | 0.72 | 0.267 – 1.43 | 0.59 | ok |
| origin | impact_debris | impact_debris 45%, disruption_debris 31%, unknown 24% | 0.45 | ok |

## Io — closed book (likeness 22%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | R | R 50%, I 38%, O 10% | 0.50 | ok |
| mass_kg | 8.93e+22 | 1.27e+21 – 1.52e+23 | 0.77 | ok |
| radius_km | 1.82e+03 | 492 – 2.44e+03 | 0.68 | ok |
| density_kg_m3 | 3.53e+03 | 1.92e+03 – 4.15e+03 | 0.61 | ok |
| albedo | 0.63 | 0.0999 – 0.697 | 0.69 | ok |
| atmosphere | NONE | NONE 96%, N2_CH4 4%, N2 0% | 0.95 | ok |
| pressure_bar | 0 | 0 – 0 | 0.48 | ok |
| surface_temp_k | 110 | 90.7 – 120 | 0.76 | ok |
| largest_basin_frac | 0 | 0 – 1.27 | 0.37 | ok |
| origin | native | native 92%, ring_spawned 8% | 0.92 | ok |

## Europa — closed book (likeness 20%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 48%, I 43%, O 8% | 0.43 | ok |
| mass_kg | 4.80e+22 | 4.79e+20 – 1.45e+23 | 0.48 | ok |
| radius_km | 1.56e+03 | 342 – 2.27e+03 | 0.47 | ok |
| density_kg_m3 | 3.01e+03 | 1.85e+03 – 4.16e+03 | 0.49 | ok |
| albedo | 0.67 | 0.0883 – 0.724 | 0.80 | ok |
| atmosphere | NONE | NONE 98%, N2_CH4 2% | 0.97 | ok |
| pressure_bar | 0 | 0 – 0 | 0.49 | ok |
| surface_temp_k | 102 | 88.6 – 120 | 0.45 | ok |
| largest_basin_frac | 0 | 0 – 1.42 | 0.20 | ok |
| origin | native | native 86%, ring_spawned 14% | 0.85 | ok |

## Ganymede — closed book (likeness 4%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 47%, I 42%, O 10% | 0.42 | ok |
| mass_kg | 1.48e+23 | 1.72e+22 – 1.81e+23 | 0.92 | ok |
| radius_km | 2.63e+03 | 1.09e+03 – 2.61e+03 | 0.96 | edge |
| density_kg_m3 | 1.94e+03 | 1.91e+03 – 4.14e+03 | 0.06 | ok |
| albedo | 0.43 | 0.0902 – 0.731 | 0.54 | ok |
| atmosphere | NONE | NONE 96%, N2_CH4 4% | 0.96 | ok |
| pressure_bar | 0 | 0 – 0 | 0.48 | ok |
| surface_temp_k | 110 | 88.1 – 120 | 0.47 | ok |
| largest_basin_frac | 0.11 | 0 – 1.39 | 0.26 | ok |
| origin | native | native 96%, ring_spawned 4% | 0.96 | ok |

## Callisto — closed book (likeness 0%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 48%, I 40%, O 9% | 0.40 | ok |
| mass_kg | 1.08e+23 | 2.18e+22 – 2.94e+23 | 0.73 | ok |
| radius_km | 2.41e+03 | 1.17e+03 – 2.9e+03 | 0.89 | ok |
| density_kg_m3 | 1.83e+03 | 1.77e+03 – 4.21e+03 | 0.07 | ok |
| albedo | 0.22 | 0.0846 – 0.726 | 0.52 | ok |
| atmosphere | NONE | NONE 96%, N2_CH4 4% | 0.96 | ok |
| pressure_bar | 0 | 0 – 0 | 0.48 | ok |
| surface_temp_k | 134 | 88.6 – 120 | 1.00 | miss |
| largest_basin_frac | 0.79 | 0 – 1.29 | 0.73 | ok |
| origin | native | native 100% | 1.00 | ok |

## Titan — closed book (likeness 2%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | O | R 55%, I 34%, O 10% | 0.10 | edge |
| mass_kg | 1.34e+23 | 9.36e+21 – 1.40e+23 | 0.94 | ok |
| radius_km | 2.57e+03 | 938 – 2.28e+03 | 0.99 | miss |
| density_kg_m3 | 1.88e+03 | 1.96e+03 – 4.16e+03 | 0.04 | edge |
| albedo | 0.22 | 0.09 – 0.727 | 0.55 | ok |
| atmosphere | N2_CH4 | NONE 96%, N2_CH4 4% | 0.04 | miss |
| pressure_bar | 1.47 | 0 – 0 | 0.97 | edge |
| surface_temp_k | 94 | 65.5 – 88.7 | 0.98 | edge |
| largest_basin_frac | 0.083 | 0 – 1.1 | 0.24 | ok |
| origin | native | native 100% | 1.00 | ok |

## Enceladus — closed book (likeness 10%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 50%, I 42%, O 7% | 0.41 | ok |
| mass_kg | 1.08e+20 | 8.14e+19 – 3.57e+22 | 0.10 | ok |
| radius_km | 252 | 188 – 1.4e+03 | 0.21 | ok |
| density_kg_m3 | 1.61e+03 | 1.85e+03 – 4.2e+03 | 0.01 | miss |
| albedo | 0.99 | 0.0866 – 0.718 | 1.00 | miss |
| atmosphere | NONE | NONE 98%, N2_CH4 2% | 0.98 | ok |
| pressure_bar | 0 | 0 – 0 | 0.49 | ok |
| surface_temp_k | 75 | 65.9 – 88.3 | 0.48 | ok |
| largest_basin_frac | 0.08 | 0 – 1.49 | 0.27 | ok |

## Triton — closed book (likeness 0%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 64%, I 26%, O 6% | 0.26 | ok |
| mass_kg | 2.14e+22 | 7.08e+20 – 1.02e+22 | 1.00 | miss |
| radius_km | 1.35e+03 | 367 – 950 | 1.00 | miss |
| density_kg_m3 | 2.06e+03 | 1.97e+03 – 4.16e+03 | 0.07 | ok |
| albedo | 0.76 | 0.0869 – 0.817 | 0.87 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 38 | 33.4 – 49.7 | 0.20 | ok |
| largest_basin_frac | 0 | 0.168 – 1.28 | 0.01 | edge |
| origin | captured | native 51%, impact_debris 46%, captured 4% | 0.04 | miss |
