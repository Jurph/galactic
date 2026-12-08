# Real-planet exam

`python -m galactic.real_exam` validates the generated catalog body for every planet in
`data/real-planets.csv`. The committed extract has no uncertainty columns, so measured values
are required to propagate exactly; missing values must be generated and marked estimated.

**PASS: 6,455 planets around 4,848 stars; 0 failures.**

| Check | Count |
|---|---:|
| Planets | 6,455 |
| Measured masses propagated | 6,424 |
| Minimum masses corrected isotropically | 891 |
| Minimum-mass planets changing generated type | 10 (1.12%) |
| Measured radii propagated | 6,406 |
| Measured semi-major axes propagated | 5,958 |
| Measured periods propagated | 6,100 |
| Measured eccentricities propagated | 5,390 |

For `Msini` rows the deterministic isotropic inclination draw raises mass by 1–5× (the
`sin i >= 0.2` cap); these bodies are marked estimated. All other supplied mass, radius and
orbit values remain catalog values. The exam disables predicted moons because they do not
affect catalog-value propagation.
