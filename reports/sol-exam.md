# Sol exam (200 draws per body)

Likeness = share of from-scratch draws a teacher would accept as the body (type on closed book, mass ×2, radius ×1.25, same atmosphere type, surface temperature ±15%).

| Body | Open book | Closed book | Misses (open book) |
|---|---|---|---|
| Mercury | 18% | 4% | — |
| Venus | 45% | 17% | — |
| Earth | 3% | 0% | atmosphere |
| Mars | 12% | 0% | — |
| Jupiter | 14% | 8% | — |
| Saturn | 12% | 6% | — |
| Uranus | 20% | 7% | — |
| Neptune | 17% | 5% | — |
| Luna | 42% | 40% | surface_temp_k |
| Io | 40% | 22% | — |
| Europa | 44% | 14% | surface_temp_k |
| Ganymede | 13% | 5% | albedo, surface_temp_k |
| Callisto | 0% | 0% | albedo, surface_temp_k |
| Titan | 10% | 2% | radius_km, density_kg_m3, albedo |
| Enceladus | 21% | 8% | albedo |
| Triton | 7% | 2% | — |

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
| largest_basin_frac | 0.32 | 0 – 1.12 | 0.52 | ok |
| rotation_h | 1.41e+03 | 724 – 6.04e+03 | 0.35 | ok |
| axial_tilt_deg | 0.034 | 0.105 – 180 | 0.01 | edge |
| major_moons | 0 | 0 – 1 | 0.45 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.34 | ok |
| moon_mass_ratio | 0 | 0 – 5.68e-03 | 0.34 | ok |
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
| largest_basin_frac | 0 | 0 – 0.218 | 0.37 | ok |
| rotation_h | 5.83e+03 | 1.77e+03 – 1.46e+04 | 0.54 | ok |
| axial_tilt_deg | 177 | 0.125 – 180 | 0.75 | ok |
| major_moons | 0 | 0 – 1 | 0.38 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.28 | ok |
| moon_mass_ratio | 0 | 0 – 0.0152 | 0.28 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 99%, True 1% | 0.99 | ok |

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
| largest_basin_frac | 0 | 0 – 0.184 | 0.41 | ok |
| rotation_h | 23.9 | 7.94 – 110 | 0.48 | ok |
| axial_tilt_deg | 23.4 | 3.62 – 143 | 0.33 | ok |
| major_moons | 1 | 0 – 1 | 0.83 | ok |
| largest_moon_share | 1 | 0 – 1 | 0.85 | ok |
| moon_mass_ratio | 0.0123 | 0 – 0.0176 | 0.94 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 100%, True 0% | 0.99 | ok |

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
| largest_basin_frac | 0.49 | 0 – 1.12 | 0.79 | ok |
| rotation_h | 24.6 | 5.32 – 109 | 0.51 | ok |
| axial_tilt_deg | 25.2 | 1.73 – 127 | 0.47 | ok |
| major_moons | 0 | 0 – 1 | 0.33 | ok |
| largest_moon_share | 0.88 | 0 – 1 | 0.60 | ok |
| moon_mass_ratio | 1.90e-08 | 0 – 0.0162 | 0.52 | ok |
| massive_rings | False | False 100% | 1.00 | ok |
| retrograde_major_moon | False | False 99%, True 1% | 0.99 | ok |

## Jupiter — open book (likeness 14%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.90e+27 | 4.19e+26 – 2.27e+28 | 0.39 | ok |
| radius_km | 6.99e+04 | 5.22e+04 – 9.33e+04 | 0.41 | ok |
| density_kg_m3 | 1.33e+03 | 190 – 1.94e+04 | 0.39 | ok |
| albedo | 0.503 | 0.309 – 0.503 | 0.94 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 8.4 | 0.709 – 9.62 | 0.81 | ok |
| surface_temp_k | 165 | 145 – 297 | 0.46 | ok |
| rotation_h | 9.93 | 9.4 – 17.7 | 0.10 | ok |
| axial_tilt_deg | 3.13 | 1.26 – 30.7 | 0.17 | ok |
| major_moons | 4 | 2 – 6 | 0.49 | ok |
| largest_moon_share | 0.377 | 0.237 – 0.993 | 0.52 | ok |
| moon_mass_ratio | 2.07e-04 | 5.48e-05 – 2.65e-04 | 0.81 | ok |
| massive_rings | False | False 72%, True 28% | 0.72 | ok |
| retrograde_major_moon | False | False 98%, True 2% | 0.98 | ok |

