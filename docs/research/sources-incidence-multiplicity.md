# Incidence and multiplicity sources

## Recommendation
1. Make the first draw a **zero-inflated host-incidence probability** conditioned on stellar `T_eff`/mass; use Yang, Xie & Zhou (2020) as the directly usable DR25/Gaia anchor for Kepler-like (roughly sub-Neptune) planets.
2. Conditional multiplicity should be a Poisson/negative-binomial or clustered draw, not a fixed integer. The SysSim forward model of He, Ford & Ragozzine (2019) is the best architecture implementation pattern; Yang provides a simple temperature-dependent calibration.
3. Add a separate cold-giant branch. For FGKM stars use the California Legacy Survey (CLS-II) broken/semi-major-axis occurrence grid (Fulton et al. 2021), with host-mass and `[Fe/H]` dependence; do not extrapolate its 0.03–30-au RV result to M dwarfs without a prior.
4. For M-dwarf outer planets, use the Suzuki et al. (2016) MOA-II microlensing mass-ratio/separation function as the partial constraint; it is not a host-incidence measurement and should be sampled as a population-rate density.
5. Couple inner small-planet and outer-giant draws only as a weak, explicitly optional correlation; the cited occurrence papers constrain each population better than their joint correlation.
6. Give remnants a separate branch: polluted-WD debris is common enough to model, but surviving self-gravitating planet incidence is not measured. Robert et al. (2024) constrains only short-period **transiting** systems around polluted WDs.

## Sources

