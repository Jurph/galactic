# TODO

Feature work and engineering. Open questions about the scientific basis of a generation step (which
observation or source should set a value) live in [SCIENCE-TODO.md](SCIENCE-TODO.md); candidate priors
that no source states and that must be derived or modeled live in [MODELING-TODO.md](MODELING-TODO.md).

## Critical science fixes

The largest-cascade items in [MODELING-TODO.md](MODELING-TODO.md) (Critical: 100+ generated values
downstream). Each replaces an assumed number with one derived in code from a published measurement.
**Done when**, for each: the change is tested; its GENERATION.md step cites the source (new numbers in
[bibliography.md](bibliography.md)) and drops its `[TODO - find source …]` marker; its SCIENCE-TODO.md
entry and MODELING-TODO.md items are deleted; README.md is updated wherever it describes the old
behaviour; and the Sol exam is re-run and any shifted yardsticks noted in reports/sol-exam.md. Done so
far: IMF upper limit (§2.3.3), orbit spacing (§3.4), galaxy bulge weight and disk extent (§1.1).

Source research for the two below, with verified DOIs and quotes, is in `docs/research/`
(`sources-occurrence-rates.md`, `sources-mass-radius.md`, `sources-incidence-multiplicity.md`).

- **Extend survey planet populations** ([4.1.1], [4.2], [3.3]; GENERATION §3.3, §4.1–4.2).
  Hsu and Kunimoto & Matthews now set radii at already placed in-grid orbits, with Parc mass–radius
  fits and a separate Doppler giant mass draw. Still unresolved: draw the period distribution rather
  than condition on existing orbits, use Bryson et al. 2021 where applicable for low instellation,
  extend the EPOS inner-edge calibration beyond F/G/K multis, and replace the out-of-grid type and
  mass fallback. Assess MRExo as a host-conditioned alternative for cool dwarfs (Kanodia et al. 2019).
- **Extend incidence beyond the calibrated populations** ([3.2], [2.4.6]; GENERATION §3.2, §2.4.6).
  Yang supplies the inner count; Fulton supplies pooled F/G/K giant rates; Mignon supplies cold M-dwarf
  rates in cells with HARPS detections. Still unresolved: cold low-mass planets outside those cells
  (Suzuki measures projected separations and mass ratios), other unsurveyed hosts, joint stellar-mass/
  metallicity dependence for cold giants, and remnant survivors (Robert et al. bounds transiting systems
  around polluted white dwarfs, not all survivors).

## Planet history in the browser

- **Planet history blurb.** Prototype a short, chronological summary from dated model events and
  climate history: formation, major impacts and captures, stellar evolution, and when oceans froze
  or thawed. Group repetitive encounters and distinguish generated history from catalog facts.
  Try an aging time-lapse only after deciding which intermediate climate and surface states the
  generator can record; don't animate transitions the model never calculated.

## Planetary dynamics

- **Check dynamical stability of generated eccentric systems** (GENERATION §4.8). Distinguish
  overlapping orbital ranges from actual close encounters; account for planet masses, orbital
  geometry, and how long the system has had to evolve. Determine which systems stay stable and
  which produce collisions, gravitational scattering into tighter or wider orbits (or ejection),
  or tidal disruption. If a body is disrupted, distinguish bound debris that could form a belt
  from debris that accretes or escapes.

## Rings

Modeled in `history.py` and drawn in sandbox v2: rings fall out of events (stripped mantle of a lost
moon, a destabilized moon, impact debris on an ice giant, debris from a disruptive capture). They are
equatorial, inside the Roche limit, ice only below 150 K, and darken with age as meteoroid dust
pollutes them. The renderer uses Lommel–Seeliger scattering, the planet's shadow on the rings and the
rings' shadow on the planet. Sol's four ring systems are in the catalog.

