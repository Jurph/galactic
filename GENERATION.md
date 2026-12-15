# How galactic generates a star system

This document walks the generator in execution order, from a star's position in the galaxy to the last
crater on its outermost moon. Every step names the function that performs it, gives the formula and
constants as the code uses them, and cites the numbered [bibliography](bibliography.md) as `[n]`. Where a
value, distribution or mechanism has no source yet, the step carries `[TODO - find source for …]`, listed
as open questions in [SCIENCE-TODO.md](SCIENCE-TODO.md); where a
value is a deliberate tuning knob, it says "design choice". The value-dependency graph for the whole
cascade is in [`generation-graph.graphml`](generation-graph.graphml) (open it in yEd and apply
*Layout → Hierarchic*).

Conventions:

- Units are SI unless a name says otherwise: `_au`, `_km`, `_myr`, `_earth` (Earth = 1), `_solar` (Sun = 1).
  1 AU = 1.496×10⁸ km, M⊕ = 5.972×10²⁴ kg, R⊕ = 6371 km, M☉ = 1.989×10³⁰ kg, G = 6.674×10⁻¹¹ SI.
- `U(a, b)` is uniform on [a, b); `N(μ, σ)` is Gaussian; `logU(a, b)` is `exp(U(ln a, ln b))`;
  `randint(a, b)` includes both ends.
- Module names are under `src/galactic/` (`generate.py`, `stars.py`, …); `pg.` is `procgen.py`.

```mermaid
flowchart TD
  G[1. Galaxy: position → densities, sky] --> S[2. Star: sector, IMF mass, age, metallicity]
  S --> Y[3. System: planet count and spacing]
  Y --> P[4. Planet draws: type, mass, composition, radius, atmosphere, albedo, orbit, spin]
  P --> H[5. Encounter history: giant impacts, captures, flybys]
  H --> A[6. Assemble: climate, giant or solid branch, bombardment, surface, illumination]
  A --> M[7. Satellite plan and rings]
  M --> N[8. Moons: each assembled like a planet]
  C[9. Catalog: real systems override draws] -.-> P
  N --> E[10. Sol exam: ensembles graded against Sol]
```

## 0. Determinism

0.1 **Seeded streams.** All randomness comes from `pg.SeededRandom`, a wrapper around Python's
`random.Random`. A string seed is reduced to `MD5(seed) mod 2³¹`; an optional name adds
`MD5(name) mod 2³¹`. Each stage opens its own named stream so that adding draws to one stage never shifts
another's: `"sector/ix/iy/iz"` for star placement (§2.2), `name + "/planets"` for planet count and
spacing (§3), `name/index` per planet (§4), `planet/moonN` per moon (§8), `(view_seed, "giant-weather")`
for giant cloud morphology (§6.3.3), and `(view_seed, "bombardment")` for impacts (§6.4.7).

0.2 **View seed.** `generate.view_seed` hashes the body's physical inputs into a uint32: floats are
rounded to six significant figures, dataclasses and dicts are canonicalized (sorted keys), the list is
serialized as compact JSON and hashed with SHA-256; the first eight hex digits are the seed. Inputs: type
code, mass, radius, full composition, atmosphere kind and pressure, orbital semi-major axis and stellar
temperature. The body name is excluded, so physically identical bodies look identical, and renderers
seed terrain noise from it.

0.3 **Model version.** The atlas stores a `model_version` per system: a hash of the physics source files
and the two committed real-star/exoplanet CSVs. A row whose version differs from the running code is
regenerated on request (`serve.py`) or by `rebuild.py`; see the README.

## 1. The galaxy (`galaxy.py`)

1.1 **Galaxy specification.** `GalaxySpec` holds the parameters; `MILKY_WAY` sets:

| Parameter | Value | Source |
|---|---|---|
| seed | 20250607 | design choice |
| disk scale length h_R | 2.6 kpc | [2] |
| thin-disk scale height h_z | 300 pc | [2] |
| gas scale height | 100 pc | [2] |
| bulge core / Gaussian taper / slope / polar-to-equatorial axis ratio | 0.075 kpc / 2.1 kpc / 1.8 / 0.5 | McMillan [98], §2.1, Eqs. (1–2); axisymmetric approximation, not a fit for the real bar's axis ratio |
| bulge/disk stellar mass | 0.202 (derived) | McMillan's best fit: bulge 9.23×10⁹ M☉, thin + thick discs 2πΣ₀R_d² = 4.57×10¹⁰ M☉ [98]. Equal mean star mass in bulge and disk turns the mass ratio into a count ratio. |
| spiral arms | 7 finite fits, including Local and the near 3-kpc segment | Reid et al. [115], Table 2; uses the listed maser azimuth ranges, not a complete map of the four main arms |
| gas arm width | 0.4 kpc e-folding width | `[TODO - find source for arm enhancement width in neutral gas; maser dispersion is a different quantity]` |
| neutral gas radial profiles | H I: `Σ₀=53.1`, `R_d=7`, `R_m=4`; H₂: `Σ₀=2180`, `R_d=1.5`, `R_m=12` | McMillan [98], Eq. (4), Table 1; surface density scales in M☉ pc⁻², radii in kpc |
| disk extent | 31 kpc | exponential with no cut-off to 20 kpc [99]; disk stars detected beyond 26 kpc (99.7%) and 31 kpc (95.4%) [100]; generation stops at the farthest detection |
| solar radius, height | 8.275 kpc; 20.8 pc | GRAVITY Collaboration [89]; Bennett & Bovy [90] |
| local stellar density | 0.080 stars pc⁻³ | CNS5's completeness-corrected 25 pc census [88] |
| radial metallicity gradient | −0.06 dex kpc⁻¹ | [10] |
| metallicity scatter | 0.2 dex | [11] |
| disk age | 10 Gyr | [2] |

1.2 **Density profiles** (`setting_at(R, azimuth, z)`; R in kpc, z in pc).

1.2.1 Disk: `D = exp(−R/h_R − |z|/h_z)`. Bulge: `B = weight·f(s)`, where
`s = hypot(R, z_kpc/q)` and `f(s) = exp(−(s/r_cut)²)/(1 + s/r_core)^α`.
The central bulge-to-disk density ratio `weight` comes from the adopted mass ratio, the disk
volume factor `4πh_R²h_z` (kpc units), and the bulge volume factor `4πq ∫ s² f(s) ds`.
The stellar profile is `D + B`; sector counts normalize it at the Sun. Galaxy View integrates the
same stellar density along orthographic sightlines through the disk and bulge. The colours, dust
and glow are illustrative.

1.2.2 Arm proximity: Reid et al.'s fitted law is `ln(R/R_kink) = −(β − β_kink) tan(ψ)` (angles in
radians), with separate pitches on either side of the fitted kink. Reid's azimuth increases with
Galactic rotation, towards the project's `−y`. Sample each finite fit with chords at ≤1°
spacing; `arm_proximity = exp(−(d/0.4 kpc)²)` for distance `d` to the nearest chord, zero outside
four widths. We use the fitted curve even where the data are sparse within an interval, but join
neither the separate arm fits nor their far-side extrapolations [115].

1.2.3 Gas: sum the H I and H₂ radial surface densities, each `Σ(R) = Σ₀·exp(−R_m/R − R/R_d)`,
zero at `R=0` [98]. Their smooth peaks are at 5.29 and 4.24 kpc, respectively. The molecular fit
does not resolve the two CO peaks in Marasco et al. [109]. The sum is the radial baseline, not
an azimuthally resolved gas survey: multiply by the existing common `exp(−|z|/h_gas)` layer and
`(0.3 + 0.7·arm_proximity)` contrast `[TODO - find source for the neutral-gas arm contrast]`.
Galaxy View draws the same arm paths and integrates a sampled copy of this gas field along each
sightline. Its brightness and dust styling are illustrative.

1.2.4 Both profiles are divided by their values at the solar position `(R_sun, 0°, z_sun)`, so the Sun's
neighbourhood has `stellar_density = gas_density = 1`.

1.3 **Galactic setting** (`GalacticSetting`), the values a system inherits:

1.3.1 `stellar_density`, `gas_density`, `arm_proximity` as above; position (`radius_kpc`,
`azimuth_deg mod 360`, `height_pc`).

1.3.2 `starfield_density = min(8, √stellar_density)`: night-sky star count for renderers. Design choice.

1.3.3 `nebula_strength = min(2, 0.35·gas_density·(0.5 + arm_proximity))`. Design choice.

1.3.4 `emission_fraction = min(1, 0.25·gas_density^1.4·(0.3 + 0.7·arm_proximity))`: the share of nebula
glowing in Hα. The exponent 1.4 is the Kennicutt–Schmidt star-formation law [12]; the 0.25 normalization
is `[TODO - find source for the emission-nebula normalization 0.25]`.

1.3.5 XML catalog systems translate their legacy galactocentric coordinates (light years) by the
difference between the XML's old solar reference (27,000 ly, 65 ly) and the measured `R₀`, `z₀`, then
use `R = √(x² + y²)`, azimuth `atan2(y, x)`. This keeps Sol exactly at the density reference.

## 2. Stars (`stars.py`)

2.1 **Sectors.** The galaxy is tiled in 10 pc cubes. `sector_of(x, y, z)` floors each coordinate / 10;
the sector code is `GX ix+iy+iz`. A sector whose centre lies beyond the disk edge is empty.

2.2 **Generated-star count.** The unchanged candidate stream draws a Poisson count with mean
`0.1 pc⁻³ × stellar_density(R, z) × 1000 pc³` [9], preserving existing `GX` codes. Outside 25 pc each
candidate independently survives with probability `0.080/0.1`, matching CNS5's local density [88].
The Poisson draw is exact product-of-uniforms for means ≤ 30, otherwise
`max(0, round(N(mean, √mean)))`.

2.3 **Per star**, in draw order:

2.3.1 Position: uniform within the sector cube on each axis.

2.3.2 Metallicity: `[Fe/H] = −0.06·(R − R_sun) + N(0, 0.2)` dex [10, 11].

2.3.3 Mass: Kroupa broken power law [6]: slope α = 1.3 on 0.08–0.5 M☉ and α = 2.3 on 0.5–300 M☉,
continuous at 0.5 M☉, sampled by inverting the piecewise cumulative distribution. The 300 M☉ upper limit
is the highest measured initial mass: ≥250 M☉ for R136a1 [95], up to ≈300 M☉ for the R136a stars [96].
In practice the limit only sets the normalization: above ~14 M☉ the main-sequence lifetime (§2.4.6) is
shorter than the 10 Myr minimum age (§2.3.4), so every such star is recorded as a remnant.

2.3.4 Age: `U(0.01, 10)` Gyr, a constant star-formation history over the disk age [2]. The constant rate
is `[TODO - find source for a flat disk star-formation history]`.

2.3.5 Seed: `randint(0, 2³¹ − 1)`; the code is `GX…-k` (k = index in sector).

2.4 **Stellar physics from mass** (`StarRecord.star()`), with m in M☉:

2.4.1 Luminosity: `0.23·m^2.3` (m < 0.43), `m⁴` (0.43–2), `1.4·m^3.5` (2–55), `32000·m` (≥ 55) [7].

2.4.2 Radius: `1.06·m^0.945` below 1.66 M☉, `1.33·m^0.555` above [8].

2.4.3 Effective temperature from Stefan–Boltzmann: `T = 5772·(L/R²)^¼` K [87].

2.4.4 Spectral class by temperature floor: O ≥ 30000 K, B ≥ 10000, A ≥ 7500, F ≥ 6000, G ≥ 5200,
K ≥ 3700, else M [7].

