# Real stars: design

Status: complete. The committed catalogs are integrated into the star layer, system generator, atlas,
finder and browser views. Goal: place as many real, named stars as possible at their real positions with
their real ages, metallicities and spectra, give each known exoplanet host its known planets
(approximately the right type, mass and orbit), and keep the generated galaxy everywhere else.
Citations `[n]` refer to [bibliography.md](bibliography.md).

## Decisions

| Question | Decision |
|---|---|
| Scope | IAU-named stars, every exoplanet host, and the complete census within 25 pc (CNS5). |
| Real and generated stars near Sol | Inside 25 pc only real stars exist. Beyond it each real star replaces one generated star in its sector. |
| Planets of real systems | Known planets from the archive, plus generated planets in dynamically stable gaps. |
| Binaries, giants, white dwarfs | Each component of a multiple system is its own system; components that share a catalog name take their component letter (`GJ 820 A`). Catalog giants and white dwarfs use measured stellar properties; generated fill-in planets intersecting a giant's photosphere are dropped. Dedicated binary dynamics and white-dwarf survival priors remain future physical models. |

## 1. Sources

| Source | Gives | Size (December 2026) |
|---|---|---|
| IAU Catalog of Star Names [93] (the WGSN table on exopla.net) | proper names with HIP numbers or designations and positions | 675 names |
| CNS5 [88] (GAVO TAP, `cns5.main`) | every known star and brown dwarf within 25 pc: positions, parallaxes, multiplicity, photometry | 5,908 rows (the Sun excluded) |
| Gaia DR3 [91] (ESA Gaia archive TAP) | positions, parallaxes, G magnitudes; GSP-Phot/GSP-Spec temperature and metallicity; FLAME ages, masses, radii, luminosities for a subset | 9,761 sources |
| Hipparcos, new reduction [92], and the original 1997 catalogue (same archive) | astrometry and B−V for stars too bright for Gaia; HD numbers and MK spectral types | 2,541 stars |
| NASA Exoplanet Archive, `pscomppars` [82] (TAP) | one row per planet: host temperature, mass, radius, [Fe/H], age, distance, spectral type; planet mass or minimum mass, radius, period, semi-major axis, eccentricity | 6,476 planets, 4,868 hosts |
| David & Hillenbrand 2015 [137] (VizieR J/ApJ/804/146) | Bayesian Strömgren-isochrone ages and masses of B–F stars | 3,493 stars |
| Casagrande et al. 2011 [138], the Geneva–Copenhagen re-analysis (VizieR J/A+A/530/A138) | Bayesian isochrone ages of F/G dwarfs | 14,955 stars |
| Gentile Fusillo et al. 2021 [139] (VizieR J/MNRAS/508/3877) | white-dwarf probability, temperature, mass and gravity for Gaia sources | 255 within 25 pc |
| Kirkpatrick et al. 2021 [140] (VizieR J/ApJS/253/7) | the L, T and Y dwarfs within 20 pc: types, temperatures, masses for some | 526 objects |
| The mean dwarf sequence (Pecaut & Mamajek 2013 [141], online version 2022.04.16) | temperature, Gaia BP−RP and infrared absolute magnitudes by spectral type | O3 V to Y4 V |
| `data/real-star-ages.csv` (curated) | published ages of named stars where a dedicated study beats the catalogues, or no catalogue has one; reference, DOI and quote per row | 11 stars |

SIMBAD was not reachable from the build machine; nothing depends on it. VizieR answers from Strasbourg
first, then from its CfA and IDIA mirrors. Licences and acknowledgements are in `NOTICE`.

## 2. Pipeline: `python -m galactic.realstars build` (built)

A networked build step; generation itself never touches the network. Output (December 2026): 10,848
stars and 6,455 planets in `data/real-stars.csv` and `data/real-planets.csv` (about 3 MB, committed),
with `data/real-stars-report.md` listing coverage, every skipped object and every value dropped.

1. Download the sources. Each stage is saved to `data/real-stars-sources.json.gz` (not committed)
   as it finishes, so a build interrupted by an archive outage resumes; `remerge` redoes steps 2–4
   offline from it.
2. Cross-match into one row per star by Gaia DR3 ID, else HIP, else archive host name, else CNS5 ID.
   IAU names without a HIP number are matched by position: the brightest Hipparcos star within 30″
   (naked-eye stars), else the brightest Gaia source within 3″. Names carrying their own HIP number
   are matched first, so a companion matched by position (Siwarha beside Betelgeuse, Heka beside
   Meissa) becomes `HIP n B` instead of taking the catalogued star's code.