- **Gaps**: done for resonances with the planet's own moons (Mimas 2:1 → Cassini Division). Moons
  embedded in the rings (Pan's Encke Gap) are not generated, and small shepherd moons are not modeled.

## Encounter model follow-ups

- Every wanderer comes from one reservoir (`bombardment.py`): native leftovers early, then the local
  belt, comets and interstellar bodies on a steady tail (the last two scale with local star density),
  on one size law and the Neukum clock, calibrated on the Moon's ~43 basins ≥300 km. Impacts, captures
  (Hill sphere, efficiency ∝ 1/v∞²) and partial captures (Roche limit) are passes times an efficiency.
  Moon stripping needs massive wanderers (stars, ~20 rogue planets per star); at field densities that
  comes out ~10⁻⁶ per planet, so near encounters effectively never happen. Embryo giant impacts stay a
  separate population (runaway growth, not the size law).
- The reservoir's stellar-mass scaling and 50 AU·M★^0.7 disk edge stop O/B planets, which sit hundreds
  to thousands of AU out with enormous Hill spheres, from logging thousands of captures. The
  underlying oddity is procgen placing those planets far beyond any disk at all.
- The birth cluster (stellar densities 100–1000× the field for the first ~100 Myr; Adams 2010) is
  not modelled; it would raise early comet stirring and close stellar passes.
- Small irregular moons (Jupiter has ~90) are not generated, only major captures (~200 km and up).
- **Galactic sky follow-ups:** the starfield and nebula follow the system's position, but the sky has
  no Milky Way band yet. It needs a seeded orientation of the galactic plane relative to each
  system's ecliptic, and a band whose brightness and width follow `stellar_density` and height.

## Bombardment follow-ups

- **Late bombardment should be able to remove moons.** A later giant impact on an ice giant
  currently preserves every captured moon. Evaluate whether an impact can eject or destabilize
  each existing moon from the impact impulse and the moon's orbit at that time. Record any loss
  in the event history and distinguish moons ever captured from those that survive to the present.
- Mercury's smooth and intercrater plains aren't modelled, so it keeps oversized early basins
  (single draws up to ~0.8 D; Caloris is 0.32). It still passes the exam, on a wide spread.
- Callisto's Valhalla: the model makes a palimpsest *or* a ringed basin. The real thing is both, a
  relaxed center inside surviving ring scarps (graded edge, 0.97).
- **Feature request: ejecta rays.** Young craters (Tycho, Copernicus) show bright rays that darken
  over ~1 Gyr. The data has basin ages; the shader ignores them. Worth it only if restrained: a few
  faint rays on the youngest basin, never a starburst on every crater.
- Mars's Borealis (hemispheric, debated) is left to chance: the bombardment can make one.
- Antipodal chaos terrain opposite the largest basins (Caloris → Mercury's hilly terrain).
- **Feature request: surface deposits ("treasure table").** Surface materials are a handful of
  bulk fractions, so many worlds read as near-identical mixes. Let notable impacts leave or expose
  named deposits: a metallic impactor (`M` variety) leaves iron-nickel fields; a deep basin exposes
  mantle olivine; an icy impactor leaves ice or volatile-rich ejecta; carbonaceous (`O`) impactors
  leave organics. Record each as a localized deposit (material, extent, the basin or event that
  made it) on `Surface`, draw from the bombardment's own impact list rather than a separate roll,
  and show the largest one or two in the System Browser. Needs a fuller geology/chemistry model to
  be more than flavour; start with what the impactor varieties already imply.

## Giant atmosphere variety

Implemented in `surface.py` / `GiantAtmosphere` and the shared `render-core.js` shader:
- Model-driven cloud colours, unequal bands, isolated latitude belts, equatorial turbulence,
  and up to four elliptical vortices with sheared trails. Both viewers use the same fields.
- Rotation/radius and a sampled wind scale constrain band spacing; heat and irradiation inform
  circulation. Individual weather patterns and RGB colours are drawn from priors.
- Methane-rich atmospheres suppress rusty chromophore colours; cold does not automatically
  mean featureless. Existing giant controls are relative art adjustments.
- Weather uses an independent deterministic stream, leaving existing planets, moons and
  encounter histories unchanged. References and uncertainty limits are in `bibliography.md`.
- Visual examples: **Jupiter** (vortices), **Neptune** (methane-muted colours). Verified in
  sandbox and system view; the existing 160-body atmospheric-sky regression still passes.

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

## Belts (`belts.py`, GENERATION.md §3.7)

Outer belts for every star, inner belts behind cold giants and giant-impact debris rings are modeled,
and the late bombardment streams scale with them. Open items:
- Known debris disks: Fomalhaut, Vega, ε Eridani, τ Ceti and GJ 581 have resolved or measured belts;
  they still get procedural ones. Load measured radius, width, `f` and mass where published.
- Age: belt brightness should decline with age (steady-state collisional grinding, roughly
  `f_max ∝ t⁻¹`; Spitzer finds a slow decline after 1 Gyr). Today `f` ignores age.
- Members below the modeled dwarf-planet size ranges remain an unresolved population. No
  measured exoplanet occurrence rate constrains the number of dwarf planets per belt.
- Inner-belt mass is Sol's for every system; no exoplanet measurement constrains it.
- Warm exozodiacal dust (HOSTS, Mizuki et al. 2024) and stochastic bright warm-dust events beyond
  giant impacts are not modeled; see `docs/research/sources-debris-belts.md`.
- The System Browser hero and the sandbox still render a belt as one representative body; the system
  view draws belts as scattered grains across their extent.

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

## System Browser (`prototypes/system-browser.html`)

Three views, three jobs: **System Browser** for choosing where to go, **System View** for the
orrery, **Sandbox** (`planet-sandbox-v2.html`) for rendering decisions and raw model readouts.
- Left panel is drag/keyboard resizable (arrow keys on the divider; width saved). Selection:
  name/code search; sort by variety, liquid-water worlds, bodies, planets, distance from Sol,
  age, star metallicity, name or class; star-class, world-feature and source filters; distance,
  planet-count and age limits. Lists cap at 250 rows with the true match count. Filters persist.
  Distance comes from `/api/systems` (atlas coordinates); catalog systems other than Sol have none.
- **Planet Finder** tab: gravity within ±N% of a target g, atmosphere kind, water (none / liquid /
  ice / both); nearest first, 250 rows, true total. Server side it queries the `bodies` index
  table (`atlas.body_rows`, `Atlas.reindex_bodies()`; belts excluded); `file://` filters catalog
  bodies client-side.
- Brief (`system-brief.js`), headed by body type (Terrestrial Planet, Icy Moon, Gas Giant...):
  life and landing first, then environment (solar day from sidereal rotation and orbital period;
  seasons from tilt, year and eccentricity), physical characteristics with Earth ratios, surface
  survey (materials by abundance, basin summary), giant interior, age and history. Copy rule:
  state facts; no disclaimers about what a value is not. The model's biosphere flag is
  oxygen-bearing air plus liquid water.
- Cratering bins the nonlinear retention index for display: very sparse (<0.01), sparse (<0.1),
  moderate (<0.4), heavy (<0.75), near saturation.
- Giant interior (`surface.derive_giant_structure`), shown inside out: core (rocky for ice giants,
  rock and iron for gas giants; mass priors), then the metallic-hydrogen layer (n=1 polytrope,
  150 GPa; puffy low-mass giants never reach it) or the ionic water–ammonia ocean (top fixed at
  0.8 R), then the upper atmosphere (isothermal 1 bar → 1 µbar) and the 1-bar scale height.
- Links: Galaxy chart star card → **Browse worlds**; System View → **Open in System Browser**
  (system and body preserved); Sandbox ↔ Browser both ways. `file://` shows catalog systems only.

## System view prototype (`prototypes/system-view.html`)

Layout B (tilted orrery) is the keeper; shares `render-core.js` (renderer and knob panel) with the sandbox.
- Shared renderer keeps atmospheric `sky` (cloud type/coverage) separate from the system's
  `galaxy` backdrop. Regression: evaluate `tests/renderer-sky.browser.js` in a loaded sandbox;
  it checks planet/moon sky preservation, finite backdrop uniforms, and Earth's cloud uniforms.
- Orbits are Keplerian ellipses with real tilts (Sol: J2000 elements; procgen: free periapsis and node).
  Moons' elements are in the reference plane, not their planet's equator.
- Pace defaults to **0.10×** and is log-compressed (displayed period ∝ period^0.3):
  Kepler's second law survives, the third doesn't.
- Body detail readouts preserve line breaks, dotted columns, and the selected green/amber
  phosphor; scanlines stay inside the text panel. Regression: evaluate
  `tests/system-detail.browser.js` with a detail card open, once per palette.
- Sol's pole orientations (`pole_longitude_deg`) are still procgen fill; IAU pole RA/Dec would fix
  which way Saturn's rings and Uranus's poles face.
- Body sizes swell and shrink with perspective as the camera moves; Jurph is weighing alternatives
  (fixed screen size per zoom level, orthographic camera, distance-damped scaling).
- The sky is a static backdrop; it doesn't pan with the camera.
- At planet zoom the exaggerated star can fill much of the screen.

## Galaxy and search (`stars.py`, `atlas.py`, `python -m galactic.find`)

A lazy, full-size galaxy: 10 pc sectors seeded from their coordinates, a cheap star layer (Kroupa
masses, disk ages, a metallicity gradient), full systems built only on demand and cached in a SQLite
atlas (`data/atlas-*.sqlite`). Search is exact nearest-first (a distance heap over sectors).
- **Physics changes and the atlas** (`galactic.rebuild`, storage in `atlas.py`). Each system row
  records the model version that built it; a version change never deletes anything, rows just
  become stale. Order of operations after a physics edit:
  1. `uv run python -m galactic.rebuild --check` regenerates ~200 random stale systems and compares
     them with what is stored. Identical → stamps every row current in seconds. Different → changes
     nothing and prints the first differing field per system.
  2. Derived-field additions can go through `--migrate NAME` (`migrations.py` registry): applied in
     place, validated by the same sampled comparison, rolled back on mismatch.
  3. Otherwise `uv run python -m galactic.rebuild --workers 7 [--vacuum]` regenerates stale rows in
     place (resumable; no second file, no `.bak`). Measured on a 499-system copy: ~100 systems/s on
     this 4-core machine, so ~4–5 min for 21k; `--vacuum` returns freed pages (22.8 → 5.8 MB there).
  The server regenerates a stale system when it is opened and, unless started with `--no-refresh`,
  runs under `supervise.py`: a generator edit that builds restarts it on the new code, and it refreshes
  stale rows in pooled batches while idle (3 s without requests), retiring stars that can no longer
  be built.
- **Storage:** models are canonical JSON (7 significant digits, `profile_deg` dropped and restored on
  read) compressed with zlib: ~45 KB → ~7 KB per system. Legacy plain-JSON rows stay readable.
- **Generation cost** (~29 ms/system single-threaded, from ~60): climate area fractions come from the
  5° profile with exact boundary crossings (no 0.5° grid, 13 distinct seasons); bombardment draws
  impacts largest-first as a Poisson process and stops once 8 basins survive (`bombardment.bombard`;
  same distribution as drawing every impact; the old normal-approximated Poisson slightly
  under-counted global resets). Bombardment is now ~74% of the cost because bodies keeping <8
  basins still walk every impact. Next lever: draw only survivors (survival depends only on
  time, so survivors are a thinned Poisson process with a closed-form time density). NumPy was
  evaluated and not adopted: the remaining work is per-impact scalar logic.
- **Evolved generated stars:** procedural stars past their main-sequence lifetime are flagged `remnant`
  and skipped (~7% near the Sun). Catalog giants and white dwarfs now use measured properties and can
  generate systems, but procedural stellar evolution, giant mass loss, white-dwarf planet survival and
  dedicated remnant occurrence priors still need modelling.
- **Stellar evolution on the main sequence:** luminosity is the zero-age value; the young Sun was ~30%
  fainter (faint young Sun), which matters for habitability over time.
- **Binaries:** real catalog components are present as separate systems; shared barycentric dynamics,
  combined light and disk truncation remain in "Binary and multiple stars".
- **Real stars** ([REAL-STARS.md](REAL-STARS.md)): complete for the integration scope. The sector layer
  contains 10,848 named, nearby or planet-hosting stars; inside 25 pc only the CNS5 census appears.
  All 6,455 known planets keep archive values, and stable generated fill-ins occupy observational gaps.
  Atlas replacement redirects preserve retired `GX` rows and names. Validation is in
  `reports/real-planets-exam.md`.
  Still open: 17 named stars within about 25 pc have no published age found (giants such as Hamal,
  Menkent, Kaus Borealis; field M dwarfs such as Barnard's Star) and draw one shared per system; Capella keeps no
  spectral type or temperature (its composite type is dropped), so its giants are built as a 0.9 M☉
  dwarf; 9 CNS5 multiples (GJ 423 ABCD = ξ UMa, GJ 866 ABC, …) carry no identifiers or photometry and
  still draw a Kroupa mass; Tureis (a δ Scuti F giant) gets the bright-giant class mass, 5 M☉; the
  white-dwarf age floor ignores cooling age; planets of brown dwarfs use the legacy fallback architecture;
  PSR J1719-1438 (a pulsar, built as a 1.4 M☉ main-sequence star) fails to generate because its known
  2.2-hour planet orbits inside that star's estimated radius.
- **"interesting":** feature tokens print raw (`planet:SI:N2`); give them readable labels. Surprise is
  measured against the 300 systems nearest the Sun; a search far away should use a local baseline.
- **Free-text search** ("a cold world with lava lakes") onto the same filters; more presets.
- **Procedural galaxies:** draw `GalaxySpec` fields (arm count and pitch, scale lengths, bulge) from
  observed galaxy demographics.
- **Oxygenic life** is a design knob (0.5); expose it per galaxy, perhaps in `GalaxySpec`.

### Readable names: procedural naming engine

Done: given names (`galactic.names`, atlas `names` table, "Name this system / body" in the System
Browser). `GX …` stays the identifier for seeds, atlas keys and URLs; given names sit on top. Naming a
body can store ordinal names on everything below it (Huabian III, Huabian III d), skipping named
children unless overwriting, and user names win over procedural ones.
Next, an engine that writes `procedural` names through `name_body`:

- Explore separate Nordic-root and Frankish-root sound families, then regionally consistent
  naming conventions; don't just concatenate arbitrary syllables or claim invented words are
  authentic historical names. Choose source lexicons with explicit provenance/licensing.
- Stars get pronounceable names; planets keep the propagated ordinals beneath their named star, with
  proper planetary names where warranted. Real catalog names stay.
- Collision handling: decide whether two systems may share a name, and how search shows duplicates.
- Name-version stability: an engine or lexicon update must not silently rename visited systems.
  Store engine names when a system is first named and never recompute them on read.
- Given names are keyed by generated designation. Planet letters are stable (count and spacing come
  from their own random stream), but a physics change that reshapes a moon system can move a moon
  name onto a different moon or orphan it; `GET /api/names/<system>` lists orphans. Re-attaching
  them (by orbit and mass) is open.
- Search: Planet Finder and the galaxy chart show given names; Planet Finder doesn't search by them yet.
- Names live only in the local atlas; add export/import so they survive a new atlas or another machine.
- System dropdowns show named stars; the Sandbox's body readouts still show generated designations.

### Clickable galaxy draft

Run `uv run python -m galactic.serve` from `galactic/`, then open
`http://127.0.0.1:8765/galaxy-view.html`. The server binds localhost only; serve the pages from
that origin (not `file://`). The existing standalone sandbox and orrery still work separately.

- Wheel zooms around the named camera pivot; drag orbits as in System View, and Shift-drag pans in
  the screen plane. At a tilt, vertical pan changes the pivot height. **Galactic centre**, **Near
  Sol**, and **Recenter on selected star** give explicit reference points; **Face on** resets tilt.
- The large-scale portrait integrates through the disk, bulge and neutral gas. The optional grid
  overlays the fitted maser arm segments, not inferred continuations. Colours, dust and glow are
  illustrative, not a catalog or a calibrated luminosity map.
  The navigation grid is optional; density and metallicity remain model inputs, not display modes.
- Below 100 pc across, actual seeded main-sequence stars fade in. Requests cover a sphere
  up to 20 pc near Sol, smaller in dense regions; the boundary is shown, not filled with fake stars.
  Remnants are omitted. Ordinary stars are dim context dots; cached status no longer draws a box.
- **Worlds** highlights matching discoveries already saved in the atlas. **Explore nearby / Explore
  more** runs a bounded pass (up to 16 new systems or about eight seconds, finishing the current
  system), publishing each match as a clickable dot. **Stop** cancels further generation without
  discarding completed models. No exhaustive scan or automatic continuation.
- **Notable features** is the fresh-view default: liquid surface water, captured/retrograde
  bodies, opaque rings, molten surfaces, and abiotic oxygen. Category colours have a visible
  legend; hover or select a highlight for its reasons. These are feature matches, not measured
  rarity. The CLI retains its statistical rarity ranking.
- Chart position, filter, selection and continuation cursor are saved in the browser. Matching
  systems are reloaded from SQLite on return; they are not an ephemeral search-results list.
- **System Browser**, **View system** and **Sandbox** links preserve the current system and body,
  including standalone catalog examples; a moon's system link focuses its parent planet.
- The System Browser and rendering sandbox share seamless GIF export. The browser can optionally
  overlay the system's catalog/procedural name, or its given name when one has been assigned.
- The sandbox library sorts by **Variety / Habitable worlds / Total bodies / Name / Star class**.
  Variety counts distinct planet/moon types; body counts exclude stars and belt placeholders.
  Feature checkboxes require every selected feature, and an excluded current system stays
  explicitly pinned rather than replacing the displayed body. Habitable worlds have liquid surface
  water. Metadata comes from saved body summaries; sorting/filtering generates nothing.
- Sol remains an explicit catalog landmark; procedural neighbours are not the real Solar neighbourhood.
- SQLite connections belong to individual requests; two worker processes can be selected with
  `--workers 2`. Settling on a local chart focus preloads up to six nearby systems; newer focus
  requests replace pending preloads rather than accumulating work. On Windows the server refuses
  a port another program already holds instead of sharing it.
- Workshop next: picking in crowded fields and intermediate-scale bright-star aggregation.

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
- **Planet type is an output:** rocky planets are classified after generation (Terrestrial below
  2 Earth masses, Super-Earth above; Chen & Kipping 2017; chthonian cores keep CT). Procgen's draw
  classes (including solar's SI) remain internal priors; the exam uses the catalog's class as the
  open-book prior (`catalog_planet_classes`) and grades the classified output.
- **Ice caps (cold traps):** water ice fills the coldest profile cells first (poles at low tilt,
  equator above ~54°, night side when star-locked), capped by the water inventory, stable below
  273 K, ~198 K below the triple point, ~110 K airless (`climate.ice_line_k`). Earth 13.6%;
  Mars 1.7% from its polar layered deposits. Seasonal CO2 frost renders on the winter hemisphere
  at the epoch's season.

## Surface model: one general model instead of per-body rules

Surface cover is built one compound at a time, each scaled to one measured body (sulfur to Mars,
tholins to Titan, ice to Europa). Replace that with a general model; the anchor bodies become a
validation suite (`tools/validate_surfaces.py`) scored all at once, not calibration points.

- **Materials table.** Every cover material (~25: basalt, ultramafic, granitoid, clay, carbonate,
  sulfate, chloride salts, Fe-oxide, sulfide, metal, graphite/organics; H₂O, CO₂, CO, N₂, CH₄, NH₃, SO₂,
  sulfur allotropes, C₂H₆, liquid hydrocarbons) with spectrum (USGS v7), density, melting point and
  vapour-pressure curve (Fray & Schmitt 2009, PSS 57:2053, for ices; NIST otherwise).
- **Stability solver.** One loop over species and belts: a volatile condenses where its vapour pressure
  is below its partial pressure, generalising today's CO₂ condensation and H₂O cold trap. Run it for
  moons and dwarf planets too, which have no volatile history today.
- **Cover law.** Area from condensed mass per unit area through an opacity thickness scale
  (`1 − exp(−h/h₀)`), replacing the Europa and Titan scales; deposition order decides what lies on top.
  Sourcing h₀ (grain size) is open.
- **Inventory.** How much of each species reaches the surface: the volatile ledger covers CO₂, N₂, O₂
  and H₂O; bulk sulfur, carbon, ice and haze are unsourced procedural draws.
- **Processes the equilibrium model misses.** Volcanic resurfacing (Io's sulfur area is a design choice),
  photochemical haze fallout (Titan), space weathering of airless regolith, sublimation lags (Callisto).
- **Optics gaps.** Mixing by mass assumes equal grain sizes (Hapke weights by cross-section, so fine
  graphite darkens more); no graphite or tholin spectrum (carbon black and a palette colour stand in);
  lab spectra are fresh powders at one geometry, not phase-integrated Bond albedos.

## Physics follow-ups

- **System View: keep the lit side aimed at the star during orbit and focus.** Map sprites pass the
  live body-to-camera azimuth/elevation through `spriteKnobs`, but `render-core.viewGeometry`
  mirrors the camera across a ringed body's equator to show its sunlit rings. The map camera never
  mirrors, so the painted terminator can swing away from the projected star as focus changes the
  eye position. With Saturn at eccentric anomaly 15°, camera yaw 270° and elevation 45°, the live
  render math puts the light 12° off in overview and 156° off at settled focus (3° and 0° without
  ring mirroring). The same path also flattens the star vector to the ecliptic, and the detail card
  uses sandbox framing rather than inheriting the map view. For a fix, give chart sprites the actual
  3D star vector and map projection frame; keep the ring-facing camera choice in standalone views.
  Check ringed and ringless bodies on inclined orbits through the full focus transition.

- Moons are shown without their parent: planetshine is ambient, not directional, and eclipses by
  the parent are absent.
- Heliocentric longitude is fixed at epoch; orbital motion over time (seasons advancing) is not
  animated.
- Same physics yields the same view parameters, but GPUs may differ by a pixel; pixel-identical
  views need baked renders.

## Sandbox knobs that should be physics

Jurph's art pass (now the sandbox defaults) still leaves physics in knobs. Candidates to move into the
model, each replacing a knob with a derived field: planetshine (already a model ratio; the gain knob
should go), terminator width, atmosphere rim strength, hematite pigment strength, limb
darkening (from stellar temperature), ring opacity, basin fill fading (now basin age), and exposure
(should follow insolation, with the knob as display compression only).
