# Stellar multiplicity, binaries and planets: sources

**Scope/date.** Checked 2026-12-09 while CDS Strasbourg (VizieR, SIMBAD) was down; the VizieR mirror at CfA
and the ESA Gaia TAP answered. This is a literature audit for a generator, not an adopted model. The
percentages below are not interchangeable: some are observed detection floors, some completeness-corrected
results, some dynamical fits.

## Recommendation

Starting priors, not accepted constants. Each is tagged **observation**, **model result**,
**observation/floor** or **benchmark anchor**.

- **Multiplicity depends on primary mass.** No universal binary rate.
  - Solar-type (F6–K3, 25 pc): "The overall observed fractions of single, double, triple, and higher order
    systems are 56% ± 2%, 33% ± 2%, 8% ± 1%, and 3% ± 1%, respectively", and after completeness
    "the majority (54% ± 2%) of solar-type stars are single" (Raghavan et al. 2010; **observation**).
  - M dwarfs (25 pc, all-sky): "a stellar multiplicity rate of 26.8 +/- 1.4% and a stellar companion
    rate of 32.4 +/- 1.4%" (Winters et al. 2019; **observation**).
  - Toward massive stars: "The mean frequency of stellar companions with q > 0.1 and log P (days) < 8.0
    per primary increases from 0.50+/-0.04 for solar-type MS primaries to 2.1+/-0.3 for O-type MS
    primaries" (Moe & Di Stefano 2017; **model result** from bias-corrected compiled surveys). Massive
    binaries interact: "Over seventy per cent of all massive stars will exchange mass with a companion"
    (Sana et al. 2012; **observation + model**).
- **Separation/period.** Solar-type: "The orbital-period distribution of companions is unimodal and
  roughly log-normal with a peak of about 300 years" (Raghavan et al. 2010; **observation**). M dwarfs
  are closer: "a broad peak in the separation distribution of the companions at 4 -- 20 AU, with a weak
  trend of smaller projected linear separations for lower mass primaries" (Winters et al. 2019;
  **observation**). Do not extrapolate the solar-type log-normal to O/B or to remnant primaries.
- **Mass ratio and eccentricity jointly with period** (O/B primaries, Moe & Di Stefano 2017; **model
  result**): "at short orbital periods P < 20 days (separations a < 0.4 AU), the binaries have small
  eccentricities e < 0.4, favor modest mass ratios <q> = 0.5, and exhibit a small excess of twins q >
  0.95"; at intermediate periods "the companion frequency peaks at intermediate periods log P (days) =
  3.5 (a = 10 AU), where the binaries have mass ratios weighted toward small values q = 0.2-0.3 and follow
  a Maxwellian 'thermal' eccentricity distribution"; and "companions with long orbital periods log P
  (days) = 5.5-7.5 (a = 200-5,000 AU) are outer tertiary components in hierarchical triples". For
  solar-type stars, "The period-eccentricity relation shows a roughly flat distribution beyond the
  expected circularization for periods below 12 days" (Raghavan et al. 2010; **observation**).
- **Hierarchy.** Permit triples and higher orders at the observed solar-type fractions above (8% and 3%).
  The outer component sits at much longer period than the inner pair (above); a period-ratio stability
  cut is a design choice, not taken from these sources.
- **Special companions as their own channels.**
  - White dwarfs: "(30+/-10)% of single-lined spectroscopic binaries likely contain white dwarf companions
    instead of low-mass stellar secondaries" (Moe & Di Stefano 2017; **model result**). No source here
    gives a completeness-corrected white-dwarf-companion fraction by primary type.
  - Brown dwarfs, close companions (P < 5 yr) of Sun-like stars: "With decreasing mass, the companion
    mass function drops by almost two orders of magnitude from 1 M_Sun stellar companions to the brown
    dwarf desert" (Grether & Lineweaver 2006; **observation**). Suppressed, not zero.
- **S-type stability (planet around one star).** Holman & Wiegert 1999, Eq. 1 (**model result**):
  `a_c/a_b = 0.464 − 0.380μ − 0.631e + 0.586μe + 0.150e² − 0.198μe²`, with μ = m₂/(m₁ + m₂) where m₁ is
  the star the planet orbits and m₂ the perturber; "the expression is valid to within 4% (typically) and
  11% (worst-case) over the range of 0.1 ≤ µ ≤ 0.9 and 0.0 ≤ e ≤ 0.8" (coplanar, initially circular test
  particles, 10⁴ binary periods). Interacting planets go unstable sooner: for a Sun-and-giants test with a
  companion at 400 AU, "Our empirical expression overestimates the critical semimajor axis by a factor of
  2". Population shortcut: "planets with a semimajor axis a_p ≲8% of the binary semimajor axis a_bin will
  likely be stable given the known distribution of binary star parameters" (Quarles et al. 2020; **model
  result**).
