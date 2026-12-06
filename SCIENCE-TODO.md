# Scientific bases to find

Generation steps that still lack a source in the literature. Each entry says what we generate and how,
then the observation that would found it. Section numbers point into [GENERATION.md](GENERATION.md),
where each step carries a matching `[TODO - find source for …]` marker. When a source is found, add it
to [bibliography.md](bibliography.md) with the next free number, cite it in GENERATION.md, and delete
the entry here. Feature work lives in [TODO.md](TODO.md).

Several questions may have no observed answer yet (exoplanet oxygen fractions, exomoon architectures,
ring darkening, giant vortex counts). For those, the best available basis is a model prediction or a
Solar System anchor; record which it is when citing.

## Galaxy (§1)

- We generate the galactic bulge with a weight of 40 relative to the disk. We need to know *What is
  the true observed ratio of bulge stars to disk stars, normalized at the solar radius?* [1.1]
- We generate spiral arms 0.4 kpc wide, anchored at 4 kpc with a 20° phase. We need to know *What is
  the true observed ratio of arm width to galactocentric radius, and where do the Milky Way's arms
  actually sit?* [1.1]
- We generate a molecular gas ring at 5 kpc. We need to know *What is the true observed ratio of gas
  density in the ring to gas density at the Sun?* [1.1]
- We generate a stellar disk that ends sharply at 20 kpc. We need to know *What is the true observed
  ratio of stars beyond the disk truncation to stars inside it?* [1.1]
- We generate the bulge with a 600 pc vertical scale height. We need to know *What is the true observed
  ratio of the bulge's vertical to radial scale?* [1.2.1]
- We generate gas as a 2 kpc-wide ring plus a 0.6-weighted 7 kpc exponential, with a 0.3/0.7
  arm-to-interarm contrast. We need to know *What is the true observed ratio of gas surface density in
  the arms to between the arms?* [1.2.3]
- We generate glowing emission nebulae with a 0.25 normalization on gas density to the power 1.4. We
  need to know *What is the true observed ratio of emission-nebula (H II region) area to total gas
  area?* [1.3.4]

## Stars (§2)

- We generate stellar masses up to a 120 M☉ cutoff. We need to know *What is the true observed ratio
  of stars above 100 M☉ to those of 10–100 M☉?* [2.3.3]
- We generate star ages uniformly over 10 Gyr, which assumes a constant star-formation rate. We need to
  know *What is the true observed ratio of disk stars by age bin (the Milky Way's star-formation
  history)?* [2.3.4]
- We generate no planets around stellar remnants. We need to know *What is the true observed ratio of
  white dwarfs with surviving planets to white dwarfs overall?* [2.4.6]

## System architecture (§3)

- We generate 1–6 planets for M dwarfs and 3–9 for other stars, uniformly. We need to know *What is
  the true observed ratio of systems by planet count, for each spectral class?* [3.2]
- We generate the innermost planet at 0.05–0.4 AU × √L. We need to know *What is the true observed
  ratio of innermost-planet distance to the dust-sublimation radius?* [3.3]
- We generate each next orbit at 1.4–2.2× the previous one. We need to know *What is the true observed
  ratio of adjacent planets' semi-major axes in multi-planet systems?* [3.4]

## Planet draws (§4)

- We generate planet types from fixed per-zone weights (e.g. TE .35, SE .45 at 0.5–1.5 AU). We need to
  know *What is the true observed ratio of planet types within each insolation zone?* [4.1.1]
- We generate mass log-uniformly within each type's range. We need to know *What is the true observed
  ratio of planets per mass interval within each planet type?* [4.2]
- We generate composition (iron, ice, sulfur, water, carbon, haze) uniformly within per-type ranges. We
  need to know *What is the true observed ratio of iron, ice, volatiles and carbon in each planet
  class?* [4.3]
- We generate rocky radii with 3% scatter at fixed mass and core fraction. We need to know *What is the
  true observed ratio of radius scatter to mean radius at fixed mass and core fraction?* [4.4.2]
- We generate small-body densities by adjusting for oceans and methane, then adding ±8–15% spread. We
  need to know *What is the true observed ratio of density scatter to mean density for small bodies
  of each type?* [4.4.3]
- We generate abiotic O₂ atmospheres on 30% of habitable-zone planets around M dwarfs. We need to know
  *What is the true observed ratio of M-dwarf habitable-zone planets with abiotic O₂ to all such
  planets?* [4.6.2.3]
- We generate atmosphere kinds from insolation zones, escape-speed cuts and branch probabilities. We
  need to know *What is the true observed ratio of atmosphere types by insolation and escape speed?*
  [4.6.2.4]
