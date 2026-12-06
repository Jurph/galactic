# Real stars: design

Status: agreed design, not yet implemented. Goal: place as many real, named stars as possible at their
real positions with their real ages, metallicities and spectra, give each known exoplanet host its
known planets (approximately the right type, mass and orbit), and keep the generated galaxy everywhere
else. Citations `[n]` refer to [bibliography.md](bibliography.md).

## Decisions

| Question | Decision |
|---|---|
| Scope | IAU-named stars, every exoplanet host, and the complete census within 25 pc (CNS5). |
| Real and generated stars near Sol | Inside 25 pc only real stars exist. Beyond it each real star replaces one generated star in its sector. |
| Planets of real systems | Known planets from the archive, plus generated planets in dynamically stable gaps. |
| Binaries, giants, white dwarfs | First version: each star of a multiple system becomes its own system; giants and white dwarfs take their measured temperature, radius and luminosity with no special planet rules. Both recorded in TODO.md. |

## 1. Sources

| Source | Gives | Size |
|---|---|---|
| IAU Catalog of Star Names (IAU-CSN, WGSN) [93] | proper names with HIP / HD designations and positions | ~600 names |
| CNS5 [88] (GAVO TAP, `dc.g-vo.org/CNS5`) | every known star and brown dwarf within 25 pc: positions, parallaxes, photometry | 5,931 objects |
| Gaia DR3 [91] (ESA TAP) | positions, parallaxes, proper motions; GSP-Phot/GSP-Spec effective temperature, metallicity; FLAME ages and masses for a subset | per-star lookups only |
| Hipparcos, new reduction [92] | astrometry for stars too bright for Gaia (Sirius, Vega, Betelgeuse) | lookups |
| NASA Exoplanet Archive, `PSCompPars` [82] (TAP) | one row per planet: host Teff, mass, radius, [Fe/H], age, distance; planet mass or minimum mass, radius, period, semi-major axis, eccentricity | ~6,000 planets, ~4,500 hosts |

Licences: Gaia, Hipparcos, NASA and IAU data are free to reuse with acknowledgement; the importer
writes those acknowledgements into `NOTICE`.

## 2. Pipeline: `python -m galactic.realstars build`

A one-off, networked build step; generation itself never touches the network.

1. Download the IAU-CSN, CNS5 and `PSCompPars` tables; look up Gaia DR3 and Hipparcos records for
   every star they name (by Gaia source ID where given, else HIP, else a cone search on position).
2. Cross-match into one row per star. Identity priority: Gaia DR3 ID, HIP, HD, catalogue name.
3. For each field keep the value, its uncertainty and its source; never mix two sources in one field.
4. Write `data/real-stars.csv` (stars) and `data/real-planets.csv` (planets), sorted and versioned,
   with a header naming the source releases and the download date. Expected size about 1 MB; both
   files are committed so a clone generates offline.
5. Missing values stay empty in the table; the generator fills them (section 5) and marks them
   estimated, the same way catalog bodies do.

Field rules:
- Position: Gaia DR3 parallax where `parallax_over_error ≥ 10`, else Hipparcos, else the archive's
  `sy_dist`. Stars with no distance are skipped and listed in the build report.
- Temperature, metallicity: GSP-Spec, then GSP-Phot, then the archive's host values.
- Age: FLAME, then the archive's host age, else empty (drawn later). Ages are the weakest field.
- Spectral type: the MK type from the archive or CNS5 where given; otherwise derived from
  temperature with the existing class floors.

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
- **Missing star values** are drawn the way generated stars draw them: metallicity from the radial
  gradient [10, 11], age uniform over the disk age, and marked estimated.
- **Not yet modelled** (first version, in TODO.md): multiple stars (each component is its own
  system), engulfment of inner planets by giants, white-dwarf planetary systems.

## 6. Atlas and names

- `model_version` includes a hash of the two CSVs, so a data update regenerates affected systems.
- Generated systems inside 25 pc stop existing. Their atlas rows stay (rows are never deleted) but
  are marked replaced; opening one answers with the nearest real star instead. Given names on them
  stay in the `names` table and appear as orphans.
- The rebuild after this change regenerates the whole atlas.

## 7. Validation

- **Neighbourhood census**: inside 25 pc, star counts by spectral class equal CNS5's, and the
  generated density at 25–50 pc matches CNS5's 0.080 stars pc⁻³ within Poisson noise.
- **Coordinates**: Sirius, Betelgeuse and α Centauri land within 0.1 pc of their textbook galactocentric
  positions; the build fails otherwise.
- **Real-planet exam** (alongside the Sol exam): every known planet is reproduced within the archive's
  uncertainties; report the share of RV planets whose drawn true mass moved them to another type.

## 8. Phases

1. **Data**: the pipeline, the two CSVs, the build report, NOTICE credits, the coordinate check. No
   generator change.
2. **Stars**: `RealStar`, the 25 pc replacement and sector substitution, the density constant,
   galaxy chart and finder support. Atlas rebuild.
3. **Planets**: known planets, true masses, filled-in planets, the real-planet exam. Atlas rebuild.
4. **Unusual stars**: multiple systems, giants' engulfment, white dwarfs.