| Citation | DOI (Crossref verified) | Year | Sample & coverage | What it gives the generator | Machine-readable data | Supersedes / tensions |
|---|---|---:|---|---|---|---|
| Yang, Xie & Zhou, “Occurrence and Architecture of Kepler Planetary Systems as Functions of Stellar Mass and Effective Temperature” | [10.3847/1538-3881/ab7373](https://doi.org/10.3847/1538-3881/ab7373) | 2020 | Kepler DR25; Gaia-revised main-sequence sample, `T_eff` 3000–7500 K; 101,159 stars and 2,509 reliable planet candidates, `P≤400 d`, `R_p≤20 R⊕`. | Host incidence and conditional multiplicity trend versus `T_eff`/mass: late (`<5000 K`) versus early (`>6500 K`) stars. Use only for the Kepler-like, inner-survey regime. | [arXiv HTML](https://arxiv.org/html/2002.02840); DR25/Gaia inputs linked in §II. | Updates earlier single-number Kepler occurrence by separating fraction of hosts from planets/star. Binary candidates were removed; metallicity and long-period regimes are not measured. |
| He, Ford & Ragozzine, “Architectures of Exoplanetary Systems. I: A Clustered Forward Model…” | [10.1093/mnras/stz2869](https://doi.org/10.1093/mnras/stz2869) | 2019 | Kepler DR25 + Gaia DR2 FGK dwarfs; forward model of periods, radii, multiplicities, transit geometry and detection. | Architecture recipe: zero-planet systems, Poisson number of clusters, zero-truncated Poisson planets/cluster, and correlated period/radius clusters. | [arXiv HTML](https://arxiv.org/html/1907.07773); [SysSimExClusters code](https://github.com/ExoJulia/SysSimExClusters); [simulated catalogues](https://github.com/ExoJulia/SysSimExClusters). | Better than independent fixed-count draws because it fits observed multiplicity and period-ratio distributions. It is a model of the Kepler selection domain, not a Galaxy-wide incidence law. |
| Suzuki et al., “The Exoplanet Mass-Ratio Function from the MOA-II Survey…” | [10.3847/1538-4357/833/2/145](https://doi.org/10.3847/1538-4357/833/2/145) | 2016 | MOA-II 2007–2012; 1,474 alert events, 23 significant planets; median host mass ~0.6 M☉; mass-ratio and projected separation sensitivity. | Outer-planet mass-ratio/separation density for predominantly low-mass hosts; use as the M-dwarf/snow-line partial constraint, not as an incidence fraction by itself. | [MOA-II paper record](https://iopscience.iop.org/article/10.3847/1538-4357/833/2/145); occurrence curves/tables in article. | Complements RV giant surveys in the M-dwarf and snow-line regime; small sample and projected separation mean no clean host-mass/metallicity law. |
| Robert et al., “The frequency of transiting planetary systems around polluted white dwarfs” | [10.1093/mnras/stae1859](https://doi.org/10.1093/mnras/stae1859) | 2024 | 313 metal-polluted WDs with TESS light curves; ULTRACAM/ULTRASPEC ground sample; injected radii dwarf–Kronian and periods 1 h–27 d. | Separate remnant branch. Calibrates detectable short-period transiting/debris incidence and upper limits; **not** the fraction of all surviving planets. | [arXiv HTML](https://arxiv.org/html/2407.21743); injection/recovery methodology in §3. | Modern focused constraint; does not supersede dynamical survival models. Pollution/debris, transiting debris, and self-gravitating survivors must not be conflated. |

## Evidence

### Yang, Xie & Zhou (2020)
- Abstract: “both the fraction of stars with planets and planet multiplicity decrease with increasing stellar temperature and mass.”
- Abstract: “about 75% late-type stars (`T_eff < 5000 K`) have Kepler-like planets with an average planet multiplicity of ∼2.8, while for early-type stars (`T_eff > 6500 K`), this fraction and the average multiplicity fall down to ∼35% and ∼1.8.”
- §II.1: “Applying above conditions, we obtain 101,159 stars in our star sample.”
- §II.1: “Finally, we obtain 2509 planet candidates around 1889 stars in our tranet sample.”
- §II.2: “We remove KOIs that are flagged as false positives … We remove KOIs that have orbital period >400 days …”
- §II.1/Table 1: “No binary” leaves 101,159 stars; therefore its incidence trend is not a clean binary-effect measurement.
- Abstract: “The decreasing trend in the fraction of stars with planets is very significant with ΔAIC > 30, though the trend in planet multiplicity is somewhat tentative with ΔAIC ∼ 5.”

### He, Ford & Ragozzine (2019)
- Abstract: “Models assuming planets with independent periods and sizes do not adequately account for the properties of the multiplanet systems.”
- Abstract: “a clustered point process model for exoplanet periods and sizes provides a significantly better description of the Kepler population, particularly the observed multiplicity and period ratio distributions.”
- Abstract: “0.56^{+0.18}_{−0.15} of FGK stars have at least one planet larger than 0.5 R⊕ between 3 and 300 d.”
- Abstract: “Most of these planetary systems (∼98%) consist of one or two clusters with a median of three planets per cluster.”
- §2.1.1: “In the clustered models we first draw a number of clusters from a Poisson distribution … Then, we draw a number of planets for each cluster from a zero-truncated Poisson (ZTP) distribution.”
- §2.1.1: “The way in which the zero-planet systems are drawn is an important consideration for our models.”

### Fulton et al. (2021), CLS-II
DOI [10.3847/1538-4365/abfcc1](https://doi.org/10.3847/1538-4365/abfcc1) (*ApJS*; arXiv:2105.11584), added after Crossref check.
- Abstract: “We used high-precision radial velocity measurements of FGKM stars to determine the occurrence of giant planets as a function of orbital separation spanning 0.03–30 au.”
- Abstract: “Giant planets are more prevalent at orbital distances of 1–10 au compared to orbits interior or exterior of this range.”
- Abstract: “The increase in planet occurrence at ∼1 au by a factor of ∼4 is highly statistically significant.”
- Abstract: “We measure 14.1^{+2.0}_{−1.8} giant planets per 100 stars with semimajor axes of 2–8 au and 8.9^{+3.0}_{−2.4} giant planets per 100 stars in the range 8–32 au.”
- Abstract: “We corroborate previous findings that giant planet occurrence increases with stellar mass and metallicity.”
- §II: “This methodology detected 177 planets orbiting the 719 stars in the CLS stellar sample.”
- §IV.4: “we computed occurrence across six divisions, in steps of 0.2 M☉ across 0.3–1.5 M☉ and 0.15 dex across −0.5–0.4 dex respectively.”
- §IV.4: “We see the same transition near 0.1 dex in Figure [8].”
- §IV.2: “Due to low completeness beyond our observational baselines, our occurrence results beyond 10 au are highly uncertain.”

### Suzuki et al. (2016)
- Abstract: “We determine the survey sensitivity as a function of planet–star mass ratio, q, and projected planet–star separation, s, in Einstein radius units.”
- Abstract: “We find that the mass-ratio function is not a single power law, but has a change in slope at q ∼ 10−4, corresponding to ∼20 M⊕ for the median host-star mass of ∼0.6 M☉.”
- Abstract: “We find significant planetary signals in 23 of the 1474 alert events.”
- Abstract: “These results imply that cold Neptunes are likely to be the most common type of planets beyond the snow line.”

### Adopted M-dwarf cold prior: Mignon et al. (2025)

[A&A 700, A146](https://doi.org/10.1051/0004-6361/202451142), [open manuscript](https://arxiv.org/html/2502.06553v1#S5.T3).
Section 2 gives 197 local M dwarfs (0.10–0.75 M☉). Table 3 splits at 0.35 M☉ and reports planets per
100 stars; its four usable rates are summarized in GENERATION §3.2. Do not interpret periods
with no detections as either measured zero or measured at their upper limits. Section 7 cautions
that removing long-term trends may underestimate rates.

[Clanton & Gaudi (2016)](https://doi.org/10.3847/0004-637X/819/2/125) fit a separable law in true mass
and semi-major axis beyond about 2 AU by synthesizing microlensing, RV and imaging. Its outer cutoff
and separation slope are weakly constrained. It is an alternative, not an independent draw to add
over the same domain. Suzuki measures mass ratio and projected separation, so it cannot directly
fill the unsampled HARPS cells.

### Robert et al. (2024)
- Abstract: “Within a sample of 313 metal-polluted white dwarfs with available TESS light curves, two systems known to have irregular transits were blindly recovered … with no new detections, yielding a transit fraction of 0.8^{+0.6}_{−0.4} per cent.”
- Abstract: “Planet detection sensitivities are determined using simulated transit injection and recovery for all light curves, producing upper limit occurrences over radii from dwarf to Kronian planets, with periods from 1 h to 27 d.”
- Abstract: “The dearth of short-period, transiting planets orbiting polluted white dwarfs is consistent with engulfment during the giant phases of stellar evolution.”
- §1: “At least 25 per cent of white dwarfs exhibit signatures of planetary systems, which include emission from circumstellar dust and gas, photospheric metals … and transits.” This is a planetary-system/debris signature fraction, not a surviving-planet fraction.
- Abstract: “the small sample size precludes statistical confidence in this result.”

## Gaps

- **All planets vs Kepler-like planets:** Yang and He are restricted by transit completeness, radii and periods. No cited source establishes a Galaxy-wide probability that *any* planet exists around each stellar type. Use their incidence only as a labeled inner/survey-domain component; retain a broad prior outside it.
- **Metallicity dependence of small-planet incidence:** the selected Yang result varies `T_eff`/mass, not `[Fe/H]`; do not invent a metallicity slope. For small planets, condition on mass/temperature and leave metallicity dependence weak or unresolved.
- **Long-period small planets:** Yang cuts at 400 d. Bryson et al. (2021; [DOI](https://doi.org/10.3847/1538-3881/abc418)) constrain the small-planet population in the habitable zone by bounding Kepler completeness beyond 500 d. This does not provide a general multi-year small-planet grid outside that flux domain.
- **Outer giants around M dwarfs:** CLS contains FGKM stars but its host-mass trend is analyzed over 0.3–1.5 M☉ and is not a dedicated M-dwarf census. Suzuki constrains mass-ratio/separation occurrence, not a direct host-incidence probability or metallicity trend.
- **Beyond ~10 au giants:** CLS explicitly reports low completeness; direct imaging and microlensing are complementary but do not provide one homogeneous FGKM occurrence grid.
- **Inner-small/outer-giant correlation:** the listed occurrence studies do not provide a robust, completeness-corrected joint conditional distribution. Implement at most a weak latent disk-mass/metallicity correlation and expose it as a model choice; do not claim a measured correlation coefficient.
- **White-dwarf survivors and other remnants:** pollution/debris signatures (at least 25% in Robert’s introduction) and short-period transiting fraction (0.8% in its TESS sample) cannot identify the fraction of surviving planets at all separations. Keep a remnant branch with an unresolved survival prior and a separate observable debris/transit branch; never set it to zero solely because the main-sequence generator rejects remnants.
- **Binarity:** Yang removes Gaia binary candidates, so it cannot quantify suppression/enhancement. A clean, host-property-matched intrinsic binarity effect is not supplied by these sources; leave it unresolved rather than applying a universal multiplicative penalty.