- We generate surface pressure uniformly within a range for each atmosphere kind. We need to know
  *What is the true observed distribution of surface pressure within each atmosphere type?* [4.6.3]
- We generate albedo as a weighted mix of ice 0.75, water 0.08, rock 0.2, iron 0.15 and carbon 0.1. We
  need to know *What is the true observed ratio of each surface material's contribution to a body's
  albedo?* [4.7.1]
- We generate albedo overrides from thresholds: cloud decks, tidal brightening, frost below 60 K, and
  0.4–0.6× space weathering. We need to know *What is the true observed ratio of albedo for weathered
  surfaces to fresh ones, and for frosted to bare?* [4.7.2]
- We generate icy moons bright (albedo 0.6–0.75) regardless of age; Ganymede (0.43) and Callisto
  (0.22) are darker. We need to know *What is the true observed ratio of icy-moon albedo darkening to
  surface age and radiation dose?* [4.7.2; Sol exam]
- We generate eccentricity capped at 0.6. We need to know *What is the true observed ratio of planets
  with eccentricity above 0.6 to all planets?* [4.8]
- We generate star-locking at fixed 0.05/0.15/0.5 AU thresholds, the same for every star mass. We need
  to know *What is the true observed ratio of tidally locked planets by distance and star mass?*
  [4.9.1]
- We generate despun planets inside 0.8 AU × (M★/M☉)^⅓. We need to know *What is the true observed
  ratio of despun planets to free rotators, by distance?* [4.9.2]
- We generate despun planets' tilts damped toward ~0°, flipped 30% of the time. We need to know *What is
  the true observed ratio of retrograde to prograde despun planets?* [4.10.2]
- We generate free-rotator spin periods and primordial tilts from Solar System-shaped tables. We need
  to know *What is the true observed distribution of rotation periods and obliquities among
  free-rotating planets?* [4.10.3]

## Encounter history (§5)

- We generate giant impacts at Poisson rates per type (TE 1.5, GG 0.3, …) with impactor mass ratios
  0.005–0.3. We need to know *What is the true observed ratio of giant impacts per planet, and of
  impactor to target mass?* [5.2]
- We generate captures with an efficiency ∝ 1/v∞² and independent of the captured body's mass, so
  Triton-class captures come out in only ~1–2% of Neptune draws. We need to know *What is the true
  observed ratio of capture efficiency for massive bodies to small ones (binary exchange)?* [5.3]
- We generate the vagrant reservoir scaled by M★^0.3/√L, with a disk edge at 50 AU·M★^0.7; both
  exponents are uncertain [5]. We need to know *What is the true observed ratio of protoplanetary disk
  mass and radius to stellar mass?* [5.1]
- We generate moon loss in gas giants with probability 1 − M/M_Jup. We need to know *What is the true
  observed ratio of giant planets that lost their primordial moons to those that kept them?* [5.5.1]
- We generate moon destabilization at 0.1 per 4.6 Gyr. We need to know *What is the true observed ratio
  of giant planets that lost a mid-sized moon to tidal destabilization?* [5.5.2]
- We generate stripping flybys at 40 km/s reaching 0.3 Hill radii. We need to know *What is the true
  observed ratio of close stellar flybys to moon-stripping events?* [5.5.3]

## Giants (§6.2–6.3)

- We generate methane coloring that switches on between 80 and 40 K, at full strength for ice giants
  and 0.6× for gas giants. We need to know *What is the true observed ratio of methane absorption in
  ice giants to gas giants, by temperature?* [6.2.2]
- We generate giant internal heat as 100 K·M^0.3·age^−0.3 with a 0.6–1.35× spread. We need to know
  *What is the true observed ratio of internal to absorbed heat flux in giants, by mass and age?*
  [6.2.3]
- We generate the 1-bar temperature at 1.33 × T_eff and cores of 10–18 M⊕. We need to know *What is the
  true observed ratio of 1-bar temperature to effective temperature, and of core mass to total mass?*
  [6.3.1]
- We generate winds of 60–350 m/s (×8 for day–night giants) plus band contrast and waviness ranges. We
  need to know *What is the true observed ratio of wind speed to rotation rate, and of band contrast to
  heat flux?* [6.3.2]
- We generate giant colors from per-class swatches, belts in 35% of giants, and 0–4 vortices. We need to
  know *What is the true observed ratio of giants with equatorial belts, and of vortices per giant?*
  [6.3.3]

## Solid-body climate (§6.4)