## Saturn — open book (likeness 12%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 5.68e+26 | 4.07e+26 – 2.53e+28 | 0.12 | ok |
| radius_km | 5.82e+04 | 5.36e+04 – 9.37e+04 | 0.12 | ok |
| density_kg_m3 | 687 | 214 – 2.26e+04 | 0.29 | ok |
| albedo | 0.499 | 0.312 – 0.502 | 0.95 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 3.55 | 0.912 – 9.27 | 0.32 | ok |
| surface_temp_k | 134 | 111 – 308 | 0.36 | ok |
| rotation_h | 10.7 | 9.34 – 17.4 | 0.23 | ok |
| axial_tilt_deg | 26.7 | 1.93 – 36 | 0.89 | ok |
| major_moons | 6 | 3 – 6 | 0.96 | edge |
| largest_moon_share | 0.957 | 0.24 – 0.993 | 0.72 | ok |
| moon_mass_ratio | 2.47e-04 | 5.58e-05 – 2.64e-04 | 0.92 | ok |
| massive_rings | True | False 66%, True 34% | 0.34 | ok |
| retrograde_major_moon | False | False 97%, True 3% | 0.97 | ok |

## Uranus — open book (likeness 20%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 8.68e+25 | 3.40e+25 – 6.35e+26 | 0.30 | ok |
| radius_km | 2.54e+04 | 1.73e+04 – 3.73e+04 | 0.45 | ok |
| density_kg_m3 | 1.27e+03 | 265 – 1.26e+04 | 0.36 | ok |
| albedo | 0.51 | 0.349 – 0.604 | 0.69 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 8.58 | 0.668 – 9.41 | 0.91 | ok |
| surface_temp_k | 76 | 70.9 – 111 | 0.26 | ok |
| rotation_h | 17.2 | 13.4 – 19.7 | 0.55 | ok |
| axial_tilt_deg | 97.8 | 3.48 – 113 | 0.92 | ok |
| major_moons | 5 | 1 – 6 | 0.83 | ok |
| largest_moon_share | 0.375 | 0.264 – 0.997 | 0.42 | ok |
| moon_mass_ratio | 1.04e-04 | 3.57e-05 – 2.92e-04 | 0.57 | ok |
| massive_rings | False | False 95%, True 5% | 0.95 | ok |
| retrograde_major_moon | False | False 86%, True 14% | 0.85 | ok |

## Neptune — open book (likeness 17%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.02e+26 | 3.79e+25 – 6.15e+26 | 0.36 | ok |
| radius_km | 2.46e+04 | 1.78e+04 – 3.67e+04 | 0.33 | ok |
| density_kg_m3 | 1.64e+03 | 288 – 1.41e+04 | 0.45 | ok |
| albedo | 0.41 | 0.383 – 0.612 | 0.15 | ok |
| atmosphere | H2_HE | H2_HE 100% | 1.00 | ok |
| pressure_bar | 9.24 | 0.706 – 9.71 | 0.91 | ok |
| surface_temp_k | 72 | 58.2 – 110 | 0.57 | ok |
| rotation_h | 16.1 | 13.6 – 19.8 | 0.42 | ok |
| axial_tilt_deg | 28.3 | 2.76 – 110 | 0.59 | ok |
| major_moons | 2 | 1 – 6 | 0.12 | ok |
| largest_moon_share | 0.995 | 0.26 – 0.997 | 0.95 | ok |
| moon_mass_ratio | 2.09e-04 | 3.59e-05 – 2.91e-04 | 0.81 | ok |
| massive_rings | False | False 90%, True 10% | 0.91 | ok |
| retrograde_major_moon | True | False 84%, True 16% | 0.17 | edge |