3. Choose each field from one source and record which (`*_src`):
   - Distance: Gaia DR3 parallax at ≥ 10σ; CNS5's curated value (within 25 pc); Hipparcos at ≥ 10σ;
     the archive's `sy_dist`; else the most precise parallax at ≥ 3σ, marked "(low precision)" (the
     distant supergiants: Betelgeuse, Deneb, Antares). `distance_error_pc` carries the uncertainty.
     Companions within 60″ whose distances agree within twice the larger uncertainty share the more
     precise one (α Centauri B takes A's); companions that disagree keep their own (Sirius A and B).
   - Temperature and metallicity: Gaia GSP-Spec, then GSP-Phot, then the archive.
   - Age: Gaia FLAME, the archive, then David & Hillenbrand (B–F stars), then Geneva–Copenhagen (F/G
     dwarfs). A row in `data/real-star-ages.csv` overrides all of them (Sirius from Sirius A's models at
     its dynamical mass, Altair from asteroseismology, Vega and Castor from interferometry, Fomalhaut
     from its companion, Mizar from the Ursa Major moving group, α Centauri from binary seismology).
   - Mass, radius, luminosity: the archive, then Gaia FLAME; mass then David & Hillenbrand.
   - Spectral type: the archive, then the original Hipparcos catalogue, then Gaia's ESP-HS class.
   - B−V (Hipparcos; 0 means missing) and the Gaia G magnitude are kept as measured colour and
     brightness, for deriving a temperature where none survives.
4. Reconcile: spectral type, temperature and colour are placed on one scale (O0 = 0, B0 = 1, …;
   temperatures log-interpolated within each class, colours through Ballesteros (2012) [94]). A
   spectral type more than one class from its B−V colour is dropped (composites: Capella's "M1 comp",
   Almach's companion type); giants get 1.5 classes towards the red, and colours bluer than B−V 0.3 or
   of variable stars are not used. A Gaia temperature more than one class from the spectral type (or
   colour) is dropped: GSP-Phot fails for bright, giant and hot stars (Aljanah, a K0 giant, at 3,269 K).
   A Gaia DR3 "best neighbour" more than 3 magnitudes fainter than its Hipparcos star is another star
   and is dropped (it gave Toliman, α Centauri B, a 21st-magnitude neighbour's luminosity).
   White dwarfs: a Gentile Fusillo et al. source with P_WD ≥ 0.75 takes their pure-hydrogen temperature,
   mass and radius; otherwise a star below `M_G = 4·(BP−RP) + 6` is a white dwarf. Gaia's ESP-HS calls
   hot white dwarfs O or B, which built them as 7 M☉ stars. Its labels on these and on brown dwarfs,
   with Gaia's normal-star temperatures, masses and ages, are replaced.
   ESP-HS names a class for every star; one more than one class from the star's BP−RP colour on the
   mean dwarf sequence gives way to the colour's class (it called four red M dwarfs O or B).
   Brown dwarfs: Kirkpatrick et al.'s census, matched by GJ name, else by position (allowing for proper
   motion) and distance, supplies type, temperature and mass. CNS5 objects with no Gaia or Hipparcos
   photometry are placed on the dwarf sequence by absolute Ks, J or W1 instead of drawing a random mass.
5. Missing values stay empty; phase 2 fills them and marks them estimated.

Coverage: 660 of the 675 IAU names (the rest are nebulae, protostars, pulsars and three stars with no
parallax at 3σ); temperature for 81% of stars, spectral type for 94%, age for 45% (more once companions
share them, below).

A bulk check with TypeSafe's Jev (one yes/no judgment per named star, 4 s for all 660) separated
deliberately corrupted records (0.02–0.05) from correct ones (~0.5) but cannot confirm obscure stars; it
found the temperature, spectral-type and companion-distance problems that step 4 and the distance rules
now handle.

## 3. Coordinates

Heliocentric (RA, Dec, distance) → Galactic (l, b, d) → galactocentric (x, y, z) in parsecs, in the
project's existing frame: the Galactic Centre at the origin, Sol at +x, z towards the North Galactic
Pole.

    x = R0 − d cos b cos l
    y = −d cos b sin l
    z = z0 + d sin b

- `R0 = 8.275 kpc` [89], `z0 = 20.8 pc` [90]. These replace the current 27,000 ly / 65 ly values in
  `GalaxySpec` (8.278 kpc / 19.9 pc); the difference is under 3 pc, but real positions should use the
  measured values.
- y points towards l = 270°, which keeps the frame right-handed and makes the Galaxy rotate towards
  −y at Sol (decreasing azimuth). The model's arms wind outward to increasing azimuth, so they trail,
  as real arms do. The build checks this sign convention against three stars with well-known
  positions (Sirius, Betelgeuse, α Centauri).
- The ~0.1° tilt between the Galactic plane and the Sun–centre line is ignored.

## 4. Star layer (`stars.py`)

- **`RealStar`**, a record with the same interface as `StarRecord` (code, position, mass, age,
  metallicity, seed, `star()`), plus measured temperature, radius, luminosity, spectral type, the
  catalogue IDs, the proper name and per-field provenance. `star()` uses measured values where
  present instead of the mass relations.
- **Code**: the permanent key used by the atlas, URLs and names. `HIP n` where a HIP number exists,
  else `Gaia DR3 n`, else the catalogue name; frozen in the CSV so a later Gaia release never renames
  a star. The proper name is the star's catalogue name, shown like Earth and never replaced by naming.
- **Seed**: derived from the code, so generated planets around a real star are the same every run.
- **Inside 25 pc**: generated stars are dropped by position (not by whole sector); CNS5 stars take
  their place. The generated density beyond 25 pc changes from 0.1 to the CNS5 value of
  0.080 stars pc⁻³ [88].
- **Beyond 25 pc**: each real star goes into the sector containing it and removes the generated star
  in that sector closest to it in log mass. Generated codes are list indices, so the remaining
  generated stars keep their codes. A sector with no generated star still gets its real star.
- `nearby_sectors`, the finder, discovery jobs and the galaxy chart read both kinds through the same
  sector interface.

## 5. Systems of real stars (`generate.py`)

- `generate_system_for` takes a `RealStar` through the catalog path: the star's measured values,
  then planets with `known=` values.
- **Known planets** keep their archive values: mass, radius, period, semi-major axis, eccentricity.
  - Planet type from mass and radius: the existing rocky rule (TE below 2 M⊕, SE above) [85], ice
    giant up to 0.41 Jupiter masses and gas giant above (the Neptunian–Jovian transition [85]).
  - Radial-velocity planets have minimum masses (`pl_bmassprov = Msini`): draw an isotropic
    inclination from the star's seed and divide by sin i, with sin i ≥ 0.2 so no planet becomes a
    brown dwarf by chance; median factor 1.15. Recorded as estimated.
  - Missing radius or mass: filled by the existing mass–radius relations [25, 26], marked estimated.
- **Filled-in planets**: the generator draws its usual architecture, then keeps only generated
  planets whose orbits stay at least 10 mutual Hill radii from every known planet's. Known planets are
  a biased sample (short periods, high masses); this fills the long-period and low-mass gaps.
- **Missing star values**: temperature from the spectral type, else the B−V colour [94], else the
  absolute G magnitude (G and distance) on the main sequence; mass, radius and luminosity from the
  temperature and luminosity class (brown dwarfs: Jupiter's radius, 0.1 R☉); metallicity from the radial
  gradient [10, 11]. All marked estimated.
- **Ages**: the stars of one system (a CNS5 GJ system) formed together. A member's measured age goes to
  members without one (Proxima takes α Centauri's 5.3 Gyr, Sirius B takes Sirius A's 242 Myr);
  otherwise one draw, uniform over the disk age as for generated stars, serves the whole system. A white
  dwarf is no younger than its progenitor's main-sequence lifetime, from Cummings et al.'s initial–final
  mass relation [142] with its 0.06 M☉ scatter taken in the white dwarf's favour. Measured ages win.
- **Unusual stars**: each catalog component remains its own system; catalog giants and white dwarfs
  use their measured stellar properties. Generated fill-in planets whose periapsis lies inside
  `1.2 R★` are dropped. Known planets are never discarded. Binary dynamics and a dedicated
  white-dwarf planet-survival prior remain open science work in `TODO.md`.

## 6. Atlas and names

- `model_version` includes a hash of the two CSVs, so a data update regenerates affected systems.
- Generated systems inside 25 pc stop existing. Their atlas rows stay (rows are never deleted) but
  are marked replaced; opening one answers with the nearest real star instead. Given names on them
  stay in the `names` table and appear as orphans.
- The rebuild after this change regenerates the whole atlas.

## 7. Validation

- **Neighbourhood census**: `tests/test_realstars.py` proves every star inside 25 pc comes from the
  real catalog and that the sector result equals the catalog census; generated stars begin outside it.
  Beyond 25 pc the unchanged 0.1 pc⁻³ candidate draw is deterministically thinned to 0.080 pc⁻³ before
  real stars replace mass-matched generated candidates.
- **Coordinates**: `tests/test_realstars.py` places Sirius, Betelgeuse, α Centauri A, Sgr A* and the
  Galactic Centre at their published Galactic coordinates within 0.01°, and checks the frame's axes.
- **Real-planet exam**: `python -m galactic.real_exam` reproduced all 6,455 known planets around 4,848
  hosts with zero catalog-value failures. Of 891 minimum-mass planets, 10 (1.12%) changed generated
  type after the deterministic inclination correction. Full results are in
  `reports/real-planets-exam.md`.

## 8. Completed phases

1. **Data**: the pipeline, two committed CSVs, build report, NOTICE credits and coordinate tests.
2. **Stars**: `RealStar`, catalog-only 25 pc census, sector substitution, measured density, chart and
   finder support, and atlas replacement redirects.
3. **Planets**: known values, true-mass correction, stable filled-in planets and the real-planet exam.
4. **Unusual stars**: separate multiple components, measured giant/white-dwarf properties and giant
   photosphere filtering. More detailed binary and remnant evolution stays in `TODO.md`, not this
   integration ticket.
