# Planet occurrence-rate sources (radius × period/instellation)

## Recommendation

- Use **Hsu et al. (2020)** as the baseline machine-readable period–radius grid for early-M/late-K hosts: final Kepler DR25, Gaia DR2 + 2MASS, with explicit completeness/vetting and uncertainty, `R=0.5–4 R⊕`, `P=0.5–256 d`.
- Use the same framework’s FGK grid (Kunimoto & Matthews 2020; adopted and distributed in the Vach et al. 2024 forward model) for F/G/K, but preserve host-`T_eff` dependence rather than one universal grid.
- For mid-M (`M3–M5`, especially `P<10 d`), splice **Hardegree-Ullman et al. (2019)** where its spectroscopic/Gaia sample is informative; its tiny host sample makes it a validation/short-period correction, not the sole grid.
- For the HZ/low-instellation tail around F–G–K, use **Bryson et al. (2021)**’s DR25+Gaia instellation model (`0.5–2.5 R⊕`, `0.2–2.2 I⊕`, `T_eff=3900–6300 K`) with reliability correction; do not extrapolate its HZ result as a period grid.
- Apply **Mulders et al. (2015)** as a structural prior for the inner edge: occurrence rises to about 10 d then drops inward, with the cutoff `a_cut ∝ M★^(1/3)` across M–F. This replaces the arbitrary 0.05–0.4 AU floor, but the normalization should be calibrated to the selected occurrence grid.
- Model the radius valley as a host-mass/flux-dependent classification boundary, not a fixed radius: Berger et al. (2020) measure `d log Rp / d log M★ = 0.26(+0.21/-0.16)` and valley locations from `1.67 R⊕` at low mass to `2.05 R⊕` at high mass.
- TESS is best treated as an age/activity and short-period update, not a Galaxy-wide replacement: Vach et al. (2024) covers young (`≤200 Myr`) stars and `1.6–20 d`, `2–8 R⊕` only.
- Beyond transit completeness, splice a separate outer regime: Gould et al. (2010) microlensing constrains ice/gas giants beyond the snow line around typical `0.5 M☉` hosts; it does not constrain small terrestrial planets or a radius grid.

## Sources