## Luna — open book (likeness 42%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 7.34e+22 | 2.22e+16 – 1.20e+23 | 0.73 | ok |
| radius_km | 1.74e+03 | 11.6 – 2.02e+03 | 0.79 | ok |
| density_kg_m3 | 3.34e+03 | 3.32e+03 – 4.24e+03 | 0.07 | ok |
| albedo | 0.12 | 0.0836 – 0.141 | 0.69 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 250 | 268 – 273 | 0.00 | miss |
| largest_basin_frac | 0.72 | 0.306 – 1.37 | 0.60 | ok |
| origin | impact_debris | unknown 42%, impact_debris 31%, disruption_debris 23% | 0.31 | ok |

## Io — open book (likeness 40%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 8.93e+22 | 1.09e+21 – 1.55e+23 | 0.78 | ok |
| radius_km | 1.82e+03 | 409 – 2.12e+03 | 0.81 | ok |
| density_kg_m3 | 3.53e+03 | 3.29e+03 – 4.23e+03 | 0.28 | ok |
| albedo | 0.63 | 0.0909 – 0.683 | 0.81 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 110 | 91.8 – 119 | 0.56 | ok |
| largest_basin_frac | 0 | 0 – 1.21 | 0.24 | ok |
| origin | native | native 92%, ring_spawned 8% | 0.93 | ok |

## Europa — open book (likeness 44%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 4.80e+22 | 9.02e+20 – 1.56e+23 | 0.45 | ok |
| radius_km | 1.56e+03 | 467 – 2.57e+03 | 0.24 | ok |
| density_kg_m3 | 3.01e+03 | 1.72e+03 – 2.85e+03 | 0.99 | edge |
| albedo | 0.67 | 0.598 – 0.737 | 0.56 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 102 | 87.6 – 97.3 | 1.00 | miss |
| largest_basin_frac | 0 | 0 – 0.95 | 0.43 | ok |
| origin | native | native 91%, ring_spawned 9% | 0.91 | ok |

## Ganymede — open book (likeness 13%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.48e+23 | 2.22e+22 – 2.16e+23 | 0.84 | ok |
| radius_km | 2.63e+03 | 1.34e+03 – 2.82e+03 | 0.90 | ok |
| density_kg_m3 | 1.94e+03 | 1.71e+03 – 2.81e+03 | 0.15 | ok |
| albedo | 0.43 | 0.601 – 0.735 | 0.00 | miss |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 110 | 87.7 – 97.2 | 1.00 | miss |
| largest_basin_frac | 0.11 | 0 – 0.752 | 0.73 | ok |
| origin | native | native 98%, ring_spawned 2% | 0.98 | ok |

## Callisto — open book (likeness 0%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.08e+23 | 2.30e+22 – 2.30e+23 | 0.75 | ok |
| radius_km | 2.41e+03 | 1.34e+03 – 2.89e+03 | 0.84 | ok |
| density_kg_m3 | 1.83e+03 | 1.78e+03 – 2.89e+03 | 0.08 | ok |
| albedo | 0.22 | 0.602 – 0.733 | 0.00 | miss |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 134 | 87.9 – 97 | 1.00 | miss |
| largest_basin_frac | 0.79 | 0 – 0.661 | 0.97 | edge |
| origin | native | native 100% | 1.00 | ok |

## Titan — open book (likeness 10%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.34e+23 | 9.78e+21 – 1.41e+23 | 0.94 | ok |
| radius_km | 2.57e+03 | 959 – 2.42e+03 | 1.00 | miss |
| density_kg_m3 | 1.88e+03 | 2.06e+03 – 3.05e+03 | 0.00 | miss |
| albedo | 0.22 | 0.225 – 0.559 | 0.00 | miss |
| atmosphere | N2_CH4 | NONE 55%, N2_CH4 46% | 0.46 | ok |
| pressure_bar | 1.47 | 0 – 1.87 | 0.80 | ok |
| surface_temp_k | 94 | 73.6 – 95.3 | 0.86 | ok |
| largest_basin_frac | 0.083 | 0 – 0.833 | 0.33 | ok |
| origin | native | native 100% | 1.00 | ok |

