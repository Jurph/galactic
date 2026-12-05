# TODO

## Rings

Modeled in `history.py` and drawn in sandbox v2: rings fall out of events (stripped mantle of a lost
moon, a destabilized moon, impact debris on an ice giant, debris from a disruptive capture). They are
equatorial, inside the Roche limit, ice only below 150 K, and darken with age as meteoroid dust
pollutes them. The renderer uses Lommel–Seeliger scattering, the planet's shadow on the rings and the
rings' shadow on the planet. Sol's four ring systems are in the catalog.

- **Gaps**: resonances with the planet's own moons should clear gaps (Cassini Division).
- **Ring age vs brightness**: ancient rings come out dark (Cassini's young-ring argument); a 2024–25
  counter-argument says rings resist pollution. Revisit `POLLUTION_TIMESCALE_MYR` if that wins.

## Encounter model follow-ups

- The "star-captured vagrant re-rolls on every pass" reservoir is folded into flat rates. Make it an
  explicit population that drains over time (Centaurs and Jupiter-family comets live ~10 Myr).
- `stellar_density` is a manual input; derive it from galactic position (catalog systems carry
  galactic coordinates).
- Small irregular moons (Jupiter has ~90) are not generated, only major captures (~200 km and up).
- Saturn's mid-sized moons and Phobos/Deimos are `unknown` in the catalog because their origins are
  contested; the JAXA MMX Phobos sample should settle Mars's.

## Asteroid belts (`AB`)

solar's planet-type table produces belts (`AB`) as if they were planets. A belt is a distribution
of bodies, not a sphere. Model it as a belt (radial extent, mass, composition) and render it as a
band in the system view; the sandbox currently draws a representative rocky body.

## Catalog data gaps (data/milkyway-v005.xml)

- Exoplanets carry names and types only: no orbital distance, mass, radius or composition. Their
  orbits are drawn with the procgen spacing (`estimated` says so). TRAPPIST-1's real semi-major axes
  are known (0.0115–0.0619 AU); add measured values where they exist.
- `albedo` values look like geometric, not Bond, albedo for some icy moons (Enceladus 0.99 gives
  Teq ≈ 29 K; real surface ≈ 75 K).
- `has_sulfur` is a boolean; the cascade reads `true` as a trace (0.1).
- No eccentricity, inclination, orbital phase or pole longitude anywhere: always estimated.

## Sol exam open items (`uv run python -m galactic.exam`, report in reports/sol-exam.md)

- **Oxygen atmospheres:** replace solar's uncited 5% roll with (a) an explicit design knob for "life
  evolves oxygenic photosynthesis" (no exoplanet data constrains it; Kepler only gives η⊕), (b) an age
  gate (Earth's O2 appears ~2.33 Gyr ago, near-modern only ~0.6 Gyr ago), and (c) abiotic O2 on
  water-rich M-dwarf habitable-zone planets (Luger & Barnes 2015).
- **Planet type as an output:** the catalog's `SI` for Mars is solar's own label (NASA calls Mars
  terrestrial). Derive type from mass, density and volatiles, and grade the exam on physics only.
- **Neptune's retrograde captive** comes out in 18% of from-scratch Neptunes (edge). One example
  doesn't pin the rate; revisit if more systems with captured large moons turn up.
- **Ganymede and Callisto albedo:** procgen makes all icy moons bright (0.6–0.75); real ones darken
  with dust and radiation (0.43, 0.22). Needs an age/exposure darkening rule.
- **Moon "mean surface temperature":** the textbook values mix definitions (dayside vs global mean),
  so Luna/Europa/Callisto temperature misses are partly the yardstick, not the model.

## Physics follow-ups

- Moons are shown without their parent: planetshine is ambient, not directional, and eclipses by
  the parent are absent.
- Heliocentric longitude is fixed at epoch; orbital motion over time (seasons advancing) is not
  animated.
- Moon atmospheres follow solar's chance roll gated by Jeans escape; procgen Titans are rare.
- Same physics yields the same view parameters, but GPUs may differ by a pixel; pixel-identical
  views need baked renders.

## Prototype cleanup

- After the v1 critique: delete `prototypes/planet-sandbox.html`, `prototypes/make_buffet.py` and
  `prototypes/buffet.js` (v1 reads solar directly); v2 reads the galactic model.