2.4.5 Colour: Helland's blackbody-to-RGB fit [83], normalized so the brightest channel is 1.

2.4.6 At the end of the modeled main-sequence lifetime `10·m/L` Gyr [7], procedural stars
transition directly to remnants. The mass-only split is white dwarfs below 9 M☉, neutron stars
from 9 to 25 M☉, and black holes at 25 M☉ and above, a simplification of Heger et al. [186].
Core-collapse remnants are star-only systems: second-generation planets and survivors from
collapse are not drawn. Kerr et al. [188] constrain but do not rule out pulsar planets.

2.5 **Real stars.** `data/real-stars.csv` contributes IAU-named stars, every known exoplanet host and
the CNS5 census [88, 91, 92, 93]. Inside 25 pc only catalog stars are returned. Beyond 25 pc each
catalog star removes the surviving generated star in its sector nearest in log mass, so total density
does not double-count it. Permanent codes are HIP, Gaia DR3 or frozen catalog keys; aliases include
proper names and catalog IDs.

2.6 **Catalog stellar properties.** Measured mass, temperature, radius, luminosity, age and
metallicity win. Missing temperature comes from spectral type, then B−V through Ballesteros [94];
mass/radius/luminosity use the measured values plus the main-sequence relations (§2.4), or luminosity-
class/white-dwarf priors where needed. Missing age uses the disk-age prior and missing metallicity the
radial gradient. Every derived field is listed in `Star.estimated` with per-field provenance.

## 3. The system (`generate.generate_system_around`)

3.1 **Entry.** `generate_system_for(record)` gets the galactic setting at the star's position.
Procedural records call `generate_system_around(seed, code, star, age, galaxy, metallicity)`; real
records take the catalog path in §9.6. Orbits are placed first (§3.2–3.4), then the belts that
architecture allows (§3.7), then every body, so bombardment can read the belts (§6.6.3).

3.2 **Planet count.** For main-sequence hosts at 3000–7500 K, draw a host with Kepler-like planets with
probability `0.30 + 0.43/(1 + exp((T_eff − 6061)/161))`. On success, draw a Poisson count conditioned on
at least one, with rate 2.6 for `T_eff ≤ 6000 K` or 1.9 above it. These are Yang et al.'s nominal fits [105];
the multiplicity trend is less secure than the host-incidence trend. Yang's sample extends to 400 d;
we use the count fit over each radius grid's period range (§4.1), including the shorter 256 d cool grid.
In adjacent late-M (2400–3000 K) and A (7500–10,000 K) hosts, hold the nearest Yang endpoint and use
the nearest radius grid. This is an extrapolation, not a new incidence measurement; no Kepler-like
inner population is assigned outside those limits. A-star multis also continue the F-star EPOS
inner-edge model (§3.3). For A hosts within the TESS temperature and radius cuts [195], replace
the borrowed F-grid draws at 0.5–10 days and 1–8 R⊕ with separate draws in the three measured
radius bands. Use the mean of the null-detection posterior inferred from Eq. 15 and the 3σ limits
(about 33.5, 1.54 and 0.37 host stars per thousand), not the limits as detected rates. Draw a Poisson
count with mean `−ln(1 − host fraction)` to preserve that host fraction, and use log-uniform periods
and radii within each cell. Other inner periods and sizes remain extrapolated.

Independently, F/G/K hosts at 3900–7300 K (upper edge excluded) and 0.3–1.5 M☉ get cold giant draws,
with independent Poisson counts that can exceed one per band. At solar mass and iron abundance, the
2–8 AU mean is 0.141 planets per star. It scales as `M★^2.62 × 10^(1.77 [Fe/H])`; hold host predictors at the nearest fitted bin center
outside the fit. These are separate weighted marginal fits to digitized Fulton [106] Figs. 7–8
(`tools/fit_cold_occurrence.py`), transferred from 1–5 AU and 100–6000 M⊕ to this overlapping
band as a modeling assumption. They do not identify a joint slope or an age effect. The 8–32 AU
band keeps the pooled mean of 0.089 planets per star. Both bands draw log-uniform distance and mass
(30–6000 M⊕, RV minimum mass as a true-mass proxy).