## Enceladus — open book (likeness 21%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 1.08e+20 | 6.91e+19 – 3.83e+22 | 0.12 | ok |
| radius_km | 252 | 195 – 1.65e+03 | 0.17 | ok |
| density_kg_m3 | 1.61e+03 | 1.72e+03 – 2.84e+03 | 0.01 | edge |
| albedo | 0.99 | 0.548 – 0.724 | 1.00 | miss |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 75 | 65.6 – 74.6 | 0.97 | edge |
| largest_basin_frac | 0.08 | 0 – 1.48 | 0.47 | ok |

## Triton — open book (likeness 7%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| mass_kg | 2.14e+22 | 7.85e+20 – 1.63e+22 | 0.97 | edge |
| radius_km | 1.35e+03 | 424 – 1.17e+03 | 0.98 | edge |
| density_kg_m3 | 2.06e+03 | 1.73e+03 – 2.88e+03 | 0.28 | ok |
| albedo | 0.76 | 0.612 – 0.842 | 0.62 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 38 | 32.1 – 40.2 | 0.66 | ok |
| largest_basin_frac | 0 | 0 – 1.14 | 0.03 | edge |
| origin | captured | impact_debris 47%, native 41%, captured 12% | 0.12 | edge |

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
| largest_basin_frac | 0.32 | 0 – 0.571 | 0.92 | ok |
| rotation_h | 1.41e+03 | 14.5 – 5.32e+03 | 0.41 | ok |
| axial_tilt_deg | 0.034 | 0.144 – 180 | 0.01 | miss |
| major_moons | 0 | 0 – 2 | 0.39 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.31 | ok |
| moon_mass_ratio | 0 | 0 – 4.79e-03 | 0.31 | ok |
| massive_rings | False | False 98%, True 2% | 0.98 | ok |
| retrograde_major_moon | False | False 100%, True 0% | 0.99 | ok |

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
| largest_basin_frac | 0 | 0 – 0.255 | 0.43 | ok |
| rotation_h | 5.83e+03 | 14.1 – 1.47e+04 | 0.59 | ok |
| axial_tilt_deg | 177 | 0.0983 – 180 | 0.70 | ok |
| major_moons | 0 | 0 – 4 | 0.30 | ok |
| largest_moon_share | 0 | 0 – 1 | 0.24 | ok |
| moon_mass_ratio | 0 | 0 – 0.0166 | 0.24 | ok |
| massive_rings | False | False 99%, True 1% | 0.99 | ok |
| retrograde_major_moon | False | False 100%, True 0% | 0.99 | ok |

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
| surface_temp_k | 288 | 240 – 336 | 0.72 | ok |
| largest_basin_frac | 0 | 0 – 0.334 | 0.42 | ok |
| rotation_h | 23.9 | 7.52 – 90.8 | 0.53 | ok |
| axial_tilt_deg | 23.4 | 2.5 – 148 | 0.39 | ok |
| major_moons | 1 | 0 – 4 | 0.72 | ok |
| largest_moon_share | 1 | 0 – 1 | 0.86 | ok |
| moon_mass_ratio | 0.0123 | 0 – 0.0161 | 0.94 | ok |
| massive_rings | False | False 98%, True 2% | 0.98 | ok |
| retrograde_major_moon | False | False 98%, True 2% | 0.98 | ok |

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
| surface_temp_k | 210 | 192 – 274 | 0.42 | ok |
| largest_basin_frac | 0.49 | 0 – 0.916 | 0.87 | ok |
| rotation_h | 24.6 | 4.84 – 101 | 0.70 | ok |
| axial_tilt_deg | 25.2 | 1.86 – 120 | 0.52 | ok |
| major_moons | 0 | 0 – 5 | 0.24 | ok |
| largest_moon_share | 0.88 | 0 – 1 | 0.69 | ok |
| moon_mass_ratio | 1.90e-08 | 0 – 0.012 | 0.35 | ok |
| massive_rings | False | False 96%, True 4% | 0.96 | ok |
| retrograde_major_moon | False | False 98%, True 2% | 0.98 | ok |