- **P-type stability (circumbinary).** Holman & Wiegert 1999, Eq. 3: `a_c/a_b = 1.60 + 5.10e − 2.22e² +
  4.12μ − 4.27eμ − 5.09μ² + 4.61e²μ²`, "good to 3% typically, and to 6% worst-case over the range 0.0 ≤ e
  ≤ 0.7 and 0.1 ≤ µ ≤ 0.9 in the outer region" (simulated for 0.1 ≤ μ ≤ 0.5; μ and 1 − μ are equivalent
  there). Islands of instability sit beyond the boundary "at the innermost n : 1 mean motion resonance
  outside the inner unstable region" (**model result**).
- **Planet occurrence falls in close binaries.** Use a separation-dependent suppression, not one factor.
  - "binaries with a < 1 au fully suppress S-type planets, binaries with a = 10 au host close planets at
    15% the occurrence rate of single stars, and wide binaries with a > 200 au have a negligible effect on
    close planet formation" (Moe & Kratter 2021; **model result** from compiled RV and imaging surveys).
  - "inside a_cut = 47 +59/-23 AU, the planet occurrence rate in binary systems is only S_bin = 0.34
    +0.14/-0.15 times that of wider binaries or single stars" (Kraus et al. 2016; **observation + model**,
    Kepler hosts).
  - Giant planets, 25 pc solar-type stars: "planet occurrence rates of 0.20^{+0.07}_{-0.06} planets per
    star for binaries with separation a_B > 100 AU, and 0.04^{+0.04}_{-0.02} planets per star for binaries
    with separation a_B<100 AU" (Hirsch et al. 2021; **observation**). Wide binaries: "planets are as
    likely to form around single stars as they are around components of binary or multiple systems with
    sufficiently wide separations" (Raghavan et al. 2010; **observation**).
- **Circumbinary planets** are a separate, poorly constrained channel: for coplanar orbits "the rate of
  occurrence of planets with R_p>6R_⊕ orbiting with P_p<300 d is 10.0^{+18}_{-6.5}% (95% confidence
  limits)", rising to "a lower limit of 47%" if inclinations are isotropic (Armstrong et al. 2014;
  **observation/floor + model**, Kepler eclipsing binaries).
- **Debris belts** survive outside the range a binary can clear: "No discs are detected for separations
  between ∼25 and 135 au"; "The disc detection rate is 19^{+5}_{-3}% for binaries wider than 135 au,
  similar to published results for single stars"; "Only 8^{+2}_{-1}% of systems with separations below 25
  au host a detectable disc" (Yelverton et al. 2019; **observation/floor**). Combine with the stability
  limits above to place circumstellar belts inside a_c and circumbinary belts outside it.

## Sources