- We generate greenhouse warming from an absorber table, with water-vapor feedback at half the
  Clausius–Clapeyron strength. We need to know *What is the true observed ratio of greenhouse optical
  depth to surface pressure for each atmosphere type?* [6.4.1]
- We generate heat redistribution as P/(1 + P). We need to know *What is the true observed ratio of
  day-night temperature contrast to surface pressure?* [6.4.2]
- We generate a 25 K night-side temperature floor. We need to know *What is the true observed minimum
  night-side temperature, relative to equilibrium temperature?* [6.4.3]
- We generate ice stability below 198 K under thin atmospheres and 110 K on airless bodies. We need to
  know *What is the true observed ratio of ice-bearing to ice-free surface area at those
  temperatures?* [6.4.4]
- We generate surface rock melt above a 1150 K solidus. We need to know *What is the true observed
  solidus temperature of planetary crusts?* [6.4.6]
- We generate cloud types and coverages from a per-atmosphere table (e.g. N₂/O₂ water clouds 55 ± 15%).
  We need to know *What is the true observed ratio of cloud cover to atmosphere type?* [6.4.7]

## Tides, resurfacing, impacts and surface (§6.5–6.8)

- We generate tidal heating scaling as (M_p)^2.5·R^5·a^−7.5 relative to Io. We need to know *What is the
  true observed ratio of tidal heating to parent mass, moon size and orbit?* [6.5.1]
- We generate resurfacing from fixed coefficients on melt, oceans, mass and icy tidal response. We need
  to know *What is the true observed ratio of resurfacing rate to body mass, melt and tidal heating?*
  [6.5.2]
- We generate impactor streams with comet and interstellar shares of 30% and 1%, v∞ at 0.45/1.2 of
  orbital speed, reservoir mixtures and size caps. We need to know *What is the true observed ratio of
  comet to asteroid impactors, and their encounter speeds?* [6.6.3]
- We generate basin survival with a 300 Myr resurfacing timescale, plus volcanic, mare-fill and
  ice-relaxation lifetimes. We need to know *What is the true observed ratio of surviving basins to
  basins formed, by body size and age?* [6.6.7]
- We generate surface materials from multipliers on bulk composition (ice ×2.2, sulfur ×3, carbon ×2,
  iron ×0.8). We need to know *What is the true observed ratio of surface to bulk abundance for each
  material?* [6.7.2]
- We generate dry-world basin fraction at 0.1–0.4 and relief scaling as g^−0.35. We need to know *What
  is the true observed ratio of lowland area to total area, and of relief to gravity?* [6.7.3]
- We generate twilight width with a six-scale-height scattering cap. We need to know *What is the true
  observed ratio of twilight width to atmospheric scale height?* [6.8]

## Satellites, rings and moons (§7–8)

- We generate native moons with set counts, spacings and mass weights (e.g. 3–5 moons with spacing
  ×1.4–1.8). We need to know *What is the true observed ratio of regular-moon counts, spacings and
  masses in giant-planet systems?* [7.1.3]
- We generate capture outcomes with probabilities: 70% disruptive, 40% retrograde, stripping beyond
  0.2 Hill radii, and set debris-moon distances. A from-scratch Neptune gets a retrograde captive 18% of
  the time. We need to know *What is the true observed ratio of disruptive to non-disruptive captures,
  and of retrograde to prograde captures?* [7.2.7]
- We generate rings with a set inner edge, a 1 Gyr pollution timescale and a 150 K ice limit; old rings
  come out dark (Cassini's young-ring argument), while a 2024–25 counter-argument says rings resist
  pollution. We need to know *What is the true observed ratio of ring darkening to ring age, and of icy
  to rocky rings, by temperature?* [7.3]
- We generate moon varieties and sizes from procedural tables. We need to know *What is the true
  observed ratio of moon composition classes and sizes, by parent planet type?* [8.2]
- We generate moon atmospheres with 50% chance for organic moons and 30% for terrestrial ones, gated by
  Jeans escape, so procgen Titans are rare. We need to know *What is the true observed ratio of moons
  with atmospheres to moons that could retain one?* [8.3]

## Catalog and exam yardsticks (§9–10)

- We label the origins of Saturn's mid-sized moons and of Phobos and Deimos `unknown` in the catalog,
  because the literature contests them. We need to know *What are the true origins of Saturn's
  mid-sized moons, and of Phobos and Deimos?* The JAXA MMX Phobos sample should settle Mars's. [9.5]
- We grade moon temperatures against textbook "mean surface temperature" values that mix dayside and
  global means, so the Moon, Europa and Callisto misses are partly the yardstick. We need to know *What
  are the true observed global-mean surface temperatures of the Moon, Europa and Callisto?* [10.2]