## Jupiter — closed book (likeness 8%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | GG | IG 42%, GG 40%, SE 12% | 0.40 | ok |
| mass_kg | 1.90e+27 | 3.44e+22 – 1.15e+28 | 0.82 | ok |
| radius_km | 6.99e+04 | 1.22e+03 – 9.12e+04 | 0.77 | ok |
| density_kg_m3 | 1.33e+03 | 221 – 1.05e+04 | 0.39 | ok |
| albedo | 0.503 | 0.26 – 0.592 | 0.80 | ok |
| atmosphere | H2_HE | H2_HE 94%, NONE 6% | 0.94 | ok |
| pressure_bar | 8.4 | 0 – 9.67 | 0.86 | ok |
| surface_temp_k | 165 | 118 – 261 | 0.83 | ok |
| rotation_h | 9.93 | 9.67 – 56.3 | 0.09 | ok |
| axial_tilt_deg | 3.13 | 2.67 – 93.1 | 0.07 | ok |
| major_moons | 4 | 0 – 5 | 0.63 | ok |
| largest_moon_share | 0.377 | 0 – 1 | 0.46 | ok |
| moon_mass_ratio | 2.07e-04 | 0 – 4.37e-03 | 0.80 | ok |
| massive_rings | False | False 84%, True 16% | 0.83 | ok |
| retrograde_major_moon | False | False 95%, True 5% | 0.95 | ok |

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
| surface_temp_k | 134 | 86.6 – 265 | 0.70 | ok |
| rotation_h | 10.7 | 9.48 – 50 | 0.12 | ok |
| axial_tilt_deg | 26.7 | 1.29 – 114 | 0.74 | ok |
| major_moons | 6 | 0 – 5 | 0.97 | edge |
| largest_moon_share | 0.957 | 0 – 1 | 0.78 | ok |
| moon_mass_ratio | 2.47e-04 | 0 – 5.03e-03 | 0.81 | ok |
| massive_rings | True | False 84%, True 16% | 0.17 | edge |
| retrograde_major_moon | False | False 94%, True 6% | 0.94 | ok |

## Uranus — closed book (likeness 7%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | IG | IG 46%, GG 38%, AB 15% | 0.47 | ok |
| mass_kg | 8.68e+25 | 1.56e+21 – 1.85e+28 | 0.30 | ok |
| radius_km | 2.54e+04 | 473 – 8.86e+04 | 0.41 | ok |
| density_kg_m3 | 1.27e+03 | 300 – 1.42e+04 | 0.27 | ok |
| albedo | 0.51 | 0.133 – 0.597 | 0.81 | ok |
| atmosphere | H2_HE | H2_HE 85%, NONE 15% | 0.85 | ok |
| pressure_bar | 8.58 | 0 – 9.17 | 0.91 | ok |
| surface_temp_k | 76 | 59.7 – 274 | 0.29 | ok |
| rotation_h | 17.2 | 10 – 33.1 | 0.72 | ok |
| axial_tilt_deg | 97.8 | 2.15 – 95.2 | 0.95 | edge |
| major_moons | 5 | 0 – 6 | 0.83 | ok |
| largest_moon_share | 0.375 | 0 – 0.994 | 0.50 | ok |
| moon_mass_ratio | 1.04e-04 | 0 – 3.04e-04 | 0.47 | ok |
| massive_rings | False | False 85%, True 15% | 0.85 | ok |
| retrograde_major_moon | False | False 93%, True 7% | 0.93 | ok |