| Citation | DOI (Crossref-verified) | Year | Sample & coverage | What it gives the generator | Machine-readable data | Supersedes / tensions |
|---|---|---:|---|---|---|---|
| Raghavan et al., "A Survey of Stellar Families: Multiplicity of Solar-Type Stars", ApJS 190, 1 | [10.1088/0067-0049/190/1/1](https://doi.org/10.1088/0067-0049/190/1/1) | 2010 | 454 F6–K3 dwarfs within 25 pc (Hipparcos, π > 40 mas); interferometry, speckle, RV, wide common-proper-motion searches | Single/double/triple/higher fractions, log-normal period distribution peaking near 300 yr, circularization below 12 d (**observation**) | Article tables | Few undiscovered companions claimed; low-q and very wide companions remain the least complete |
| Winters et al., "The Solar Neighborhood. XLV. The Stellar Multiplicity Rate of M Dwarfs Within 25 pc", AJ 157, 216 | [10.3847/1538-3881/ab05dc](https://doi.org/10.3847/1538-3881/ab05dc) | 2019 | 1,120 M-dwarf primaries within 25 pc, all-sky; new imaging at 2″–300″ plus astrometric/photometric probes inside 2″ | 26.8% multiplicity, 32.4% companion rate, separations peaking at 4–20 AU (**observation**) | Article tables | Unresolved companions inside 2″ rely on indirect methods |
| Moe & Di Stefano, "Mind Your Ps and Qs: The Interrelation between Period (P) and Mass-ratio (Q) Distributions of Binary Stars", ApJS 230, 15 | [10.3847/1538-4365/aa6fb6](https://doi.org/10.3847/1538-4365/aa6fb6) | 2017 | Bias-corrected compilation of spectroscopic, eclipsing, interferometric, AO and common-proper-motion surveys of O/B primaries, with a re-analysis of solar-type statistics | Joint P–q–e regimes for O/B primaries, companion frequency from solar-type to O, white-dwarf share of single-lined binaries (**model result anchored to observations**) | Article tables | Heterogeneous completeness; the O/B regimes are not solar-type laws |
| Sana et al., "Binary Interaction Dominates the Evolution of Massive Stars", Science 337, 444 | [10.1126/science.1223344](https://doi.org/10.1126/science.1223344) | 2012 | Galactic O stars with all binary characteristics measured | Over 70% of massive stars exchange mass with a companion (**observation + model**) | Supplementary tables | Young-cluster O stars, not the field |
| Grether & Lineweaver, "How Dry is the Brown Dwarf Desert? …", ApJ 640, 1051 | [10.1086/500161](https://doi.org/10.1086/500161) | 2006 | Close companions (P < 5 yr) of nearby Sun-like stars | Companion mass function drops ~2 orders of magnitude into the brown-dwarf desert (**observation**) | Article tables | Close companions only |
| Holman & Wiegert, "Long-Term Stability of Planets in Binary Systems", AJ 117, 621 | [10.1086/300695](https://doi.org/10.1086/300695) | 1999 | Elliptic restricted three-body integrations, 10⁴ binary periods; inner region 0.1 ≤ μ ≤ 0.9, 0 ≤ e ≤ 0.8; outer 0.1 ≤ μ ≤ 0.5, 0 ≤ e ≤ 0.7 | S-type (Eq. 1) and P-type (Eq. 3) critical semi-major axes with fit accuracies (**model result**) | Coefficients in the paper (Eqs. 1, 3; Tables 3, 7) | Coplanar test particles; interacting planets unstable ~2× closer; resonant islands beyond the P-type boundary |
| Quarles et al., "Orbital Stability of Circumstellar Planets in Binary Systems", AJ 159, 80 | [10.3847/1538-3881/ab64fa](https://doi.org/10.3847/1538-3881/ab64fa) | 2020 | ~700 million N-body simulations over binary parameters, planet inclination and phase | a_p ≲ 8% of a_bin likely stable for the known binary population; 4% (Lidov–Kozai) or 10% (retrograde) (**model result**) | Grid interpolation maps and lookup tables released with the paper | Population summary, not a per-system boundary |
| Kraus et al., "The Impact of Stellar Multiplicity on Planetary Systems. I. The Ruinous Influence of Close Binary Companions", AJ 152, 8 | [10.3847/0004-6256/152/1/8](https://doi.org/10.3847/0004-6256/152/1/8) | 2016 | AO and aperture-masking imaging of 382 Kepler Objects of Interest | Planet occurrence ×0.34 inside a 47 AU cutoff (**observation + model**) | Companion tables in the paper | Large uncertainty on the cutoff (+59/−23 AU) |
| Moe & Kratter, "Impact of binary stars on planet statistics – I. Planet occurrence rates and trends with stellar mass", MNRAS 507, 3593 | [10.1093/mnras/stab2328](https://doi.org/10.1093/mnras/stab2328) | 2021 | Compiled RV and high-resolution imaging surveys | Suppression versus separation: full below 1 au, 15% at 10 au, negligible beyond 200 au (**model result**) | Article tables/figures | Model-dependent; normalisation differs from imaging-only studies |
| Hirsch et al., "Understanding the Impacts of Stellar Companions on Planet Formation and Evolution: A Survey of Stellar and Planetary Companions within 25 pc", AJ 161, 134 | [10.3847/1538-3881/abd639](https://doi.org/10.3847/1538-3881/abd639) | 2021 | Volume-limited solar-type stars within 25 pc; AO imaging plus three decades of RV | Giant-planet occurrence 0.20 (a_B > 100 AU) vs 0.04 (a_B < 100 AU) per star (**observation**) | Article tables | Giant planets 0.1–10 M_Jup, 0.1–10 AU only |
| Armstrong et al., "On the abundance of circumbinary planets", MNRAS 444, 1873 | [10.1093/mnras/stu1570](https://doi.org/10.1093/mnras/stu1570) | 2014 | Kepler eclipsing binaries; debiased from the seven known transiting circumbinary systems | Circumbinary occurrence ~10% (coplanar) to ≥47% (isotropic) for R_p > 6 R⊕, P < 300 d (**observation/floor + model**) | Calculations in the paper | Depends critically on the inclination distribution |
| Yelverton et al., "A statistically significant lack of debris discs in medium separation binary systems", MNRAS 488, 3588 | [10.1093/mnras/stz1927](https://doi.org/10.1093/mnras/stz1927) | 2019 | 341 binary and multiple systems, Herschel/Spitzer far-IR | No detected discs at 25–135 au; 19% beyond 135 au; 8% below 25 au (**observation/floor**) | Supplementary tables | Detection floor; disc radii uncertain |
| Golovin et al., "The Fifth Catalogue of Nearby Stars (CNS5)", A&A 670, A19 | [10.1051/0004-6361/202244250](https://doi.org/10.1051/0004-6361/202244250) | 2023 | Every known star and brown dwarf within 25 pc | System grouping for the real stars: `gj_system_primary`, `n_components`, `component_id`, `primary_flag` (**catalogue**) | GAVO TAP `cns5.main` (already used by `realstars.py`) | No orbital elements |
| Pourbaix et al., "SB9: The ninth catalogue of spectroscopic binary orbits", A&A 424, 727 | [10.1051/0004-6361:20041213](https://doi.org/10.1051/0004-6361:20041213) | 2004 | Published spectroscopic orbits, continuously updated | Period, eccentricity, K₁/K₂, a sin i, minimum masses (**catalogue**) | VizieR `B/sb9/main`, `B/sb9/orbits` (CfA mirror answered) | Heterogeneous; inclinations usually absent |
| Mason et al., "The 2001 US Naval Observatory Double Star CD-ROM. I. The Washington Double Star Catalog", AJ 122, 3466 | [10.1086/323920](https://doi.org/10.1086/323920) | 2001 | Visual doubles, all sky | Component identities, separations, position angles (**catalogue**) | VizieR `B/wds/wds` (CfA mirror answered): `WDS`, `Comp`, `Obs1`, `Obs2`, `theta`, `rho`, `Mag1`, `Mag2`, `SpType` | Includes optical pairs; no orbits |
| Sixth Catalog of Orbits of Visual Binary Stars (ORB6), USNO | none (living catalogue, no DOI) | — | Visual-binary orbits | P, a (″), i, Ω, ω, T, e and orbit grade (**catalogue**) | USNO pages under `crf.usno.navy.mil/data_products/WDS/orb6/`; VizieR `B/orb6` not found on the CfA mirror | No masses; derive total mass from P, a and parallax |
| Gaia Collaboration (Vallenari et al.), "Gaia Data Release 3: Summary of the content and survey properties", A&A 674, A1 | [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940) | 2023 | DR3 including non-single-star (NSS) solutions | `gaiadr3.nss_two_body_orbit`: `period`, `eccentricity`, `inclination`, `mass_ratio`, Thiele–Innes constants; no physical a or masses (**catalogue**) | ESA Gaia TAP (answered) | Bright, nearby, complex systems largely absent (below) |
| Andrews, "Observations of Protoplanetary Disk Structures", ARA&A 58, 483 | [10.1146/annurev-astro-031220-010302](https://doi.org/10.1146/annurev-astro-031220-010302) | 2020 | Review | Used only to locate disc-truncation work; no number taken | — | Review, not a primary source |

## Catalogue access (tested 2026-12-09)

- **VizieR (CfA mirror)** answered for `B/sb9` and `B/wds`; `B/orb6` was "Table or Catalog not found" there.
- **CNS5** is on the GAVO TAP as `cns5.main`, which `realstars.py` already reads; its system columns are
  listed above.
- **Gaia TAP**: `gaiadr3.nss_two_body_orbit` has `period`, `eccentricity`, `inclination`, `mass_ratio`,
  `parallax` and `source_id`, but no physical semi-major axis or component masses. Joining it through
  `gaiadr3.hipparcos2_best_neighbour` returned no rows for Sirius (HIP 32349), α Cen (HIP 71683/71681),
  Procyon (HIP 37279) or 61 Cyg (HIP 104214/104217): the brightest nearby pairs need ORB6, SB9 or the
  literature.

## Verification

Every DOI above was resolved on Crossref on 2026-12-09 and matches the cited first author, year and
title. Every quote was checked against the paper's arXiv abstract, and the Holman & Wiegert equations,
ranges and caveats against the paper's text (Eqs. 1 and 3, Sections 3–5). The first draft of this note
(written by a research agent) had these errors, now corrected:

- The Moe & Di Stefano title ("Mind the Gap…") and DOI (`10.3847/1538-4357/aa5a8e`, unresolvable) were wrong.
- The WDS entry gave Worley & Douglass 1997's DOI under Mason et al.
- Winters et al. 2019 was described as 1,127 northern M dwarfs; the sample is 1,120 primaries, all-sky.
- Kraus et al. 2016 was described as 130 hosts; they imaged 382 Kepler Objects of Interest.
- Holman & Wiegert's S-type range was given as 0.1 ≤ μ ≤ 0.5; it is 0.1–0.9.
- Hirsch et al. 2021 was cited without a sources entry.
- CNS5 was said to need its own distribution; it is on the GAVO TAP.
- No figures were quoted.

## Unresolved

- No completeness-corrected white-dwarf-companion fraction by primary type was found.
- No homogeneous joint (period, q, e, hierarchy) distribution spans O to M, brown-dwarf and white-dwarf
  primaries; the solar-type and M-dwarf surveys and the O/B synthesis cover different populations and
  completeness domains. Do not average them.
- Non-English literature was not searched for this note.