| Citation | DOI (Crossref-verified) | Year | Sample & coverage | What it gives the generator | Machine-readable data | Supersedes / tensions |
|---|---|---:|---|---|---|---|
| Hsu, Ford & Terrien, *Occurrence rates of planets orbiting M Stars* | [10.1093/mnras/staa2391](https://doi.org/10.1093/mnras/staa2391) | 2020 | 1,746 Kepler M-dwarf targets; 89 candidates; Gaia DR2/2MASS; `0.5–4 R⊕`, `0.5–256 d`; primarily early-M/late-K | 2-D occurrence grid with ABC posterior; two priors expose extrapolation uncertainty. Recommended M baseline | [Paper, Table 2](https://academic.oup.com/mnras/article/498/2/2249/5899752); SysSim/ABC code link in §2 | DR25 final-data improvement over DR24 M-dwarf work; rates are prior-sensitive because sample is small |
| Kunimoto & Matthews, *Searching the Entirety of Kepler Data. II. Occurrence Rate Estimates for FGK Stars* | [10.3847/1538-3881/ab88b0](https://doi.org/10.3847/1538-3881/ab88b0) | 2020 | Final Kepler DR25 FGK sample; completeness/reliability-corrected period–radius occurrence estimates and η⊕ alternatives | Preferred FGK period–radius backbone; use its host-spectral-type grids and published machine-readable tables, then splice Bryson in instellation space | [Paper and supplementary tables](https://iopscience.iop.org/article/10.3847/1538-3881/ab88b0) | More complete than pre-DR25 studies; η⊕ remains sensitive to long-period completeness and HZ definition |
| Bryson et al., *Occurrence of Rocky Habitable-zone Planets around Solar-like Stars* | [10.3847/1538-3881/abc418](https://doi.org/10.3847/1538-3881/abc418) | 2021 | Kepler DR25 + Gaia; 61,913 stars at `4800–6300 K`, 68,885 at `3900–6300 K`; model domain `0.5–2.5 R⊕`, `0.2–2.2 I⊕` | Star-dependent instellation grid and completeness/reliability correction for FGK/HZ; use as flux-domain splice, not universal period grid | [Paper; GitHub notebooks/data](https://github.com/stevepur/DR25-occurrence-public/tree/master/) | Improves on fixed-period HZ definitions; long-period completeness beyond 500 d requires bounded extrapolation |
| Mulders, Pascucci & Apai, *A stellar-mass-dependent drop in planet occurrence rates* | [10.1088/0004-637X/798/2/112](https://doi.org/10.1088/0004-637X/798/2/112) | 2015 | Kepler FGKM bins: M/K/G/F median masses `0.35/0.70/0.91/1.08 M☉`; `1–4 R⊕`; periods probed to ~150 d | Host-mass trend and inner-edge shape; impose an `M★^(1/3)` cutoff in semi-major axis / corresponding period drop | [Paper, Appendix C rate tables](https://iopscience.iop.org/article/10.1088/0004-637X/798/2/112/pdf) | Older catalog than DR25; retain as robust morphology because later grids do not remove the inner-edge issue |
| Berger et al., *Gaia–Kepler Stellar Properties Catalog II* | [10.3847/1538-3881/aba18a](https://doi.org/10.3847/1538-3881/aba18a) | 2020 | 2,956 stars hosting 3,898 planets after cuts; host masses `0.14–2.8 M☉`; Gaia DR2 radii/fluxes | Radius-valley location as a function of host mass and incident flux; classification boundary for radius-to-type mapping | [Machine-readable Table 1](https://content.cld.iop.org/journals/1538-3881/160/3/108/revision1/ajaba18at1_mrt.txt) | Gaia-based radii supersede pre-Gaia radius distributions; valley mechanism (photoevaporation vs core-powered loss) remains degenerate |
| Vach et al., *Occurrence of Small, Short-period Planets Younger than 200 Myr with TESS* | [10.3847/1538-3881/ad3108](https://doi.org/10.3847/1538-3881/ad3108) | 2024 | 7,219 young stars in first 4 yr TESS; `≤200 Myr`, `2–8 R⊕`, `1.6–20 d`; injection/recovery completeness | Age-dependent short-period correction; useful for young systems, not mature all-spectral-class baseline | [Machine-readable Table 1](https://content.cld.iop.org/journals/1538-3881/167/5/210/revision2/ajad3108t1_mrt.txt); Table 2 ASCII linked in paper | TESS adds nearby/young stars but has sector-length and stellar-activity selection; paper forward-models mature FGK rates from Kunimoto & Matthews |
| Gould et al., *Frequency of solar-like systems and ice/gas giants beyond the snow line* | [10.1088/0004-637X/720/2/1073](https://doi.org/10.1088/0004-637X/720/2/1073) | 2010 | Six planets from 13 controlled high-magnification microlensing events; typical host `~0.5 M☉`; `-4.5<log q<-2`; separations roughly 3× snow line | Outer giant prior in mass ratio/separation; bridge beyond transit period range, especially low-mass hosts | [Paper Table 2 ASCII](https://iopscience.iop.org/0004-637X/720/2/1073/suppdata/apj342667t2_ascii.txt?doi=10.1088/0004-637X/720/2/1073) | Directly probes beyond snow line, unlike Kepler; small sample and giant-only, no small-planet radius law |

## Evidence

### Hsu et al. (2020)

- “We present robust planet occurrence rates for *Kepler* planet candidates around M stars for planet radii *R_p* = 0.5–4 R⊕ and orbital periods *P* = 0.5–256 d” (Abstract).
- “We apply a set of selection criteria to select a sample of 1746 *Kepler* M dwarf targets that host 89 associated planet candidates” (Abstract).
- “We estimate a habitable zone occurrence rate of … 0.33 … for planets with 0.75–1.5 R⊕ size” (Abstract; equation graphic supplies uncertainty).
- “The occurrence rates … are sensitive to the choice of prior … 4.2 … or 8.4 … planets per M dwarf” over the stated grid (Abstract). Treat this as a model-uncertainty warning, not a single truth.
- Grid edges are explicitly stated: “The bin edges for this study are P = {0.5, 1, 2, 4, 8, 16, 32, 64, 128, 256} d and R_p = {0.5, 1, 1.5, 2, 2.5, 3, 4} R⊕” (§2.1).

### Kunimoto & Matthews (2020)

- “We present exoplanet occurrence rates estimated with approximate Bayesian computation for planets with radii between 0.5 and 16 R⊕ and orbital periods between 0.78 and 400 days orbiting FGK dwarf stars” (Abstract).
- “We base our results on an independent planet catalog compiled from our search of all ∼200,000 stars observed over the Kepler mission, with precise planetary radii supplemented by Gaia DR2-incorporated stellar radii” (Abstract).
- “We take into account detection and vetting efficiency, planet radius uncertainty, and reliability against transit-like noise signals in the data” (Abstract).

### Hardegree-Ullman et al. (2019)

- “Our spectroscopic observations have allowed us to constrain spectral type, temperatures, and, in some cases, metallicities for 337 out of 561 probable mid-type M dwarfs” (Abstract).
- “Within the *Kepler* field, there are seven M3 V to M5 V stars that host 13 confirmed planets between 0.5 and 2.5 Earth radii and at orbital periods between 0.5 and 10 days” (Abstract).
- “We compute precise (∼3%) stellar radii and masses” (Abstract). This supports using the source as a mid-M stellar-property anchor, not a large all-M grid.

### Bryson et al. (2021)

- “We provide the first analysis in terms of star-dependent instellation flux” (Abstract).
- “We define η⊕ as the HZ occurrence of planets with radii between 0.5 and 1.5 R⊕ orbiting stars with effective temperatures between 4800 and 6300 K” (Abstract).
- “Our results are corrected for catalog completeness and reliability” (Abstract).
- “We compute a population model in terms of planet radius and instellation flux … radius range 0.5 R⊕ to 2.5 R⊕ and the instellation flux range 0.2 to 2.2 times Earth’s insolation” (§1.2).
- “Data supporting completeness characterization … are only supplied for orbital periods of 500 days or less, requiring extrapolation … beyond these orbital periods” (§1). This is why the generator should not extrapolate the HZ grid as if it were measured at arbitrarily long periods.

### Mulders et al. (2015)

- “The different bins for M, K, G, and F stars have median masses of 0.35, 0.7, 0.9, and 1.1 M☉” (§2; Table 1).
- “The occurrence of Earth- to Neptune-sized planets (1–4 R⊕) is successively higher toward later spectral types … planets around M stars occur twice as frequently as around G stars, and thrice as frequently as around F stars” (Abstract).
- “A drop in planet occurrence is evident at all spectral types inward of a ∼10 day orbital period, with a plateau further out” (Abstract).
- “The distance from the star where this drop occurs is stellar mass dependent, and scales with semi-major axis as the cube root of stellar mass” (Abstract).
- “The curves can be matched … by shifting the semi-major axis by a factor 1.6, 1.4, and 1.2 for M, K, and G stars” (§4), while the absolute normalization remains model/catalog dependent.

### Berger et al. (2020)

- “We measure the stellar mass dependence of the planet radius valley to be … = 0.26+0.21−0.16” (Abstract; equation graphic).
- “The fraction of super-Earths (1–1.8 R⊕) to sub-Neptunes (1.8–3.5 R⊕) increases from 0.61 ± 0.09 at young ages (<1 Gyr) to 1.00 ± 0.10 at old ages (>1 Gyr)” (Abstract).
- “The gap location increases in planet radius with increasing incident flux” (§4.1.1).
- “The gap location … increasing from 1.67 R⊕ at M★ < 0.81 M☉ to 2.05 R⊕ at M★ > 1.18 M☉” (§4.1.1).

### Vach et al. (2024)

- “Using our own detection pipeline, we search a magnitude-limited sample of 7219 young stars (≲200 Myr) observed in the first 4 yr of TESS for small (2–8 R⊕), short period (1.6–20 days) transiting planets” (Abstract).
- “The completeness of our survey is characterized by a series of injection and recovery simulations” (Abstract).
- “We derive an occurrence rate of 35+13−10% for mini-Neptunes and 27+10−8% for super-Neptunes from the 2 minute cadence data” (Abstract; equation graphics).
- “We consistently find a mild increase in the occurrence of super-Neptunes and a significant increase in the occurrence of Neptune-sized planets with orbital periods of 6.2–12 days when compared to their mature counterparts” (Abstract).

### Gould et al. (2010)

- “We present the first measurement of the planet frequency beyond the ‘snow line,’ for the planet-to-star mass-ratio interval −4.5 < log q < −2” (Abstract).
- “We find … (0.36 ± 0.15) dex−2 at the mean mass ratio q = 5 × 10−4” (Abstract; equation graphic).
- “The sampled host stars have a typical mass M_host ∼ 0.5 M☉” (Abstract).
- “This corresponds to deprojected separations roughly three times the ‘snow line’” (Abstract).
- “The determination is based on a sample of six planets detected from intensive follow-up observations of high-magnification … microlensing events during 2005–2008” (Abstract).

## Gaps and stitching rules

- **A stars / hot hosts:** the cited completeness-corrected grids are effectively F–M; no robust radius–period occurrence grid here covers A stars. Use the nearest F-grid host-temperature dependence only as an explicitly labeled extrapolation, widen uncertainty, and keep giant occurrence separate.
- **Small planets at long periods / beyond the snow line:** Kepler completeness is explicitly characterized only to 500 d in Bryson et al.; Hsu stops at 256 d. Do not claim a measured small-planet grid beyond those limits. Use a declining/extrapolated prior only as a model choice, with Gould microlensing supplying a separate ice/gas-giant channel.
- **Mid/late-M beyond 10 d:** Hardegree-Ullman’s strongest constraint is `0.5–10 d`; Hsu is early-M/late-K dominated. Blend by host mass/temperature with Hsu as baseline and Hardegree-Ullman as a short-period likelihood correction; do not extrapolate the seven-host result.
- **Giant planets in transit grids:** Hsu’s M sample has no useful large-planet leverage; microlensing is the relevant outer-regime constraint. Keep the outer-giant draw independent of the small-planet radius–period process.
- **Radius valley below the Kepler FGK regime:** Berger’s mass range includes low-mass hosts but its planet-host sample is not an occurrence-completeness grid. Apply its measured trend as a classification prior, not as a replacement for Hsu/FGK rates; mark M-dwarf valley behavior as uncertain.
- **Snow-line location:** Gould gives separations relative to the snow line and a typical host mass, not a universal physical snow-line law. Compute the generator’s snow line from its stellar/disk model, then use microlensing only to normalize outer giant/ice-giant occurrence.
- **TESS selection:** TESS sector baselines, stellar activity, and young-star demographics make Vach et al. a targeted evolutionary correction. It should not overwrite mature Kepler grids or be applied to all spectral classes.