## Neptune — closed book (likeness 5%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | IG | AB 50%, IG 28%, GG 18% | 0.28 | ok |
| mass_kg | 1.02e+26 | 9.29e+20 – 8.17e+27 | 0.65 | ok |
| radius_km | 2.46e+04 | 373 – 8.32e+04 | 0.67 | ok |
| density_kg_m3 | 1.64e+03 | 316 – 1.3e+04 | 0.21 | ok |
| albedo | 0.41 | 0.114 – 0.803 | 0.55 | ok |
| atmosphere | H2_HE | NONE 50%, H2_HE 46%, N2_CH4 4% | 0.46 | ok |
| pressure_bar | 9.24 | 0 – 9.24 | 0.95 | ok |
| surface_temp_k | 72 | 34.3 – 208 | 0.71 | ok |
| rotation_h | 16.1 | 6.2 – 68.3 | 0.48 | ok |
| axial_tilt_deg | 28.3 | 0.819 – 91.9 | 0.78 | ok |
| major_moons | 2 | 0 – 6 | 0.58 | ok |
| largest_moon_share | 0.995 | 0 – 1 | 0.86 | ok |
| moon_mass_ratio | 2.09e-04 | 0 – 1.57e-03 | 0.88 | ok |
| massive_rings | False | False 92%, True 8% | 0.93 | ok |
| retrograde_major_moon | True | False 94%, True 6% | 0.06 | edge |

## Luna — closed book (likeness 40%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | R | R 87%, O 7%, M 3% | 0.87 | ok |
| mass_kg | 7.34e+22 | 2.32e+16 – 1.13e+23 | 0.73 | ok |
| radius_km | 1.74e+03 | 12.6 – 1.98e+03 | 0.78 | ok |
| density_kg_m3 | 3.34e+03 | 2.61e+03 – 4.24e+03 | 0.14 | ok |
| albedo | 0.12 | 0.0823 – 0.491 | 0.70 | ok |
| atmosphere | NONE | NONE 100% | 1.00 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 250 | 236 – 273 | 0.10 | ok |
| largest_basin_frac | 0.72 | 0.275 – 1.34 | 0.56 | ok |
| origin | impact_debris | unknown 46%, impact_debris 27%, disruption_debris 24% | 0.27 | ok |

## Io — closed book (likeness 22%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | R | R 50%, I 38%, O 9% | 0.51 | ok |
| mass_kg | 8.93e+22 | 5.12e+20 – 1.55e+23 | 0.72 | ok |
| radius_km | 1.82e+03 | 348 – 2.45e+03 | 0.61 | ok |
| density_kg_m3 | 3.53e+03 | 1.78e+03 – 4.1e+03 | 0.58 | ok |
| albedo | 0.63 | 0.0958 – 0.693 | 0.70 | ok |
| atmosphere | NONE | NONE 98%, N2_CH4 2%, N2 0% | 0.98 | ok |
| pressure_bar | 0 | 0 – 0 | 0.49 | ok |
| surface_temp_k | 110 | 91.1 – 119 | 0.79 | ok |
| largest_basin_frac | 0 | 0 – 1.17 | 0.34 | ok |
| origin | native | native 90%, ring_spawned 10% | 0.90 | ok |

## Europa — closed book (likeness 14%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 57%, I 38%, O 4% | 0.38 | ok |
| mass_kg | 4.80e+22 | 4.41e+20 – 1.40e+23 | 0.42 | ok |
| radius_km | 1.56e+03 | 327 – 2.41e+03 | 0.48 | ok |
| density_kg_m3 | 3.01e+03 | 1.84e+03 – 4.21e+03 | 0.41 | ok |
| albedo | 0.67 | 0.0867 – 0.727 | 0.81 | ok |
| atmosphere | NONE | NONE 96%, N2_CH4 4%, N2 1% | 0.95 | ok |
| pressure_bar | 0 | 0 – 0 | 0.48 | ok |
| surface_temp_k | 102 | 88.4 – 120 | 0.39 | ok |
| largest_basin_frac | 0 | 0 – 1.44 | 0.17 | ok |
| origin | native | native 88%, ring_spawned 12% | 0.88 | ok |

## Ganymede — closed book (likeness 5%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 48%, I 38%, O 11% | 0.39 | ok |
| mass_kg | 1.48e+23 | 2.24e+22 – 2.26e+23 | 0.86 | ok |
| radius_km | 2.63e+03 | 1.13e+03 – 2.64e+03 | 0.95 | ok |
| density_kg_m3 | 1.94e+03 | 1.93e+03 – 4.22e+03 | 0.06 | ok |
| albedo | 0.43 | 0.0876 – 0.723 | 0.58 | ok |
| atmosphere | NONE | NONE 92%, N2_CH4 8% | 0.93 | ok |
| pressure_bar | 0 | 0 – 1.41 | 0.46 | ok |
| surface_temp_k | 110 | 88.9 – 126 | 0.42 | ok |
| largest_basin_frac | 0.11 | 0 – 1.35 | 0.31 | ok |
| origin | native | native 100% | 1.00 | ok |