For the same hosts, a separate Poisson sample fills the mass range below 30 M⊕, without duplicating
the RV draw. It integrates the combined-sample broken power law of
[Suzuki et al. (2016)](https://doi.org/10.3847/1538-4357/833/2/145), Eq. 5 and Table 4 (free break),
in planet-to-star mass ratio and projected separation. Use their extended lensing zone
`0.3 ≤ s ≤ 5` and their Kepler-comparison lower bound `q = 2.6×10⁻⁵`; the latter extends below the
original survey's smallest detection. Convert `q` with the host mass. Convert `s` using the Einstein
radius for a representative 6 kpc lens and 8 kpc source, and deproject with a random circular-orbit
viewing angle. This is a separation prior, not an observed semimajor-axis distribution. Keep orbits
beyond the inner survey and snow line within the adopted planetesimal disk. The lens sample spans
different host masses; transferring its rate to the RV hosts does not measure an FGK-only occurrence
rate or the correlation between cold Neptunes and gas giants.

Above 1.5 and through 5 M☉, use the Nielsen et al. [194] imaging fit instead of the pooled RV bands:
`0.035 (min(M★/M☉, 1.8)/1.75)^2.03` in 5–13 Jupiter masses and 10–100 AU. Hold the rate
above 1.8 M☉; the survey saw no planets there and could not establish whether the rate declines.
Draw a Poisson count with that mean, with density proportional to `m^−2.277 a^−1.68` in linear mass and distance.
Use the young survey as an age-independent prior without counting the modeled RV host range.

Cool-grid hosts (`T_eff < 3900 K`) use Mignon et al.'s HARPS bins [107] inside the surveyed
host range of 0.10–0.75 M☉. At or below 0.35 M☉, apply the 100–1000 d rate of 0.15 planets/star
for `m sin i` of 3.2–100 M⊕. Above 0.35 M☉ use 0.20 in that cell plus 0.02 for 100–3162 M⊕
at 100–1000 d and 0.06 for 100–3162 M⊕ at 1000–10000 d. Skip upper-limit-only cells.
Clip each band to periods outside the inner radius grid (currently 256 d), scaling its rate by
the retained logarithmic width. Draw an independent Poisson count per cell, log-uniformly
in period and minimum mass. Convert period to orbit size with Kepler's law. This preserves mean
counts rather than measuring host fractions, and uses minimum mass as a true-mass proxy.
HARPS may underestimate long-period rates. No cold Earth-mass population, upper-limit-only rate,
or >10,000 d extrapolation is inferred for these hosts.

Forecast radius for mass-selected cold planets using Forecaster's Neptunian and Jovian relations
and scatter [85], assigning IG/GG on either side of the fitted 0.414 M_J mass–radius transition.
Cold describes the orbit, not the mass class.

**Temperate small planets.** The 400-day Kepler grid does not cover much of the conservative habitable
zone around Sun-like and hotter stars. Replace the existing grid draws in the overlapping radius–flux
cell with an independent Poisson draw of temperate planets. For dwarfs at 3900–5300 K and 5300–6000 K,
use 0.32 and 0.38 planets/star, respectively, at 0.5–1.5 R⊕ (Bryson et al. [153], Model 1, lower estimates).
At 6000–6300 K use their pooled 4800–6300 K rate of 0.37; the F-star tail has no separate fit here.
Those rates bracket substantial uncertainty: the study uses two completeness extrapolations beyond
500 days. For cool dwarfs at 3000–3900 K, use the early-M estimate of 0.16 at 1–1.5 R⊕ from
Dressing & Charbonneau [19]; applying it across the cool grid assumes no temperature trend within M.
These are mean counts, not measured host fractions or ocean frequencies.

The flux bounds are runaway to maximum greenhouse with the Earth-mass fit [154] for the warmer
sample, and moist to maximum greenhouse [34] for the M sample. The sampler is log-uniform in radius
and in dynamically available semimajor axis; neither slope is fitted within the cell. Generated draws
use the rocky mass–radius relation (§4.1) and must clear the other generated orbits by ten mutual Hill
radii in semimajor axis; crowding can lower realized rates. That clearance is not a secular stability
test. The extra calibration is not applied to giants or systems with known planets. It makes no
changes to how atmosphere, surface water, or climate is calculated.

Other out-of-grid planets remain unmodeled. An empty system means no modeled component drew a
planet that fit, not that the surveys rule out planets around that star. See §4.13 for white dwarfs.

3.3 **Inner edge.** F/G/K inner systems (3900 ≤ T_eff < 7300 K) with at least two planets start from
the EPOS multi-planet fit [97], Eq. (3), Table 2: probability per `d ln P` proportional to
`(P/12 d)^1.6` below 12 d and `(P/12 d)^−0.9` above. Use the fitted comparison range, 2–400 d,
intersected with the host's radius grid; convert to distance with Kepler's law. Whole-chain
conditioning (§3.4) can shift the realized first periods toward shorter values at higher counts.
The fit used planets of 0.5–6 R⊕; using it before the radius draw is an architecture approximation.
It is not a measurement of the ratio to the dust-sublimation radius.

For singleton inner systems and other hosts, keep `U(0.05, 0.4)·√L` AU [5]. For modeled inner
systems, intersect that fallback with the radius grid; if disjoint, use the grid's range. Orbits within
1.2 stellar radii are dropped: around brown dwarfs the √L edge falls inside the star itself.
`[TODO - calibrate innermost periods for the remaining hosts and singleton systems]`.

3.4 **Spacing.** After each planet, the next goes out by a dimensionless spacing
`D = 2(a₂ − a₁)/(a₂ + a₁)` drawn log-normal, `log₁₀ D ~ N(−0.39, 0.18)`: EPOS's best fit to Kepler DR25
multi-planet systems, peaking at a period ratio near 1.8 [97]. Then `a₂ = a₁(2 + D)/(2 − D)`; draws with
`D ≥ 2` (no finite orbit, ~1 in 16,000) are redrawn (`next_semi_major_axis`). Solar System pairs sit
within about 1σ (Venus–Earth D = 0.32, Jupiter–Saturn 0.59, Uranus–Neptune 0.44). Redraw the inner chain
if its last orbit falls outside the radius grid. The legacy host fallback and catalog planets with
unknown distances use the spacing draw without grid conditioning (§9).

**Cold giant encounters.** Procedural giants beyond the snow line start with a 10% excess in the
RV/imaging and microlensing draws. Resolve pairs closer than `2√3` mutual Hill radii or with
overlapping radial ranges before building the surviving worlds. This is a conservative filter,
not a stability proof or an orbit integration. A bound scatter is attempted 45% of the time
for a Hill intrusion, or 65% if only the radial ranges overlap. Both new orbits must clear the
other cold giants. Otherwise a velocity-dependent roll favors mergers
over ejections when planetary escape speeds are small relative to orbital speeds. This trend
comes from [Li et al. (2021), Fig. 12](https://academic.oup.com/mnras/article/501/2/1621/6027698);
the weights are modeling priors, not measured occurrence probabilities. An ejection keeps the
larger body and moves it inward; if that orbit intrudes into the inner chain, resolve as a merger
instead. Recheck for further encounters after each outcome. A merger with an ice-giant contributor
can leave a satellite disk and solid star-bound debris, both subtracted from the remnant's mass.
Catalog planets are not evolved by this rule.

3.5 **Insolation-equivalent distance.** `d_eq = a/√L` AU: the distance at which a planet around the Sun
would receive the same flux. Type, atmosphere and reservoir rules use `d_eq` so that they transfer
between stars [32].

3.6 Procedural planets use the star name plus `b, c, d, …` in order of distance. Generated fill-ins
around real stars use the same convention, skipping letters already assigned to catalog planets.
Belts take no letters (§3.7).

3.7 **Planetesimal belts** (`belts.py`, `generate.plan_belts`). Each placed orbit's planet type is
previewed on a fresh copy of that planet's own stream (§4.1), so belts follow the architecture without
changing any planet's draws.

3.7.1 **Outer (Kuiper-type) belt, every star.** The DEBRIS steady-state model is compatible with all
stars being born with a narrow belt and puts the Kuiper belt near the population median [127]. Radius
`r = 73·L^0.19·(1 + 0.17·N(0, 1))` AU (floored at 5% of the median), the ALMA radius–luminosity fit with
its intrinsic scatter [128]; width `Δr/r = 0.5` [127]. Dust fractional luminosity is log-normal around
the Kuiper belt's `f = 10⁻⁷` [130] with σ = 1.14 dex, the birth-mass spread of the model [127, 136]. If
Herschel detects belts above ~10× the Kuiper belt, this shows 19% of belts, against DEBRIS's 17.1% of F–K
stars [127]. Mass `M = M_KB·(f/f_KB)·(r/40 AU)²` with `M_KB = 0.0197 M⊕` [129]: at fixed grain properties
dust area goes as `f·r²`, and mass follows area. M dwarfs use the same rule: depth-matched, their
incidence does not drop from K stars [134]. A stars too: their detection rate matches F–K [135]. Belt
brightness does not yet decline with age `[TODO - age evolution of belt luminosity]`.

3.7.2 **Inner (asteroid-type) belt.** A gas giant beyond the snow line stops planets forming just inside
its orbit and leaves an asteroid belt there [131]. Take the innermost GG at `d_eq ≥ 3 AU`; the belt spans
its 4:1 to 2:1 mean-motion resonances, `a·4^−2/3` to `a·2^−2/3` (2.06–3.28 AU for Jupiter, the main
belt's edges). If any planet sits in that span, a planet formed there instead and there is no belt. Mass
is Sol's main belt, 4.0×10⁻⁴ M⊕ [129]; no exoplanet measurement constrains its spread.

3.7.3 **Giant-impact debris rings.** A planet whose giant impact (§5.2) happened within the last 25 Myr,
the time debris from a Moon-forming impact stays detectable [132], gets one ring along its orbit
(`Δr/r = 0.5`). The ring carries the 0.4 M⊕ a giant-impact stage ejects [133], apportioned by impactor
mass over the system's giant impacts. A planetary merger instead uses the star-bound debris mass
recorded in that encounter, distinct from the mass available to form moons. Rings are shown but
do not feed the bombardment.

3.7.4 **Belt bodies.** Each belt has a representative body in the planet list, at the belt's middle:
built by §4 as a small body (AB composition and density) of the unresolved belt mass, without moons
or history, then typed AB (inner), KB (outer) or DR (debris), with `Body.belt` holding extent, mass,
`f` and age. Names: `<system> Inner Belt`, `<system> Outer Belt`, `<planet> Debris Ring`. Library
counts and the body finder skip these representatives.

3.7.5 **Dwarf planets.** Resolve large members of procedural inner and outer belts after placing
the major planets. Draw rocky Ceres-class members (400–550 km radius) and icy outer dwarfs
(500–1,250 km). For outer dwarfs, the bright-end slope of the excited Kuiper population
([Petit et al. 2023, §II.3](https://doi.org/10.3847/2041-8213/acc525)) gives a cumulative radius
slope of −0.7 at fixed albedo. The size window, density ranges, inner-belt slope, and Poisson supply
are modeling choices. The candidate means are one and four at the respective Sol belt masses;
they rise logarithmically with belt mass, a conservative extrapolation rather than an exoplanet
occurrence fit. A dwarf's orbit must stay in the belt and avoid the radial ranges and mutual Hill
neighborhoods of larger planets and other dwarfs. Keep at least half the belt's mass unresolved.
Subtract each surviving dwarf's mass from its belt representative; the bombardment calibration
still uses the total reservoir as a proxy, and the dust luminosity is unchanged. Impact debris
does not generate dwarf planets. Individual dwarfs use a separate `d1`, `d2`, … naming sequence.

## 4. Planet draws (`generate.generate_planet`)

Each planet has its own stream `SeededRandom(seed, name/index)`. Catalog planets pass `known` values that
win over every draw below (§9); drawn values are listed in `Body.estimated`.

4.1 **Survey radius and type** (`population.draw`). At an already placed orbit (§3), select the period
band by Keplerian period and choose a radius bin in proportion to its published planets-per-star rate.
Use Hsu, Ford & Terrien Table 2's Dirichlet-prior column below 3900 K (0.5–256 d, 0.5–4 R⊕) [101].
Use the K/G/F columns from Kunimoto & Matthews Table 8 above that (0.78–400 d, 0.5–16 R⊕), with
breaks at 5300 and 6000 K [102]. The M grid uses a color-selected dwarf sample; the 3900 K handoff and
use of F rates above 7300 K are model choices. Bands include their lower edge and exclude their upper
edge. Use published upper limits as weights where there is no median, and draw log-uniformly in radius
within the chosen bin. These are conditional draws, not measurements of planet count or orbital
architecture. The F/G/K columns do not include the separate pooled FGK reliability correction.

Radii at or above 8 R⊕ are gas giants (GG), using Howard et al.'s giant size class [15]. Smaller
planets below `R_gap = 1.86·(F/100 F⊕)^0.057` R⊕ are assigned the rocky relation (TE below 2 M⊕,
SE otherwise); the rest use the volatile-rich relation and the IG physics class. Berger et al.'s
valley [104] is a model boundary, not a composition measurement; Parc et al. find no clear valley
around M dwarfs [103].

4.1.1 **Fallback type** (`pg.generate_planet_type`). Outside the survey period ranges, and for catalog
gaps without a supplied or explicit type, retain the weights below. SI = silicate (Mercury-like),
CT = chthonian (stripped core). Belts are not drawn as planet types (§3.7); the zone weights below
renormalize.

| d_eq (AU) | Weights |
|---|---|
| < 0.1 | SI .50, TE .25, CT .10, GG .10, SE .05 |
| 0.1–0.5 | TE .35, SE .40, SI .15, GG .05, IG .05 |
| 0.5–1.5 | TE .35, SE .45, SI .10, IG .05, GG .05 |
| 1.5–3 | TE .20, SE .25, IG .25, GG .10 |
| 3–10 | IG .35, GG .40, SE .15 |
| 10–30 | GG .40, IG .45 |
| ≥ 30 | IG .30, GG .15, SI .05 |

Small planets dominate close in [15, 16, 17, 19]; giants peak beyond the snow line [14]; chthonian
remnants occur at very short periods [23]. The exact weights are `[TODO - find source for the per-zone
type weights]`.

4.1.2 Around K and M stars, GG weight is halved and its removed weight goes 30% to TE and 20% to SE
(giant planets are rarer around low-mass stars [21, 22]).

4.1.3 GG weight × `10^(2·[Fe/H])`: the planet–metallicity correlation [13].

4.2 **Mass.** For a survey radius, use the central Parc et al. fits [103]: rocky `M = 0.98 R^3.57`,
volatile-rich `M = 1.64 R^1.49` (Earth units). Draw Gaussian scatter in ln mass with width equal to
the exponent times Forecaster's fractional radius scatter (0.0403 or 0.146 [85]); this is a scatter
proxy, not a fitted inverse posterior. For GG, sample Cumming et al.'s Doppler minimum-mass law
(`dN ∝ M^−0.31 d ln M`, 0.3–10 Jupiter masses [14]) as a proxy for true mass, independently of
radius. Its fit covers solar-type hosts and periods of 2–2000 d.

Except where a cold population supplies the mass (§3.2), out-of-grid and explicitly typed draws and
catalog gaps use `logU` over the type range (Earth masses): SI 0.03–2, TE 0.3–5, SE 5–25, CT 5–50, IG 5–120,
GG 50–5000. Belt bodies take their belt's mass (§3.7). Ranges follow [24, 26];
log-uniform is `[TODO - find source for log-uniform mass within each type]`.

4.3 **Composition** (`pg.generate_composition`), each field uniform over its type range:

| Type | iron | ice | sulfur | water cover | carbon | haze | methane |
|---|---|---|---|---|---|---|---|
| SI | .3–.6 | 0–.05 | 0–.1 | 0 | 0–.05 | 0 | no |
| TE | .2–.4 | 0–.1 | 0–.2 | 0–.9 | 0–.1 | 0–.1 | no |
| SE | .15–.35 | 0–.15 | 0–.15 | 0–.9 | 0–.15 | 0–.2 | no |
| CT | .4–.7 | 0–.05 | 0–.1 | 0 | 0–.1 | 0 | no |
| IG | .05–.15 | .3–.7 | 0–.05 | 0 | .1–.3 | 0–.1 | yes |
| GG | 0–.1 | 0–.2 | 0–.05 | 0 | .05–.2 | 0–.05 | yes |
| AB | .1–.4 | 0–.3 | 0–.2 | 0 | 0–.1 | 0 | no |

Iron fractions bracket Mercury to Moon-like cores [25]; the table as a whole is `[TODO - find source for
the per-type composition ranges]`.

4.4 **Radius and density.** Grid draws and cold M-dwarf draws retain their sampled or forecast radius
and use `ρ = M/V`. For fallback and explicitly typed draws (or catalog gaps), use the following rules:

4.4.1 Gas giants and ice giants: radius `U` over the type range (R⊕): IG 2.5–6, GG 8–15 [24, 26].
Density follows as `M/V`.

4.4.2 Compressed solids (SI, TE, SE, CT): core mass fraction `CMF = clamp(iron, 0, 0.9)`,
`R = (1.07 − 0.21·CMF)·M^(1/3.7)·N(1, 0.03)` R⊕ [25, 26]. The 3% scatter is `[TODO - find source for
the 3% radius scatter at fixed mass and CMF]`.

4.4.3 Small bodies (AB and others): density from composition (`pg.calculate_density_from_composition`):
iron 7800, rock 3250, ice 950, carbon 2100 kg m⁻³ mixed by fraction; ocean coverage above 0.5 lowers it
by `(water − 0.5)·1%`, methane by 5%; then `× (1 + U(±0.12))` (CT ±0.08, giants ±0.15), clamped to
200–20000 kg m⁻³. Radius = `(3M/4πρ)^⅓`. Material densities are [24]; the mixing adjustments and spreads
are `[TODO - find source for the density adjustments and spreads]`.

4.5 **First albedo and temperature.** A provisional airless albedo (§4.7.1) gives the first equilibrium
temperature `T_eq = T★·√(R★/2a)·(1 − A)^¼` [87]. Atmosphere rules use this value.

4.6 **Atmosphere.** Escape speed `v_esc = √(2GM/R)`.

4.6.1 Giants: `pg.determine_atmosphere_type` returns H₂/He.

4.6.2 Solids run `atmospheres.solid_atmosphere_type`, in order:

4.6.2.1 *Cosmic shoreline* [37]: cumulative XUV `I = S·L^−0.6` (S = insolation, Earth = 1); shoreline
`I_shore = (v_esc/6.2 km s⁻¹)⁴`; retention probability `1/(1 + (I/I_shore)²)`. A failed `U(0,1)` roll
gives no atmosphere. The sharpness exponent 2 is design choice (50% on the line, ~10% at 3×).

4.6.2.2 *Runaway greenhouse* [34]: if `T_eq ≤ 1000 K` and S exceeds the runaway-greenhouse flux
`S_eff(T★) = S☉ + aT + bT² + cT³ + dT⁴` (T = T★ − 5780 K, clamped to 2600–7200 K), the planet is
CO2_THICK: water lost, outgassed CO₂ accumulates.

4.6.2.3 *Oxygen* is not drawn here: abiotic O₂ comes from water loss in the volatile history (§4.12.3)
and biological O₂ from the speculative biosphere layer (§4.12.4).

4.6.2.4 Otherwise `pg.determine_atmosphere_type`: AB/CT none; `v_esc` < 3 km s⁻¹ none; `T` > 1500 K:
thin CO₂ if `v_esc` > 8 else none; `T` > 1000 K: steam if H₂O (18 amu) is retained, else none;
`d_eq` < 0.5: CO₂ (thick for SE, thin otherwise) if CO₂ is retained; `d_eq` < 2: SE with
`v_esc` > 15 has a 30% chance of a retained H₂/He envelope; otherwise CO₂-retaining bodies are thick CO₂
above 400 K, N₂ (40% roll) between 250 and 400 K, thin CO₂ below; N₂-only retention gives N₂;
`d_eq` < 10: SE with `v_esc` > 12 → H₂/He, others N₂/CH₄ below 100 K or N₂; beyond 10 AU:
N₂/CH₄ if `v_esc` > 5, else none. Retention (`pg.can_retain_atmosphere`) is Jeans: a gas of molecular
mass μ is kept if `v_esc > 5·√(3kT/μ)`; Walker gives 6× [31], and the code relaxes it to 5× as a design
choice to allow marginal atmospheres. Zone boundaries and branch probabilities are `[TODO - find source
for the d_eq zones, escape-speed cuts and branch probabilities]`.

4.6.3 `build_atmosphere`: mean molecular mass (CO₂ thin 43, thick 43.5, N₂/O₂ 29, N₂ 28, H₂/He 2.3,
N₂/CH₄ 27, SO₂ 64, H₂O 18, O₂ 32 amu); surface pressure `U` (bar): thin CO₂ .001–.02, thick 50–100,
N₂/O₂ .5–1.5, N₂ .3–2, H₂/He .1–10, N₂/CH₄ 1–2, SO₂ 10⁻⁵–10⁻³, steam 1–100, O₂ 5–200 [81, 38]. The
ranges bracket Solar System bodies [81]; `[TODO - find source for the surface-pressure ranges]`. Scale
height `H = kT/(μ m_u g)` [87]; visible atmosphere height 6H below 0.01 bar, 8H below 10 bar, else 10H
(design choice).

4.7 **Albedo.**

4.7.1 `pg.generate_albedo`: GG `0.35 + U(−.05, .15)`, IG `0.45 + U(−.1, .15)`; solids: weighted mean of
ice 0.75 (weight `min(1, 2·ice)`), water 0.08, rock 0.2, iron 0.15, carbon 0.1, plus `U(.05, .25)` for an
atmosphere (capped 0.95); every result `× (1 + U(±0.1))`, clamped 0.01–0.99. Component albedos follow
Solar System surfaces [81]; `[TODO - find source for the component albedos and weights]`.

4.7.2 `settle_albedo` (solids only): cloud decks fix it (thick CO₂ 0.75, steam 0.70, N₂/CH₄ haze
0.24, each ×U(0.92, 1.08)) [81]; tidally heated (≥ 0.3 Io) `U(0.5, 0.7)`; icy (ice ≥ 0.2) and colder
than 60 K `U(0.6, 0.85)`; airless non-icy surfaces darken ×U(0.4, 0.6) (space weathering). Thresholds
and ranges are `[TODO - find source for settle_albedo thresholds, space-weathering factor and
frost-albedo range]`.

4.8 **Orbit.** Period from Kepler's third law `P = 2π√(a³/GM★)` [53]. Inclination is `|N(0, 2°)|`
[28]; mean longitude at epoch, longitude of periapsis and ascending node each `U(0°, 360°)`.

- **Kepler inner population:** Gilbert et al.'s selection-aware marginal Beta fits [113], Table 3.
  Apply only to 1–100 d, 0.5–16 R⊕ planets around hosts with 4700–6500 K, 0.7–1.4 R☉ and `log g > 4`
  (cgs). For successive size bins divided at 1 R⊕, the period-dependent valley
  `1.8·(P/10 d)^−0.11` R⊕, 4 R⊕, and 8 R⊕, use `(α, β)` of `(3.94, 75.08)`, `(1.40, 33.36)`,
  `(0.54, 7.35)`, `(0.56, 3.33)`, and `(0.58, 2.62)`. This is a size marginal, not an
  intrinsic-multiplicity model.
- **Cold RV population:** Stevenson's detected-sample mixture [114], Eq. (18), Table 2: 70% exponential
  with rate 3.39 and 30% Rayleigh with σ = 0.111, each normalized on `0 ≤ e < 1` before mixing.
  Use it as an RV-based prior, not a completeness-corrected tail frequency.
- For these two fits, condition the distribution further on `a(1−e) > R★ + R_p`; do not reject
  overlapping radial ranges of neighboring planets. This does not guarantee dynamical stability.
  Climate still uses the semi-major axis as its reference distance; the Hill radius uses periapsis.
- Other draws, including inner M dwarfs, missing catalog values and the Sol exam, retain the old
  Rayleigh σ = 0.05 capped at 0.6 [27]. Known catalog eccentricities take precedence. The old cap is
  not physical (HD 80606 b has `e = 0.927` [112]).

4.9 **Tidal state.**

4.9.1 On a fixed orbit, the gravitational torque follows the orbit-averaged constant-time-lag
eccentricity functions [123]. At zero eccentricity the slope is normalized to effective `k₂/Q`
of `10⁻³` (solids) or `10⁻⁵` (giants) at a 24-hour spin–orbit beat. The moment of inertia is
`I = k M R²`, with `k = 0.33` or `0.25`. Eccentricity changes both the damping rate and the torque-free
spin rate; the latter can be faster than synchronous without being a discrete resonance.

4.9.2 Liquid water adds an Earth-order ocean loss term [124]: effective `k₂/Q ≈ 0.02` at 71% ocean,
scaled by liquid coverage from the pre-tidal climate. This is a coverage proxy, not a calculation
of basin resonances, depths, or ocean history. Isolated planetary spin uses the star's tide; moons
use the parent and their time since formation or capture (§8.4).

4.9.3 Thermal tides in modeled N₂- and CO₂-dominated planetary atmospheres can oppose gravitational
tides. Use the pressure quadrupole and response frequency from [125] with pressure/flux interpolation;
the torque changes sign with the spin–orbit beat and falls off at high beat frequencies. The simple
axial thermal model uses mean-distance flux, not eccentric or oblique atmospheric harmonics.

4.9.4 The spin evolves toward the stable equilibrium accessible from its current rate; transverse
spin damps on the gravitational timescale. A solid reaches 1:1 only if both the equilibrium and the
spin lie within a nominal resonance width from `(B−A)/C = 10⁻⁴`; a giant is only labeled synchronous
at numerical agreement. For modest initial obliquity, solids spinning down can also capture into
3:2, 2:1, 5:2, 3:1, 7:2 or 4:1. Test each crossed resonance in descending spin order. Its
half-width comes from the eccentric orbit's triaxial torque harmonic; skip passages too fast
for libration. A seeded Goldreich–Peale energy-balance draw [126] compares the local dissipative
slope with the secular torque bias. Captures persist on the fixed orbit until a giant impact
resets the spin. They do not get the fixed-dayside climate. This planar calculation does not
model migration, time-varying eccentricity, or escape driven by evolving interiors.

4.10 **Initial spin** (`orbits.generate_spin`). Pole longitude `U(0°, 360°)`. GG `U(9, 18)` h,
IG `U(13, 20)` h, solids log-normal around 24 h (σ = 0.9), clamped 4–6000 h; tilt
`min(60°, |N(0, 15°)|)` [81]. `[TODO - find source for free-rotator period and primordial
obliquity distributions]`. Published catalog spin values override modeled ones.

4.11 **Hill radius** `r_H = a(1 − e)·(M/3M★)^⅓` (`pg.calculate_hill_sphere_radius_km`) [53, 54].

4.12 **Volatile history** (TE and SE procedural planets; `volatiles.evolve`, `energy_balance.solve`,
`radiation.column`, `reflectance.py`). After the encounter history (§5) and spin, the atmosphere drawn
in §4.6 (which only set the tidal spin budget, §4.9) and the water cover are replaced by the outcome of
a volatile history; Bond albedo and climate come from its final energy balance, and the crater record
(§6.5) is drawn from the same impact list (`bombardment.sample_impacts` plus the giant impacts).

4.12.1 *Ledger.* CO₂, N₂, O₂ and H₂O are masses (kg) in interior, atmosphere, surface (oceans, ice; CO₂
polar ice), crust (carbonate; oxidised rock) and space. Carbon and nitrogen start at Earth's per-mass
inventories (Marty 2012 Table 1 [157]: surface and bulk-mantle C and N) times a log-uniform factor of
1/3–3 each (design prior; no exoplanet constraint). The surface share starts outside the mantle: as
seafloor carbonate where oceans condense (water and starlight below the runaway limit [34]; Sleep &
Zahnle 2001 [164]), else in the air until the runaway ends (§4.12.3); N₂'s surface share starts in the
air. Water starts at the drawn
cover at Earth's ocean depth (0.71 cover = one Earth ocean per Earth area). Partial pressures are the
column weight `g·M/A` shared by mole fraction.

4.12.2 *Intervals.* 24 log-spaced intervals from 10 Myr to the system age; impacts apply at their dates.
The host's luminosity and effective temperature follow the BHAC15 solar-metallicity tracks [1]
(0.07–1.4 M☉, interpolated in mass and log age), applied as ratios to the star's present values, so a
young M dwarf is many times brighter than today and the young Sun ~25% fainter; hosts outside the grid
are held at present values. Each interval: spin (below); water (§4.12.3); outgassing of interior and crustal C and N at Earth's rate over Earth's stock
(7.5 Tmol CO₂ yr⁻¹ [156]; a constant fraction per year); silicate weathering on unfrozen land with
liquid water, `W = W⊕·(A/A⊕)·(land factor/Earth's)·(pCO₂/280 µbar)^0.5`, land factor
`exp(0.09ΔT)(1 + 0.045ΔT)^0.65` per belt [156], `W⊕` = Earth's outgassing. Weathering re-balances CO₂
much faster than an interval, so a liquid surface ends at the CO₂ where `W` equals outgassing (warm
branch, bisection); a frozen one accumulates CO₂ until it thaws. If the only balance point lies at the
freeze, the planet is in carbonate–silicate limit cycles [156] and is recorded frozen just short of the
thaw. CO₂ above saturation at the coldest belt condenses as polar ice (frost point as §6.4.5), and
sublimes back as far as saturation allows.

*Spin.* The tidal spin budget (§4.9) is rebuilt every interval for that interval's air, ocean cover and
starlight, and the spin evolves under it; giant impacts kick it as in §5.6. A star-locked spin is
released when thermal atmospheric tides outweigh the gravitational torque at synchronism (thermal ratio
> 1, Leconte et al. 2015 [125]), so a thickening atmosphere can unlock a planet and a thinning one let it
lock. The planet's present spin is the history's last.

4.12.3 *Losses and gains.* A failed cosmic-shoreline roll (§4.6.2.1) sends everything reaching the air to
space. Water: above the runaway flux [34] (for the star of the moment) the oceans are steam, and the
whole surface above boiling (capped at water's critical point, 647 K) boils them too. Steam loses
hydrogen to the star's XUV, `F_XUV = 10⁻³L` until 1 Gyr (≤ 0.6 M☉) or 0.1 Gyr, then `∝ t^−1.23`
(Luger & Barnes 2015 eq. 1 [38]), energy-limited with ε = 0.3 and the oxygen it drags along (eqs. 5,
10–12, A6–A9), capped by the H–O diffusion limit (eq. 13; 400 K flow); each kilogram of hydrogen lost
splits 9 kg of water, and the oxygen left behind enters the air. When a runaway ends the steam rains into
oceans that bury the air's CO₂ as carbonate, as at the start (Sleep & Zahnle 2001 [164]). O₂ in the air
oxidises the surface at Earth's sink, 2.21×10¹³ mol yr⁻¹ (Catling 2014 via Luger & Barnes §2.5.1 [38]),
scaled by the planet's outgassing stock. On a star-locked planet, land belts colder than 260 K hold ice
sheets up to the thickness basal melting allows under 0.09 W m⁻² of geothermal heat, `h = (A/F)ln(T_melt/T)`,
A = 651 W m⁻¹ (Menou 2013 eq. 5 [163]); water beyond the sheets' capacity stays in the oceans. Impacts:
vagrants erode `m_imp((v/v_esc)² − 1)χ_a(η)` of air and keep `1 − χ_pr` of themselves (Shuvalov fits as
given by Wyatt et al. 2020 eqs. 5–8 [160]); giant impacts remove `0.4x + 1.4x² − 0.8x³` of the air,
`x = v·m/(v_esc·M)` (isothermal, Schlichting et al. 2015 [161]). Carbonaceous impactors deliver CI
chondrite H, C and N as H₂O, CO₂ and N₂ (Lodders 2003 Table 3 [158]); comets 20% of their mass as CO₂
(Wyatt et al.'s adopted value [160]); rocky and metallic impactors deliver nothing yet.

4.12.4 *Biosphere layer* (speculative; off in the viewers unless turned on). How often life arises is
unmeasured, so life is a layer over the abiotic planet rather than part of it. A planet whose surface
water was ever liquid draws life with chance 0.5 (design choice) and an oxygenation delay
`logU(1.5, 4)` Gyr (Earth took ~2.2 Gyr [39]); the history is rerun with the same random streams, and
once water has been continuously liquid for the delay, photosynthesis holds the air at Earth's O₂
column while water stays liquid. If that run oxygenates and its water is still liquid at the present
age, the planet carries it as `with_life`, a full
alternative body (air, albedo, climate, surface, spin); the abiotic body is the planet. Kinds for renderers: CO₂ ≥ 50%
of the air → CO2_THICK (≥ 10 bar) or CO2_THIN; O₂ ≥ 50% → O2; O₂ ≥ 5% → N2_O2; else N2; below 10⁻⁵ bar
NONE.

4.12.5 *Energy balance.* Annual-mean diffusive belts (9 latitude belts for rotators, 18 stellar-angle
belts for star-locked planets): `S·q(1 − α) − (OLR − cloud IR) + d/dx[D(1 − x²)dT/dx] = 0` (North 1975
[165]; Williams & Kasting 1997 [162]), solved by Newton iteration from a cold (230 K) or warm (290 K)
start, so snowballs and thawed states are separate branches. Radiation: HEXTOR's lookup tables [155]:
OLR from the 3000 K table (0.05–20 bar dry pressure, CO₂ ≤ 50%, 180–620 K, 80% humidity); albedo from the
3000 K table for M dwarfs, the legacy Sun table (1 bar N₂) for ≥ 5300 K hosts, and a linear blend in
between. Compositions beyond a table axis are evaluated at its edge and labelled `-clamped`. Air the
tables do not hold is added on, not extrapolated. Below the 3000 K table's 20 bar top the air is a
convective layer on an adiabat (Robinson & Catling 2012 [166], eqs. 6, 9–11, 27–28): the emission level
stays at a fixed pressure, so a planet at surface pressure p and temperature T radiates as the 20 bar
column at the adiabat's 20 bar temperature `T·(20/p)^β`, `β = α(γ − 1)/γ`, α = 0.8 (their Venus fit),
`γ = 1 + 2/N` with N = 5 for N₂ and O₂ and 7 for CO₂, mixed by mole fraction. Air above what a reflecting
slice holds (beyond 20 bar; around FGK hosts, beyond the Sun table's 1 bar of N₂) is a conservatively
scattering Eddington layer (Meador & Weaver 1980 [168]) over the table's albedo, with Rayleigh cross
sections measured at 532 nm (N₂ 5.10, O₂ 4.50, CO₂ 12.4 ×10⁻³¹ m²; Sneep & Ubachs 2005 [167]) scaled as λ⁻⁴
and integrated over the host's blackbody. Dry pressures below 0.05 bar, CO₂-dominated air above 20 bar
(Venus-like, beyond the tables' CO₂ axis) and steam use the grey model (§6.4.1), which is calibrated on
Venus. CO₂-dominated dry air of 10 bar or more carries the Venus deck albedo in either model. Surface albedos below the Sun table's
0.2 floor follow an adding-method fit `R + t·a/(1 − r·a)` through its first three nodes. Diffusion
`D = d₀·p·(m₀/m)²·(c_p/c_p0)`, `d₀` = 0.58 W m⁻² K⁻¹ (rotators [162]) or 3.10 (star-locked, HEXTOR's
THAI calibration), without HEXTOR's rotation term. Surface: HEXTOR's ice ramp (273.15 → 263.15 K) for
sea ice and, to keep the steady state continuous, for snow on land and the cloud rule too; ocean Fresnel
albedo by zenith [155]; snow and blue-ice broadband albedos for the host's spectrum (Shields et al. 2013
Table 2, bare surface [159]), sea ice their midpoint; bare land the planet's surface materials of the
moment (§6.7.2, with the history's time under liquid water and its air's oxidation), each a measured
spectrum weighted by the host's blackbody (`reflectance.broadband`; held at its edge values outside
0.35–2.5 µm). Clouds (water worlds only): albedo `−0.078 + 0.65z` [162], cover 0.3388 and longwave effect
21.04 W m⁻² fitted to present Earth (288 K, Bond albedo 0.306 [81]), with Earth's land built by the same
rules from its catalog composition and 4.4 Gyr of liquid water (Wilde et al. 2001 [175]). The longwave
effect is capped at 10% of mean incident stellar power so it vanishes in the dark. The coldest-season
profile keeps the analytic seasonal swing (§6.4.3) below the balance's annual mean.

4.12.6 *Catalog planets.* Catalog TE and SE planets with neither a measured atmosphere nor a measured
rotation run the same history around their catalogued host, and their atmosphere, albedo, rotation, tilt
and lock are marked estimated.

4.12.7 *Calibration.* `tools/calibrate_hot_rocks.py` runs the history for every planet in
`calibration/rocky-thermal-emission.csv` (JWST and Spitzer secondary-eclipse dayside temperatures; each
row cites its paper) and for Venus, Earth and Mars, and reports predicted against measured values and a
log-likelihood. It scores the priors; nothing is fitted to it.

4.12.8 *Not modelled yet:* seafloor weathering, stagnant-lid outgassing, declining interior heat,
carbonate decomposition on hot surfaces, small impactors' cumulative erosion, volatiles of rocky and
metallic impactors, cometary water, H₂ and CH₄.

4.12.9 *Known weak spots* (the least certain climate outcomes, in order of how often the audit meets them):
- *Humidity.* Every table OLR assumes a troposphere at 80% relative humidity (the legacy Sun table:
  saturated), whatever water the planet has. Desert and dry-but-not-airless planets are therefore given
  a water-vapour greenhouse they may not hold, and the thick-air extension carries that humidity into
  the deep column it adds.
- *Steam.* Any steam in the air sends the climate to the grey model (§6.4.1): an Eddington greenhouse with
  a water-vapour term fitted at 288 K, a fixed 0.7 steam-deck albedo, and absorbers linear in pressure.
  The runaway's onset comes from Kopparapu et al.'s flux limits [34], not from this model, but the
  temperature of a steam atmosphere, and so when it boils or rains out after an impact, a hot greenhouse
  or the end of a runaway, rests on it.
- *Dry Venus-like air.* Dry CO₂-dominated air deeper than 20 bar also stays on the grey model, whose
  absorbers are calibrated on one planet (Venus, with its 0.75 deck albedo from the acid clouds) and grow
  linearly with pressure. The tables cannot stand in (CO₂ ≤ 50%, no acid clouds; extended to Venus they
  give 511 K against its 735 K), so hundreds of bar of CO₂ at fluxes far from Venus's are extrapolations.
- The thick-air extension (§4.12.5) adds no absorption of starlight in the column below the tables, and
  CO₂ above half the air is evaluated at the tables' 50% edge, understating its warming (relevant to the
  frozen planets whose limit cycles end at tens of bar of CO₂).
- *Surface minerals.* Bare land's albedo comes from the surface materials (§6.7.2). Sulfur, tholin and ice
  scales each rest on one measured body (Mars, Titan, Europa), not on a cross-body relation; Io's sulfur
  cover is a design choice. Mixing sulfur and carbon by mass assumes equal grain sizes, so fine graphite
  darkens less here than Hapke's cross-section weighting would make it (the grains' sizes are unmeasured).
  The bulk sulfur, carbon, ice and haze fractions themselves are procedural draws without a source, and
  the crust rules' rework rate (one gigayear of liquid water) is a design choice.

4.13 **White-dwarf planets.** Generate the initial system around the main-sequence progenitor.
Remove orbits within the AGB engulfment reach: 1.5–2.8 AU for Earth-mass planets and 2.6–5 AU
for Jupiter-mass planets across 1–5 M☉ (Mustill & Villaver [185] §VI). Birth mass stands in for
AGB-entry mass; interpolate in log stellar and planet mass and hold endpoints outside the
grid. Eccentricity effects are omitted. Remaining orbits and belts expand by `M_initial/M_final`
([185] eq. 9). The model omits nonadiabatic losses and later scattering.

White-dwarf mass follows the central initial–final relation [142], extended at the endpoints.
Procedural white dwarfs cool on the thick-hydrogen tracks [187]. Catalogued stars keep their
stellar properties and known planets. Generated planets require a single-star progenitor consistent
with the catalog mass and system age. Rocky climate sees the progenitor at the original distance,
then the cooling white dwarf at the expanded distance (normalized to the present catalog light).
Giant-phase irradiation and white-dwarf XUV are omitted.
MOA-2010-BLG-477 [190] shows a wider survivor. Close planets such as WD 1856+534 b [191] need
another channel. Debris accretion [189] is not a planet occurrence measurement.

## 5. Encounter history (`history.roll_events`)

Procedural planets roll their history before assembly, because impacts change spin (§5.6) and seed
surface basins (§6.4.7). Catalog planets use the published history instead (§9.4).

5.1 **Vagrant target** (`generate.vagrant_target`). Every body becomes a `Target` for the shared vagrant
reservoir: mass, radius, density, orbital speed `√(GM★/a)`, `d_eq`, age, local stellar density, parent
escape speed at the moon's orbit (moons), reservoir scale `(M★/M☉)^0.3/√L` (disk mass ∝ M★, disk radius
∝ M★^0.7, evaluated at d ∝ √L [5]), and `inside_disk = a ≤ 50·(M★/M☉)^0.7` AU. The 50 AU disk edge is
design choice calibrated on the Kuiper cliff [5]. Focusing factor `1 + v_esc²/v∞²` [53].

5.2 **Giant impacts** (embryo collisions, a population separate from vagrants): Poisson with mean
SI 1.0, TE 1.5, SE 1.5, CT 0.5, IG 1.0, GG 0.3, AB 0; impactor/planet mass ratio `logU`: rocky
0.005–0.3, IG 0.005–0.2, GG 0.001–0.03; time `logU(5, 150)` Myr [58, 66]. Rates and ratio ranges are
`[TODO - find source for giant-impact counts per planet type and impactor mass ratios]`.

5.3 **Whole captures** (`bombardment.sample_binary_captures`): sample the non-colliding annulus
between the component's Roche/surface limit and its binary breakup distance, inside `0.4 r_H`.
Draw speed from a Maxwell distribution weighted by encounter flux and gravitational focusing.
An isotropic exchange impulse can bind one component only if the resulting periapsis clears the
inner limit and the apoapsis fits inside `0.4 r_H`. Store the resulting semimajor axis and
eccentricity before any disruptive circularization (§7.2.3). Ordinary irregulars use the
background flyby reservoir and span `6×10¹⁹ kg` to below `10²² kg` (rocky hosts stop at `2×10²¹ kg`).
The `1.86×10⁻⁹` encounter scale remains an uncalibrated prior, not a Triton occurrence rate.

The massive channel instead models `10²²–3×10²² kg` incoming components at an ice giant
beyond the snow line and inside the disk during its first 100 Myr. The reference population is
the 12.4 Earth-mass disk of [Vokrouhlický et al. 2008](https://doi.org/10.1088/0004-6256/136/4/1463),
§2.3, with a 50 km break and differential diameter exponents 4.5 and 2.8. Count systems by the
total mass of both members, apply the [HST observed system binary fraction](https://doi.org/10.3847/PSJ/ad3f19)
of 42/198, then apply run 1's 615,985 Neptune Hill-sphere entries per 3,583 simulated starting
objects. Those are repeatable entries, not unique visitors; the run is post-planet-crossing and is
used as a proxy for cold-disk exposure, not a direct measurement of it. The same reference supply
applies to all eligible ice giants. Thin Hill entries by the velocity-weighted ratio of breakup
annulus to Hill cross section before drawing exchanges. The cold mean speed is still `0.05` times
the local orbital speed, and both channels use a representative 3:1 companion and separation of
five incoming-component diameters [63]. See the [capture-rate audit](docs/research/capture-rate-audit.md).

5.4 **Partial captures** (rocky only) inside the Roche limit `2.44·(ρ_planet/ρ_sat)^⅓·R` [53]:
masses 10¹⁶–10¹⁹ kg, efficiency `7.6×10⁻⁵·(10.8 km s⁻¹/v∞)²`, calibrated to Mars (~0.3 events) [67].

5.5 **Internal events.**

5.5.1 Moon loss (GG): probability `1 − clamp(M/M_Jup, 0.25, 0.9)` at `U(1, 10)` Myr: without an inner
disk cavity, migrating moons fall in and the last survives [60, 61]. The mass dependence is `[TODO - find
source for moon-loss probability versus giant mass]`.

5.5.2 Destabilization (GG, IG): Poisson mean `0.1·age/4600 Myr`, time `U(age − 1000, age)` Myr: a
mid-sized moon torn apart [86]. The rate is `[TODO - find source for the satellite destabilization
rate]`.

5.5.3 Near encounters with massive wanderers: Poisson mean from the flyby rate of stars (0.1 pc⁻³ [9])
plus 20 rogue planets per star [80] at 40 km s⁻¹ through `0.3·r_H`, over the system age. The 40 km s⁻¹
speed and 0.3 r_H stripping depth are `[TODO - find source for flyby speed and moon-stripping depth]`.

5.6 **Impacts change the spin** (`history.apply_impacts_to_spin`). Each giant impact adds an isotropic
kick `m_imp·v_esc·R·√U` to `Iω`; the vector sum sets the period and pole, with spin capped at the
spherical breakup rate. Tides act between impacts, so a late hit can knock a body out of synchronism.
The crater population does not supply a separate net spin torque.

## 6. Assembly (`generate.assemble`)

6.1 **Shared fields.** Final equilibrium temperature with the settled albedo [87]; surface gravity
`GM/R²`; escape speed; view seed (§0.2). A body is a giant if its type is GG/IG or its atmosphere is
H₂/He.

6.2 **Giants: thermal state** (`giants.derive_giant`).

6.2.1 Sudarsky class by `T_eq` [40]: I < 150 K (ammonia clouds), II < 350 K (water clouds), III < 800 K
(cloudless), IV < 1400 K (alkali, cloudless), V ≥ 1400 K (silicate clouds).

6.2.2 Methane absorption: `has_methane × smoothstep(80 K → 40 K, T_eq) × (1.0 IG, 0.6 GG)`.
`[TODO - find source for the methane-colour temperature transition and ice-giant factor]`.

6.2.3 Internal temperature `100 K·(M/M_Jup)^0.3·(age/4.6 Gyr)^−0.3·U(0.6, 1.35)`. This is a
heuristic, not a fit to giant-planet cooling tracks. The Sol exam checks its predicted intrinsic
flux in W/m² against Solar System energy budgets (§10.2). `[TODO - find source for the giant
cooling-law exponents and spread]`.

6.2.4 Effective temperature `T_eff = (T_eq⁴ + T_int⁴)^¼` [50].

6.3 **Giants: structure and weather.**

6.3.1 Structure (`derive_giant_structure`): μ = 2.3; 1-bar temperature `1.33·T_eff` (simplified
conversion checked in §10.2); scale height `kT/(μ m_H g)`; upper atmosphere `H·ln 10⁶` (1 bar to 1 µbar).
Gas giants: metallic-hydrogen transition at 150 GPa [52], depth from an n = 1 polytrope with central
pressure `P_c = πGM²/(8R⁴)`, solving `sin ξ/ξ = √(P/P_c)` by bisection, fraction `ξ/π` [50]. Core
`clamp(10 + 8·(1 − M/M_Jup), 10, 18)` M⊕ at 8000 kg m⁻³ [50]. Ice giants: ionic water ocean below 0.80 R
at 100 GPa, core 0.12 M at 5500 kg m⁻³ [51]. `[TODO - find a pressure–temperature profile to
replace the fixed 1-bar conversion and isothermal thickness; calibrate giant core-mass priors]`.

6.3.2 Bands (weather stream `(view_seed, "giant-weather")`): heat ratio `min(1, (T_int/T_eff)⁴)`;
star-locked giants get a day–night factor `smoothstep(400 → 1400 K)` of the external temperature [48].
Wind `logU(60, 350) m s⁻¹ × (1 + 7·daynight)`; Rhines length `√(U/β)` at 45° latitude with
`β = 2Ω cos 45°/R`; band count `clamp(2R/L_R, 2, 40)` [47]. Contrast `U(0.12, 0.75)·(0.45 + 0.55√heat)`
(×0.3 for classes III–IV); waviness `U(0.1, 0.65)·(1 + 0.4·daynight)`. `[TODO - find source for the wind
prior, day–night wind factor and band contrast/waviness ranges]`.

6.3.3 Colour: class swatches (I cream, II white, III blue, IV dark, V tan) whitened toward 0.94 by
`U(0, 0.45)`, blended toward methane cyan by the methane absorption [49], then toward orange aerosol by
`U(0, 0.4)·haze·(1 − methane)`. Equatorial belt (always for day–night giants, else 35%); vortices 0–4
(70%·(1 − 0.6·daynight)), latitude ±12–62°, radius up to `45°/√bands`. `[TODO - find source for giant
colour swatches, belt and vortex priors]`.

6.3.4 Giant climate: `derive_climate` with surface temperature fixed at the 1-bar temperature and zero
greenhouse; no water, ice, frost or melt fractions.

6.4 **Solids: climate** (`climate.derive_climate`).

6.4.1 Greenhouse optical depth: dry `τ = P·k` with k per bar: CO₂ 1.5, N₂/O₂ and N₂ 0.2, N₂/CH₄ 0.45,
H₂O 1.5, SO₂ 1.0, H₂/He 1.0, O₂ 0.2. Water-vapour feedback for wet planets (`wet = min(1, water/0.5)`,
skipped below 0.02 or below the 6.12 mbar triple point): iterate 30× `T = T_eq(1 + 0.75τ)^¼`,
`τ = τ_dry + min(10, 0.64·wet·exp(½·4895·(1/288 − 1/T)))` (half-strength Clausius–Clapeyron) [87].
Mean surface temperature `T_s = T_eq(1 + 0.75τ)^¼`, grey Eddington [87]. Earth calibration gives ~288 K
[81]. `[TODO - find source for the absorber table, 0.64 normalization and half-strength feedback]`.

6.4.2 Heat redistribution `P/(1 + P)` (P in bar). `[TODO - find source for the pressure-redistribution
law]`.

6.4.3 Temperature profile, 5° steps. Rotators: 24 seasons; declination `sin δ = sin ε·sin(2πk/24)`
(ε = obliquity folded to ≤ 90°); daily-mean insolation `(h₀ sin φ sin δ + cos φ cos δ sin h₀)/π` [87];
`T(φ) = max(25 K, T_s·4^¼·((1 − r)q + r/4)^¼)`. Annual profile = seasonal mean; coldest = seasonal
minimum. Star-locked bodies: profile over stellar angle 0–180°,
`((1 − r)max(cos θ, 0) + r/4)^¼`, normalized to the mean `T⁴`. Area fractions integrate exactly over the
sphere (`sin`/`cos` bands, linear interpolation inside steps); fractions below 0.001 count as absent.
`[TODO - find source for the 25 K night floor]`.

6.4.4 Water: boiling point `1/(1/373.15 − ln(P/1.01325)/4895)` K [87]; ocean fraction =
`water × area(273.15 K < T < T_boil)`. For ice, the water inventory fills the coldest part of the
annual profile below 273.15 K above the triple point, 198 K in thin atmospheres [41, 42], or 110 K
on airless bodies [43, 110]; solve the ice line by bisection. The airless number is a lunar
cold-trap anchor: Hayne et al. require the **maximum** temperature to stay below 110 K, whereas this
generator uses its annual profile. The threshold alone does not predict ice-bearing area.
`[TODO - find support for the 198 K thin-atmosphere threshold and model airless ice survival with
time-dependent temperatures]`. Phase: liquid+ice, liquid, ice or vapor.

6.4.5 CO₂ frost (CO₂ atmospheres): frost point `1/(1/194.7 − ln(P/1.01325)/3031)` K [87]; seasonal cap =
coldest-season area below it.

6.4.6 Rock melt: annual-profile area above 1150 K. This is a procedural melt threshold, not a
measured universal basalt solidus. Terrestrial mantle melting calculations depend on pressure,
water content, and mineralogy [111]. `[TODO - choose a crust composition and pressure-dependent
solidus model for the generated worlds]`.

6.4.7 Sky: cloud regime by atmosphere: thin CO₂ dust 0.12±0.08, thick CO₂ sulfuric acid 1, N₂/O₂ water
0.55±0.15, N₂ water 0.35±0.15 (none without ocean), N₂/CH₄ organic haze 1, steam 1, SO₂ 0.1±0.05;
water clouds over dry worlds 5–15%. Solar System anchors [81]; `[TODO - find source for the cloud
regime table and coverages]`.

6.5 **Solids: tides and resurfacing.**

6.5.1 Tidal heating relative to Io (moons): `(M_p/M_Jup)^2.5·(R/R_Io)^5·(a_Io/a)^7.5`. For a
synchronously rotating satellite with small eccentricity and negligible obliquity, Wisdom [108],
Eq. (1), gives power `P = (21/2)(k₂/Q)·G·M_p²·n·R⁵·e²/a⁶`. Substituting
`n ≈ √(G·M_p/a³)` yields the exponents in the generator if `e` and `k₂/Q` are held equal to Io's
in the ratio. The code omits those factors, so this is a **relative power proxy**, not a
prediction of an individual moon's tidal power or heat flux.

6.5.2 Resurfacing `= clamp(max(tidal (×50 if icy), 2·melt, 0.6·min(1, ocean/0.1), internal), 0, 1)`
with internal `= 1 − clamp(1.3 − 0.35·log₁₀(M/M_Moon), 0, 1)`: larger bodies stay active longer [29, 30].
`[TODO - find source for the resurfacing coefficients and icy tidal response]`.

6.6 **Solids: bombardment** (`bombardment.bombard`, stream `(view_seed, "bombardment")`).

6.6.1 Chronology: `N(≥1 km) = 5.44×10⁻¹⁴(e^(6.93T) − 1) + 8.38×10⁻⁴·T` per km² [73]: an early
component with a 144 Myr e-folding and a constant tail, normalized to the Moon over 4.5 Gyr.

6.6.2 Calibration: the Moon has ~43 basins ≥ 300 km [74]. Crater sizes follow `N(>D) ∝ D⁻²`, so impactor
sizes follow `N(>L) ∝ L^−1.763` through `D ∝ L^0.78·…` and the complex-crater exponent 1.13 [75].

6.6.3 Sources (per `Target`): disk flux `max(d_eq, 0.05)^−0.5` [78]; local reservoir inner (< 3 AU
`d_eq`, rocky/metallic/carbonaceous 0.6/0.15/0.25, 1000 km cap) or outer (icy/organic/rocky
0.65/0.25/0.1, 3000 km cap), each with 15% from the other side. Streams: native (early share), local
reservoir (69% of tail), comets (30% of tail, × stellar density), interstellar (1% of tail, × stellar
density, 10 km cap [79]). v∞ = 0.45 v_orb (disk), 1.2 v_orb (comets), 26 km s⁻¹ (interstellar [79]).
Densities R 2700, M 5300, O 1700, I 1000 kg m⁻³ [81]. `[TODO - find source for the comet and
interstellar tail shares, v∞ fractions, reservoir mixtures and size caps]`.

The late streams come from the system's belts (§3.7): local reservoir × the local belt's mass relative
to Sol's (the inner belt below `d_eq` 3 AU, the outer belt beyond), comets × the outer belt's relative
mass. A system without an inner belt sends its inner bodies no local vagrants after the early era. The
early native stream is the leftover disk, not a belt, and is unscaled. Sol's belts are the unit, so the
lunar calibration holds.

6.6.4 Expected passes inside radius r between sizes: `(r/R_Moon)²·focusing·43·[(L_min/L₃₀₀)^−1.763 −
(L_cap/L₃₀₀)^−1.763]·share`, with L₃₀₀ the impactor making a 300 km lunar crater. Counts are Poisson;
diameters from the truncated power law; mass `πρL³/6`; early times exponential, tail uniform.

6.6.5 Crater scaling [75, 76]: transient = min(gravity regime
`1.161(ρ_i/ρ_t)^⅓ L^0.78 v^0.44 g^−0.22 sin^⅓45°`, strength regime
`L(ρ_i/ρ_t)^⅓(ρ_t v²/Y)^0.275`), Y = 10⁷ Pa rock, 10⁶ Pa ice; final 1.25× transient below the
simple–complex transition `3.2 km·(9.8/g)`, else `1.17·D_t^1.13/D_c^0.13`.

6.6.6 Global resets: an impact whose crater reaches a hemisphere (πR) or whose specific energy exceeds
Benz–Asphaug `Q*_D` [77] (rock and ice constants) resets the surface clock. `bombard` walks each stream
largest-first as a Poisson process, resolving every possibly-resetting impact before the retained
basins, so resets are exact with bounded work (≤ 300 sampled impacts, basins ≥ 8% of the diameter).

6.6.7 Survival: a basin of age t survives with probability `exp(−t·resurfacing/300 Myr)` (Earth's ocean
floors recycle in ~200 Myr [29]); the eight largest survivors are kept. Placement uniform on the sphere;
rings `min(4, 1 + ⌊log₂(D/300 km)⌋)`. Fill: lava if melt; water or ice if ocean (frozen below 273.15 K);
ice on icy bodies; mare basalt while volcanism lasts (`1500 Myr·R/R_Moon`, none under 400 km or for ice,
forever above 0.3 Io tidal heating) with probability `0.5(1 − t/t_volc)`. Icy basins relax flat while the
shell is warm (`1000 Myr·(R/R_Ganymede)²`, forever above 0.01 Io). Embryo impacts from §5.2 enter the
same scaling. Crater density integrates the chronology over 60 bins after the last reset, damped by
resurfacing and by atmosphere (`exp(−3P)`). `[TODO - find source for the 300 Myr resurfacing timescale,
volcanic lifetime, mare-fill probability and ice-relaxation lifetime]`.

6.7 **Solids: surface** (`surface.cover_materials`, `surface.crust_rocks` and `assemble`).

6.7.1 Oxidizing if the atmosphere is CO₂, N₂/O₂, H₂O, SO₂ or O₂, or water cover > 0.01.

6.7.2 Areas. On bodies colder than 150 K a tholin coat covers `min(1, 0.91·(carbon + haze))` of the
surface (scaled so the catalog's Titan, 0.9, gets the 65% organic plains plus 17% dunes of Lopes et al.
2020 [181]), and water ice shows through `min(1, 1.125·ice)` of the rest (Europa, 0.8, is water ice but for
salts modelled at up to 10%: King, Fletcher & Ligier 2022 [182]). Neither scale has a cross-body source:
Ceres hides its ice and Pluto's is patchy, so each rests on one body, as the sulfur scale does on Mars.
Native sulfur and SO₂ frost cover what those leave on Io-class tidally heated bodies (`min(1, tidal)`; how
much of Io they cover is unmeasured: Douté et al. 2001 [184]). Bare rock is the rest. Bulk iron does not reach the surface:
Mercury, with the largest core, shows 1–2 wt% surface iron (Weider et al. 2014 [183]), which its rocks
already hold; only a bare core fragment (the metallic variety) shows metal. Sulfur and carbon are minerals
mixed through the rock, by mass (`surface.admixture`): surface sulfur is `0.264·sulfur` by mass, so the
catalog's Mars (0.1) holds Gusev soil's 6.61 wt% SO₃, ≈2.64 wt% S (Gellert et al. 2006 [177], Table 2),
and the procedural range 0–0.2 reaches 5.3 wt%, bracketing Mercury's 1.5–4 wt% (Nittler et al. 2011
[178]); as gypsum on oxidizing surfaces and iron sulfide on reducing ones. On warm bodies the carbon and
organic-haze fractions are the rock's carbon by mass, as graphite (carbon planets: Bond et al. 2010 [179]
§4; Mercury's darkest terrain: Peplowski et al. 2016 [180]), with carbon black's spectrum standing in. The
minerals mix like the rock's own (§4.12.5); weighting by mass rather than by optical cross-section
understates how much fine graphite darkens rock. The rock is of Hu, Ehlmann & Seager's surface types [169]:
basaltic, the secondary crust of ~10% mantle melt (their §V.4; Mansfield et al. 2019 [176] §4.1.2);
ultramafic where the surface is molten or tidal heating is Io's or more (>30% melt, Mansfield §4.1.2);
liquid water reworks basalt into clay (weathering) and granitoid (water-assisted remelting, Hu §V.4), half
each, linearly over its first gigayear (design choice: the rate is unmeasured beyond Earth); on oxidizing
surfaces the basalt left unworked is Fe-oxidized (Hu §V.4, Mars). The time liquid is the volatile
history's (§4.12); bodies without one count their age if water is liquid now. No vegetation enters the
land: the biosphere layer changes the air, not the ground's albedo.

6.7.3 Colours: each material with a measured spectrum carries its sRGB (`reflectance.colour`, §4.12.5);
renderers mix them by area and tint by the host's light. Tholins keep a palette colour (no spectrum).

6.7.4 Basin fraction = water cover if > 0.01, else `U(0.1, 0.4)·(1 − ice)`; relief
`clamp((9.81/g)^0.35, 0.5, 3)`; biosphere iff N₂/O₂ and ocean > 0.01 (design choice); max basin πR.
`[TODO - find source for the dry basin fraction and relief scaling]`.

6.8 **Illumination** (`orbits.py`): irradiance `L·3.828×10²⁶ W/(4πa²)` and Earth ratio [81]; stellar
angular diameter `2·asin(R★/a)`; dark-side terminator width = stellar angular radius plus the
spherical horizon dip `acos(R/(R + h))`, where `h = H·min(ln(1 + 10P), 6)` is the heuristic scattering
height. Airless bodies have no scattering layer. This is geometric reach, not a radiative-transfer
prediction. Planetshine (moons) `A_p·(R_p/a)²·⅔` (Lambert sphere [87]);
subsolar latitude at epoch `asin(sin ε·cos(λ★ − λ_pole))`, λ★ = heliocentric longitude + 180°.
`[TODO - find source for the twilight scattering-height cap]`.

6.9 **Planet type as an output.** `classified_planet_type` replaces the drawn type: SI, TE and SE are
reclassified by mass, TE below 2 M⊕ and SE at or above, the terrestrial–Neptunian transition [85];
other types keep their drawn code.

## 7. Satellite plan and rings (`history.plan_satellites`)

7.1 **Native moons** (GG, IG): total mass `M·logU(5×10⁻⁵, 3×10⁻⁴)` [57].

7.1.1 Without moon loss: Poisson mean 4 (GG) or 3.5 (IG), preserving the previous mean candidate
count without its minimum or maximum. Moons split the budget with weights `U(0.4 GG/0.2 IG, 1)`, first at
`U(5, 7)` planet radii, spacing × `U(1.4, 1.8)` [56, 61].

7.1.2 After moon loss: one survivor at 15–25 radii with 85–98% of the mass, plus a Poisson draw of
mean 4 ring-spawned moons at 3–12 radii with `logU(3×10⁻⁴, 0.03)` of the budget [60], limited by remaining mass.

7.1.3 Moons under 6×10¹⁹ kg (~200 km) are dropped. `[TODO - find source for native moon counts,
spacing and mass weights]`.
The Sol exam compares median adjacent period ratios and separations in mutual Hill radii
against the Galilean and five major Uranian moons. The catalog uses
[JPL mean elements](https://ssd.jpl.nasa.gov/sats/elem/) and
[physical parameters](https://ssd.jpl.nasa.gov/sats/phys_par/) for Ariel and Umbriel.
These are Solar System benchmarks, not a universal spacing prior.

7.2 **Events rewrite the system** in time order:

7.2.1 Rocky giant impact with ratio ≥ 0.02: 60% chance of one impact-debris moon at 10–60 radii with
`U(0.02, 0.15)` of the impactor mass, replacing older debris moons [58].

7.2.2 Ice-giant giant impact: replace native moons with a Poisson draw of mean 4 from an impact disk of
`M·logU(3×10⁻⁵, 1.5×10⁻⁴)` at 5–8 radii, spacing × `U(1.4, 1.9)` [62, 66]; 50% chance of a dust ring.

7.2.3 A primordial exchange that brings in a body ≥ half the native moon mass is disruptive 70%
of the time. It circularizes inward retrograde at 10–20 radii, inclination 140–170°, wrecking the
native moons but retaining prior captures. A Poisson draw of mean 2.5 re-accreted moonlets at
2.2–5 radii (limited by destroyed moon mass) and a dust ring follow. Tidal melting ends
`logU(100, 1000)` Myr later [63, 69, 70]. A non-disruptive
capture retains its calculated semimajor axis and eccentricity; the orientation prior remains
40% retrograde [64]. Ordinary irregular captures do not invoke this disruption model.

7.2.4 Partial capture: 1–2 debris moons at 2–7 radii, replacing older debris [67].

7.2.5 Near encounter: 30% chance to strip one moon beyond `0.2·r_H` [54].

7.2.6 Destabilization: one mid-sized moon (never the largest or a captured one) becomes an ice ring of
`U(0.01, 0.2)` of its mass [86].

7.2.7 Finally moons beyond `0.4·r_H` are lost [54], with no count cap on survivors. `[TODO - find source for
capture/disruption probabilities, the 0.2 r_H stripping zone and debris-moon distances]`.

7.3 **Rings** (`make_rings`): outer edge at the Roche limit `2.44·(ρ_p/ρ_ring)^⅓` [53], inner edge
`min(0.6·outer, 1.1 + 0.2(outer − 1.1))`; optical depth = mass/area/400 kg m⁻² (Saturn: 1.5×10¹⁹ kg over
4×10¹⁶ m² at τ ≈ 1 [68]); albedo darkens from pristine (ice 0.6, rock 0.15, dust 0.1) toward 0.05 with a
1 Gyr pollution timescale [68]; ice rings warmer than 150 K keep only 10% rock. The most visible ring
(τ·albedo) is kept. `[TODO - find source for the ring inner edge, pollution timescale and 150 K
sublimation limit]`.

7.4 **Resonance gaps** (`with_resonance_gaps`): each moon clears gaps at inner Lindblad resonances
`a·(q/p)^⅔` for 2:1, 3:2, 3:1, 4:3 [53], width `min(0.12, 0.08·(m/M/6.6×10⁻⁸)^⅓)` planet radii scaled
from Mimas and the Cassini Division [68]; four widest-and-deepest kept.

## 8. Moons (`generate.generate_moon`)

8.1 Each planned moon gets a child stream `planet/moonN` and the planned orbit; names are the planet's
plus a Roman numeral.

8.2 Variety: planned (captures keep their reservoir's variety) or `pg.generate_moon_variety_by_parent`;
composition by variety (metallic M: iron `U(0.6, 0.95)`). Mass: planned or `pg.generate_moon_size`;
density from composition (§4.4.3); radius from density. `[TODO - find source for moon variety and size
tables]`.

8.3 Atmosphere: organic moons 50%, terrestrial 30% chance of N₂/CH₄ or N₂ if Jeans retention holds
(Titan [81]); `[TODO - find source for moon atmosphere chances]`.

8.4 Orbit around the planet: Kepler period [53], eccentricity Rayleigh σ = 0.01 capped 0.3 unless
planned. Generated native, ring-spawned and debris moons scatter by `|N(0, 1°)|` about the circular
[Laplace plane](https://doi.org/10.1088/0004-6256/137/3/3706), with a uniform node in that frame.
The planet's rotational bulge aligns close orbits with its equator; stellar tides align distant
orbits with the planet's orbital plane. Inclination and node are stored in the system frame.
Estimate the bulge using [the first-order hydrostatic relation](https://doi.org/10.1088/0004-637X/698/2/1778)
`J₂ = k₂ Ω² R³/(3GM)`, with fluid Love number proxies 0.5 for gas giants, 0.4 for ice giants and
0.9 for solid planets. This estimates an orientation, not secular stability: it neglects massive
satellite perturbations and does not resolve the unstable transition at high obliquity. Catalog
orbits and captured-moon inclination draws are unchanged. Initial spin is log-normal around 10 h;
the parent's torque (§4.9) acts from formation or capture to the present, at the current
semimajor axis. Native moons and catalog moons without a formation date use the system age.

8.5 The moon runs the full assembly (§6), with tidal heating from its parent and, for disruptive
captures, a surface clock that starts when tidal melting ended (Triton [69, 70, 71]).

8.6 Dwarf planets (`generate_dwarf_planet`) have moon-like composition but orbit the star and are
typed DW. Procedural members use the belt orbit in §3.7.5; catalog values retain their overrides.

## 9. Catalog systems (`catalog.py`)

9.1 `load_catalog` reads `data/milkyway-v005.xml`, the project's catalog of real systems, with Sol's
values from the NASA fact sheet [81]. Stars take XML temperature, mass, radius and
luminosity (defaults: Sun); coordinates give the galactic setting (§1.3.5).

9.2 Every XML value overrides its draw in §4–§8; absent values are drawn with the same functions and
recorded in `Body.estimated`. Unknown distances use the §3.3–3.4 ladder.

9.3 Mercury–Pluto and Ceres use J2000 orbital elements [55]. Mars's water coverage is 0.017: its polar
layered deposits [44, 45, 46].

9.4 Published histories replace rolled ones: Earth's Theia impact (60 Myr, 0.1 M⊕) [58]; Uranus's
tipping impact (20 Myr, 2 M⊕) [66].

9.5 Real moons keep catalog values with literature origins: Moon impact debris [58]; Galileans native
[56, 61]; Jovian irregulars captured [64]; Titan native [60]; Uranian moons impact debris [62];
Triton captured [63] with a 4550 Myr tidal-melt reset [69, 70, 71]; Charon impact debris [59, 72].
Rings are catalog values for Saturn (with Cassini Division and Encke Gap), Jupiter, Uranus and Neptune
[68, 81].

9.6 `data/real-stars.csv` and `data/real-planets.csv` are the offline output of
`python -m galactic.realstars build`; their sources and cross-match rules are in `REAL-STARS.md`.
`generate_system_for(RealStar)` uses the measured star and creates one catalog body per archive planet.

9.7 Supplied mass, radius, semi-major axis, period and eccentricity override draws exactly. Missing
mass and radius use §4.2 and §4.4 and remain marked estimated. A missing semi-major axis is derived from
the supplied period and stellar mass; if both are absent it is drawn within the scaled disk.

9.8 A radial-velocity `M sin i` mass is divided by a deterministic isotropic `sin i` draw, capped at
`sin i = 0.2`; the correction is marked estimated. Planet type follows catalog mass/radius: TE below
2 M⊕, SE above, IG through 0.41 Jupiter masses, then GG [85].

9.9 The ordinary generated architecture fills observational gaps. A generated fill-in is retained only
when it lies at least ten mutual Hill radii from every known planet. For catalog giants, generated
fill-ins whose periapsis is inside `1.2 R★` are also dropped; known planets are never dropped.

9.10 Components of catalog multiple stars remain separate systems. Components that share a catalog name
take their component letter (`GJ 820 A`, `GJ 820 B`), and their planets are named after it. Catalog
white dwarfs use measured stellar properties and the ordinary planet generator; binary dynamics and a
dedicated remnant-survival prior are not yet modeled.

9.11 Sol's belts are measured: the main belt between Jupiter's 4:1 and 2:1 resonances (2.06–3.28 AU,
4.0×10⁻⁴ M⊕) and the Kuiper belt at 30–50 AU (0.0197 M⊕ [129], `f = 10⁻⁷` [130]), named Asteroid Belt
and Kuiper Belt. Other XML stars get §3.7 belts from their catalog planets. Real stars get them from
their known planets plus every generated orbit; a fill-in later dropped for crowding a known planet
sits beside that planet, so the giant-and-gap test barely changes.

## 10. The Sol exam (`exam.py`)

10.1 For each Solar System planet and seven major moons, 200 draws are generated at the real orbit:
**open-book** (the real type supplied) and **closed-book** (type drawn from the star and distance).
Moon draws roll a fresh parent history and satellite plan and build the planned moon nearest the real
orbit. Triton is omitted from the individual moon exam: draws do not condition on a rare, massive
capture. Neptune's satellite architecture remains graded; the capture-rate question stays open
in [Science TODO](SCIENCE-TODO.md) §5.3.

10.2 Each draw is scored on mass, radius, density, atmosphere kind, pressure and largest live
basin; where a yardstick is available it also gets a bolometric Bond albedo grade. Planets are also
graded on temperature, rotation, tilt, major-moon count, largest-moon share, moon/planet
mass ratio, massive rings and retrograde majors. Planet temperature references come from NASA fact
sheets [81]. Moon temperatures are excluded: the nominal climate temperature (`surface_temperature_k`,
§6.4) is not comparable to the heterogeneous observational temperature yardsticks.

The albedo grade compares the fraction of incident sunlight reflected in all directions and
wavelengths. It does not use the XML catalog's unlabeled albedos or change the catalog or generator's
albedo model. Values come from the [NASA fact sheets][fact] for Mercury, Venus, Earth, Mars, Uranus,
Neptune and Luna, and from Cassini-era measurements for [Jupiter][jba], [Saturn][sba], [Titan][tba]
(2017), and [Enceladus][eba]. Io uses [Simonelli et al. (2001)][iba]; Europa, Ganymede and Callisto
use bolometric values compiled in the [Cassini CIRS final report][cirs].

Open-book giants also receive an **intrinsic heat flux** grade, using `σ T_int⁴` rather than
`σ T_eff⁴` (which would count reradiated sunlight). This grade uses the central estimate of
global mean emitted thermal flux minus absorbed solar flux. The reference values in W/m²
are Jupiter `7.485 ± 0.163` [116] (Cassini, Table 1), Saturn `2.84 ± 0.20` [117] (orbit-averaged
Cassini analysis), Uranus `0.078 ± 0.018` [118] (orbit-averaged energy budget), and Neptune
`0.433 ± 0.046` [119] (Voyager). These are checks at Solar System ages, not a basis for inferring
a universal cooling law. Closed-book draws may not be giants, so they receive no heat grade.

The **1-bar conversion check** feeds observed outgoing effective temperatures into the fixed
multiplier. It does not fit the multiplier or change any grades. Reference `T_eff` values are
Jupiter 125.57 K [120], Saturn 96.67 K [121], Uranus 59.1 K [122], and Neptune 59.3 K [119].
The 1-bar yardsticks are the NASA fact-sheet values (165, 134, 76, and 72 K respectively) [81].
They describe a particular pressure level, not the temperature of a radiating blackbody or a solid
surface, and can vary with latitude, season, and retrieval assumptions. The same fact sheets give
0.1-bar reference temperatures of 112, 84, 53, and 55 K. These can test a future vertical profile;
the current isothermal thickness approximation does not predict that temperature drop.

[fact]: https://nssdc.gsfc.nasa.gov/planetary/factsheet/
[jba]: https://doi.org/10.1038/s41467-018-06107-2
[sba]: https://doi.org/10.1038/s41467-024-48969-9
[tba]: https://doi.org/10.1029/2021GL095356
[eba]: https://doi.org/10.1016/j.icarus.2023.115429
[iba]: https://doi.org/10.1029/2000JE001350
[cirs]: https://pds-rings.seti.org/cassini/report/Cassini%20Final%20Report%20-%20Volume%201%20-%20CIRS.pdf#page=102

10.3 Numeric grades are the real value's percentile in the ensemble: ok within 5–95%, edge within
1–99%, else miss. Categorical grades: ok if ≥ 25% of draws match, edge ≥ 5%. "Likeness" counts
draws that match mass (×2), radius (×1.25), atmosphere kind, type (closed book only), and
temperature (planets only, ±15%).
The report is `reports/sol-exam.md`.

10.4 The real-planet exam (`real_exam.py`) builds every committed archive planet with predicted moons
disabled and requires each supplied mass, radius and orbit value to propagate exactly. Missing values
must be marked estimated; `M sin i` values must receive the bounded inclination correction. Results are
in `reports/real-planets-exam.md`.
