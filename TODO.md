# TODO

## Rings

Modeled in `history.py` and drawn in sandbox v2: rings fall out of events (stripped mantle of a lost
moon, a destabilized moon, impact debris on an ice giant, debris from a disruptive capture). They are
equatorial, inside the Roche limit, ice only below 150 K, and darken with age as meteoroid dust
pollutes them. The renderer uses Lommel–Seeliger scattering, the planet's shadow on the rings and the
rings' shadow on the planet. Sol's four ring systems are in the catalog.

- **Gaps**: done for resonances with the planet's own moons (Mimas 2:1 → Cassini Division). Moons
  embedded in the rings (Pan's Encke Gap) are not generated, and small shepherd moons are not modeled.
- **Ring age vs brightness**: ancient rings come out dark (Cassini's young-ring argument); a 2024–25
  counter-argument says rings resist pollution. Revisit `POLLUTION_TIMESCALE_MYR` if that wins.

## Encounter model follow-ups

- Every wanderer comes from one reservoir (`bombardment.py`): native leftovers early, then the local
  belt, comets and interstellar bodies on a steady tail (the last two scale with local star density),
  on one size law and the Neukum clock, calibrated on the Moon's ~43 basins ≥300 km. Impacts, captures
  (Hill sphere, efficiency ∝ 1/v∞²) and partial captures (Roche limit) are passes times an efficiency.
  Moon stripping needs massive wanderers (stars, ~20 rogue planets per star); at field densities that
  comes out ~10⁻⁶ per planet, so near encounters effectively never happen. Embryo giant impacts stay a
  separate population (runaway growth, not the size law).
- **Triton is now a ~1–2% draw.** The size law makes Pluto-class bodies ~3% of 400+ km vagrants
  (Nesvorný & Vokrouhlický 2016 imply an even steeper top end), so captures heavy enough to wreck
  Neptune's native moons are rare. The Sol exam's Triton case is an expected failure. If the
  literature supports capture efficiency rising with mass (binary exchange), that would be the
  physics to add, not a Sol-tuned rate.
- The reservoir follows disk surface density, M★^0.3/√L at a given insolation-equivalent distance,
  and ends at a disk edge of 50 AU·M★^0.7. Both exponents are uncertain (Andrews 2020). They are what
  stop O/B planets, which sit hundreds to thousands of AU out with enormous Hill spheres, from
  logging thousands of captures. The underlying oddity is procgen placing those planets far beyond
  any disk at all.
- The birth cluster (stellar densities 100–1000× the field for the first ~100 Myr; Adams 2010) is
  not modelled; it would raise early comet stirring and close stellar passes.
- Small irregular moons (Jupiter has ~90) are not generated, only major captures (~200 km and up).
- Saturn's mid-sized moons and Phobos/Deimos are `unknown` in the catalog because their origins are
  contested; the JAXA MMX Phobos sample should settle Mars's.
- **Galactic sky follow-ups:** the starfield and nebula follow the system's position, but the sky has
  no Milky Way band yet. It needs a seeded orientation of the galactic plane relative to each
  system's ecliptic, and a band whose brightness and width follow `stellar_density` and height.

## Bombardment follow-ups

- Mercury's smooth and intercrater plains aren't modelled, so it keeps oversized early basins
  (single draws up to ~0.8 D; Caloris is 0.32). It still passes the exam, on a wide spread.
- Callisto's Valhalla: the model makes a palimpsest *or* a ringed basin. The real thing is both, a
  relaxed center inside surviving ring scarps (graded edge, 0.97).
- **Feature request: ejecta rays.** Young craters (Tycho, Copernicus) show bright rays that darken
  over ~1 Gyr. The data has basin ages; the shader ignores them. Worth it only if restrained: a few
  faint rays on the youngest basin, never a starburst on every crater.
- Mars's Borealis (hemispheric, debated) is left to chance: the bombardment can make one.
- Antipodal chaos terrain opposite the largest basins (Caloris → Mercury's hilly terrain).

## Interior: core state → tectonics → continents (assessment)

Partly inferable, and worth it mainly for terrain variety: today every rocky world uses the same
noise terrain, so Earth, Mars and Venus differ only in color.

- **Core state (inferable).** Heat scales with mass (radiogenic + accretion), loss with surface area,
  so cooling time grows with radius; iron-rich, young or tidally heated bodies stay molten longer.
  Calibrate on Sol: Earth's outer core liquid (strong dynamo); Mercury partly liquid (weak field, big
  iron core plus sulfur); Mars's dynamo died ~4 Gyr ago; the Moon is solid. Outputs: core state,
  magnetic field strength.
- **Tectonic regime (needs more than the core).** Venus has a hot interior but a stagnant lid, most
  likely because a dry, hot surface leaves the lithosphere too strong. Surface water weakens it. Model
  regime as a probability from interior heat, surface water and surface temperature: mobile lid
  (Earth), stagnant lid (Mars, Mercury), episodic resurfacing (Venus), none (small moons). Whether
  super-Earths favor plate tectonics is contested (Valencia 2007 vs O'Neill & Lenardic 2007), so
  keep it a spread, not a rule.
- **What it buys in the render:**
  - Mobile lid: bimodal elevations (Earth's continents vs ocean floor), linear mountain belts and
    island arcs along plate boundaries (Voronoi plates in the shader), continental shelves.
  - Stagnant lid: unimodal elevations, giant shield volcanoes (Olympus Mons), lava plains, ancient
    basins kept.
  - Episodic: young uniform plains with crumpled highland blocks (Venus's tesserae).
  - Magnetic field: aurorae, and a stellar-wind term for atmosphere loss (contested: unmagnetized
    Venus keeps a 92-bar atmosphere).
  - Volcanism: resurfacing (fewer craters), SO2 atmospheres, lava features.
- **Plan:** model fields first (cheap, gradable on the Sol exam: Earth mobile, Venus episodic, Mars
  stagnant), then terrain variants per regime.

## Asteroid belts (`AB`)

solar's planet-type table produces belts (`AB`) as if they were planets. A belt is a distribution
of bodies, not a sphere. Build `AB` objects properly:
- Model: radial extent, total mass, composition mix (the reservoir varieties), a size distribution
  (the bombardment size law), and the largest members (Ceres-class) as real small bodies.
- Origin: the leftovers between giants or beyond the last planet, tied to `bombardment.sources`. A
  belt should be the visible face of the local reservoir that the bombardment already counts.
- Rendering: the system view draws a seeded dust-and-boulder ring as a stand-in; the sandbox still
  draws a representative rocky body.

## Binary and multiple stars

solar's data model allowed binary stars; the catalog loader splits a multi-star system into one
system per star, and procgen never makes binaries. To work out:
- Architecture: close binaries (planets circle both stars around the shared barycenter, like
  Kepler-16) versus wide ones (each star keeps its own planets, the companion a distant perturber).
  Where is the stability boundary (Holman & Wiegert 1999: circumbinary orbits beyond ~2–4× the
  binary separation; S-type orbits inside ~0.2–0.5× it)?
- Light: two light sources with their own colors, so two terminators, double shadows, and climate
  from summed insolation.
- Bombardment and history: a companion stirs the reservoir and truncates the disk.
- System view: the barycenter at the origin, stars orbiting it; the camera centers there.

## System view prototype (`prototypes/system-view.html`)

Layout B (tilted orrery) is the keeper; shares `render-core.js` (renderer and knob panel) with the sandbox.
- Orbits are Keplerian ellipses with real tilts (Sol: J2000 elements; procgen: free periapsis and node).
  Moons' elements are in the reference plane, not their planet's equator.
- Pace is log-compressed (displayed period ∝ period^0.3): Kepler's second law survives, the third
  doesn't.
- Sol's pole orientations (`pole_longitude_deg`) are still procgen fill; IAU pole RA/Dec would fix
  which way Saturn's rings and Uranus's poles face.
- Body sizes swell and shrink with perspective as the camera moves; Jurph is weighing alternatives
  (fixed screen size per zoom level, orthographic camera, distance-damped scaling).
- The sky is a static backdrop; it doesn't pan with the camera.
- At planet zoom the exaggerated star can fill much of the screen.

## Galaxy and search (`stars.py`, `atlas.py`, `python -m galactic.find`)

A lazy, full-size galaxy: 10 pc sectors seeded from their coordinates, a cheap star layer (Kroupa
masses, disk ages, a metallicity gradient), full systems built only on demand and cached in a SQLite
atlas (`data/atlas-*.sqlite`, rebuilt automatically when the generator's source changes). Search is
exact nearest-first (a distance heap over sectors).
- **Evolved stars:** stars past their main-sequence lifetime are flagged `remnant` and skipped (~7%
  near the Sun). Giants, white dwarfs and their surviving planets need modelling.
- **Stellar evolution on the main sequence:** luminosity is the zero-age value; the young Sun was ~30%
  fainter (faint young Sun), which matters for habitability over time.
- **Binaries:** see "Binary and multiple stars"; the star layer makes singles only.
- **Catalog systems** (Sol, TRAPPIST-1 …) sit at their XML coordinates but aren't merged into the
  sectors there; a sector search around Sol finds procedural neighbours, not the real ones.
- **"interesting":** feature tokens print raw (`planet:SI:N2`); give them readable labels. Surprise is
  measured against the 300 systems nearest the Sun; a search far away should use a local baseline.
- **Free-text search** ("a cold world with lava lakes") onto the same filters; more presets.
- **Procedural galaxies:** draw `GalaxySpec` fields (arm count and pitch, scale lengths, bulge) from
  observed galaxy demographics.
- **Oxygenic life** is a design knob (0.5); expose it per galaxy, perhaps in `GalaxySpec`.

## Catalog data gaps (data/milkyway-v005.xml)

- Exoplanets carry names and types only: no orbital distance, mass, radius or composition. Their
  orbits are drawn with the procgen spacing (`estimated` says so). TRAPPIST-1's real semi-major axes
  are known (0.0115–0.0619 AU); add measured values where they exist.
- `albedo` values look like geometric, not Bond, albedo for some icy moons (Enceladus 0.99 gives
  Teq ≈ 29 K; real surface ≈ 75 K).
- `has_sulfur` is a boolean; the cascade reads `true` as a trace (0.1).
- Exoplanets have no eccentricity, inclination, orbital phase or pole longitude: estimated. (Sol now
  carries J2000 elements; its pole longitudes are still estimated.)

## Sol exam open items (`uv run python -m galactic.exam`, report in reports/sol-exam.md)

- **Oxygen atmospheres:** done (`atmospheres.oxygen_atmosphere`): a design knob for oxygenic life
  (`OXYGENIC_LIFE_CHANCE = 0.5`), an age gate (log-uniform 1.5–4 Gyr), abiotic O2 on M-dwarf
  habitable-zone planets (Luger & Barnes 2015). About 16% of random systems now carry some oxygen.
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

## Sandbox knobs that should be physics

Jurph's art pass (now the sandbox defaults) still leaves physics in knobs. Candidates to move into the
model, each replacing a knob with a derived field: planetshine (already a model ratio; the gain knob
should go), terminator width, cloud amount, atmosphere rim strength, hematite pigment strength, limb
darkening (from stellar temperature), ring opacity, basin fill fading (now basin age), and exposure
(should follow insolation, with the knob as display compression only).

## Prototype cleanup

- After the v1 critique: delete `prototypes/planet-sandbox.html`, `prototypes/make_buffet.py` and
  `prototypes/buffet.js` (v1 reads solar directly); v2 reads the galactic model.