## Callisto — closed book (likeness 0%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | I 48%, R 41%, O 10% | 0.48 | ok |
| mass_kg | 1.08e+23 | 2.30e+22 – 2.54e+23 | 0.73 | ok |
| radius_km | 2.41e+03 | 1.21e+03 – 2.7e+03 | 0.88 | ok |
| density_kg_m3 | 1.83e+03 | 1.84e+03 – 4.19e+03 | 0.05 | ok |
| albedo | 0.22 | 0.0874 – 0.718 | 0.41 | ok |
| atmosphere | NONE | NONE 95%, N2_CH4 5% | 0.95 | ok |
| pressure_bar | 0 | 0 – 1.03 | 0.47 | ok |
| surface_temp_k | 134 | 89.3 – 124 | 1.00 | miss |
| largest_basin_frac | 0.79 | 0 – 1.09 | 0.88 | ok |
| origin | native | native 100% | 1.00 | ok |

## Titan — closed book (likeness 2%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | O | I 46%, R 40%, O 11% | 0.11 | edge |
| mass_kg | 1.34e+23 | 9.11e+21 – 1.37e+23 | 0.94 | ok |
| radius_km | 2.57e+03 | 894 – 2.36e+03 | 0.99 | miss |
| density_kg_m3 | 1.88e+03 | 1.88e+03 – 4.12e+03 | 0.06 | ok |
| albedo | 0.22 | 0.0876 – 0.724 | 0.42 | ok |
| atmosphere | N2_CH4 | NONE 93%, N2_CH4 6%, N2 1% | 0.06 | edge |
| pressure_bar | 1.47 | 0 – 1.42 | 0.97 | edge |
| surface_temp_k | 94 | 65.5 – 92.6 | 0.99 | miss |
| largest_basin_frac | 0.083 | 0 – 0.978 | 0.28 | ok |
| origin | native | native 100%, captured 0% | 0.99 | ok |

## Enceladus — closed book (likeness 8%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 50%, I 38%, O 9% | 0.38 | ok |
| mass_kg | 1.08e+20 | 7.64e+19 – 3.42e+22 | 0.13 | ok |
| radius_km | 252 | 186 – 1.41e+03 | 0.26 | ok |
| density_kg_m3 | 1.61e+03 | 1.86e+03 – 4.12e+03 | 0.01 | miss |
| albedo | 0.99 | 0.0896 – 0.718 | 1.00 | miss |
| atmosphere | NONE | NONE 100%, N2_CH4 0% | 0.99 | ok |
| pressure_bar | 0 | 0 – 0 | 0.50 | ok |
| surface_temp_k | 75 | 65.9 – 88.2 | 0.46 | ok |
| largest_basin_frac | 0.08 | 0 – 1.45 | 0.25 | ok |

## Triton — closed book (likeness 2%)

| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |
|---|---|---|---|---|
| type | I | R 53%, I 29%, O 16% | 0.29 | ok |
| mass_kg | 2.14e+22 | 8.79e+20 – 1.48e+22 | 0.99 | edge |
| radius_km | 1.35e+03 | 405 – 1.05e+03 | 0.99 | edge |
| density_kg_m3 | 2.06e+03 | 1.84e+03 – 4.19e+03 | 0.08 | ok |
| albedo | 0.76 | 0.0866 – 0.831 | 0.86 | ok |
| atmosphere | NONE | NONE 98%, N2_CH4 2% | 0.97 | ok |
| pressure_bar | 0 | 0 – 0 | 0.49 | ok |
| surface_temp_k | 38 | 32.8 – 49.7 | 0.25 | ok |
| largest_basin_frac | 0 | 0.085 – 1.28 | 0.02 | edge |
| origin | captured | native 47%, impact_debris 44%, captured 8% | 0.09 | edge |
