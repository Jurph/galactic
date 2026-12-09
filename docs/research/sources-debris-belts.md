# Debris-belt and exozodiacal-dust sources

## Recommendation

These are starting priors, not accepted project constants. Every percentage below is either an **observed, completeness-limited detection floor**, a **model result**, or a **Solar System anchor**.

- **Outer/cold belt, detected:** far-IR survey detection floors are ≥24 ± 5% for A stars at 100 µm (Thureau et al. 2014; **observation, survey floor**), 17.1% for F–K stars with lower rates toward later types (DEBRIS, Sibthorpe et al. 2018; **observation, survey floor**), and 20.2 ± 2% for nearby FGK (DUNES; **observation, survey floor**). None of these is the fraction of stars with a Sol-like belt: Vitense et al.'s modeled Kuiper belt has f_d ~ 10^-7, below Herschel detectability.
- **M dwarfs:** DEBRIS detects 2 of 94 (2.1^{+2.7}_{-0.7}%), but that survey is about ten times shallower in fractional luminosity versus belt radius than the FGK one; observed at the same depth, the K-star rate would be statistically consistent with it, so "the incidence of debris disks does not appear to drop from the K subsample to the M subsample" (Lestrade et al. 2025; **observation, depth-matched comparison, not a completeness correction**). The AFGK-fitted steady-state population is also consistent with the lack of detected M-dwarf disks (Morey & Lestrade 2014; **model result**). Candidate: apply the F–K outer-belt rule to M dwarfs, flagged as resting on two detections.
- **Outer/cold belt, intrinsic (model):** the DEBRIS steady-state fit is "compatible with all stars being born with a narrow belt that then undergoes collisional grinding", and predicts today's Kuiper belt sits "close to the median of the population" (Sibthorpe et al. 2018; **model result**). Candidate: every F–K star is born with an outer planetesimal belt; about half keep one at least as bright as Sol's Kuiper belt. This is the only published bridge from detection floors to Sol-level belts found here, and it is model-dependent.
- **Age:** impose a declining maximum dust luminosity (roughly the steady-state collisional model f_max proportional to age^-1; **model result**, Wyatt 2008), while allowing stochastic young/impact outliers. The observed Spitzer sample reports a slow decline after 1 Gyr; exact spectral-type/age intrinsic belt probabilities remain underconstrained.
- **Radius:** for a resolved cold belt use R = R_sun (L_star/L_sun)^0.19, with 17% intrinsic scatter (**observation/model interpretation**, Matra et al. 2018), and then broaden for unresolved/selection effects. Do not equate blackbody radius with physical radius: Sibthorpe et al. find 7--40 AU blackbody radii, scaling to about 40 AU with realistic grains.
- **Warm inner belt:** use no claimed universal intrinsic rate. Spitzer's 24-um FG rate is 4.2^{+2.0}_{-1.1}% (**observation, detection floor**) and 70-um 16.4^{+2.8}_{-2.9}% (**observation, detection floor**); warm excesses depend strongly on age, photospheric calibration, and temperature degeneracy. AKARI 18 µm finds 2.8 ± 0.6% of A–K stars with warm (≳150 K) excess (Fujiwara et al. 2013) and ~8% in a deeper 678-star sample (Ishihara et al. 2017); both are **observation, detection floors**. The largest census (Gaia × WISE × Spitzer, Mizuki et al. 2024) gives 22 µm warm-excess frequencies of 9.15 ± 0.40% (late-B/A), 1.31 ± 0.09% (F), 0.46 ± 0.06% (G), 0.70 ± 0.07% (K) and 0.45 ± 0.09% (M): "relatively flat for both low- and intermediate-mass stars, with a jump at 7000 K" (**observation, sensitivity-limited floors**). HOSTS constrains HZ dust rather than asteroid-belt incidence: median 3 zodis around Sun-like stars, ~20% significantly dustier (**model fit to observation**), with 23/48-zodi 1-sigma sensitivity for early/Sun-like stars. Near-IR hot exozodi (~1% of stellar flux, much hotter than an asteroid belt) appear in 11% of an unbiased 85-star sample (Ertel et al. 2014) and 28^{+8}_{-6}% of a biased 42-star sample (Absil et al. 2013); **observation, detection floors, not asteroid belts**. Bright warm dust is ~1% of young (<120 Myr) Sun-like stars and 1 in 10,000 of old ones (Kennedy & Wyatt 2013; **observation, WISE detection floor**). Martin & Livio (2013) place asteroid belts at the snow line, just inside a giant planet, and argue compact belts may be uncommon because fewer than 4% of known giant exoplanets lie outside the snow line (**observation with an explicit selection-effect caveat, plus speculative interpretation**).
- **Collision-made belts:** enable a transient warm/high-f state after giant impacts, but do not make it the default belt origin. Debris from a Moon-forming impact would be detectable at 24 µm for ~25 Myr; its vapour condensates deplete in ~1000 yr (Jackson & Wyatt 2012; **model result**). Across a whole giant-impact stage, ~0.4 Earth masses are ejected and the infrared excess stays above the stellar flux for ~100 Myr, sometimes ~10× it right after an impact (Genda et al. 2015; **model result**). Both papers infer from the observed warm-disk fraction that only about 10% of stars form Sol-like terrestrial planets through giant impacts (**model inference**). The breakup of a single Ceres-sized body at 6 AU stays detectable in the mid-IR from 30 pc for ~10^6 yr, its asymmetry for a few 10^5 yr (Kral et al. 2015; **model result**). Kennedy & Wyatt (2013) find random main-sequence collisions too infrequent to explain the young-star rate on their own (**model result**). A collisionally produced *long-lived parent-body belt* is possible only if substantial large fragments remain; the Solar asteroid belt is not evidence for an exploded planet (its very low mass and compositional diversity conflict with that origin; Solar System anchor/interpretation).
- There is no observed, completeness-corrected probability for belt occurrence jointly by spectral type, age, metallicity, binarity, or planet architecture at Solar-system dust levels. Metallicity has no effect on A-star belt incidence (Thureau et al. 2014); among *known* disk hosts, those with planets are more metal-rich than those without (Cao et al. 2023 catalog; **observation, not completeness-corrected**). A-star belts occur in single and multiple systems at similar rates (Thureau et al. 2014); binary perturbation of planetesimal belts is otherwise a model question (e.g. Xie, Zhou & Ge 2010 for α Cen B; **model result**).
- A separately verified, model-dependent Solar asteroid-belt dust fractional luminosity was not found in the primary sources used here; do not silently substitute the Kuiper-belt f_d.

## Adopted (2026-12-08)

`belts.py` (GENERATION.md §3.7) takes the model bridge, not the detection floors: every star gets an outer belt placed by Matrà et al. with `f` log-normal around Vitense et al.'s 10⁻⁷ (σ 1.14 dex, Sibthorpe et al.'s birth spread), which shows ~19% of belts above ~10× the Kuiper belt against DEBRIS's 17.1%. The same rule covers M dwarfs (Lestrade et al. 2025) and A stars (Thureau et al. 2014). Inner belts follow Martin & Livio's giant-beyond-the-snow-line architecture with Sol's main-belt mass, since no exoplanet measurement constrains that mass. Giant-impact debris shows for Jackson & Wyatt's ~25 Myr with Genda et al.'s 0.4 M⊕. Not adopted yet: age decline of `f`, warm exozodiacal dust, measured disks of named stars.

## Sources

| Citation | DOI (Crossref-verified) | Year | Sample & coverage | What it gives the generator | Machine-readable data | Supersedes / tensions |
|---|---|---:|---|---|---|---|
| Eiroa et al., “DUst around NEarby Stars: survey observational results” (DUNES) | [10.1051/0004-6361/201321050](https://doi.org/10.1051/0004-6361/201321050) | 2013 | Herschel/PACS nearby FGK; 100/160 um plus selected SPIRE | 20.2 +/- 2% detected excess rate; sensitivity reaches several times the EKB, not an EKB analogue | [arXiv:1305.0155](https://arxiv.org/abs/1305.0155) | Detection floor; background galaxies and faint excess classification limit the rate |
| Thureau et al., “An unbiased study of debris discs around A-type stars with Herschel” | [10.1093/mnras/stu1864](https://doi.org/10.1093/mnras/stu1864) | 2014 | DEBRIS: 86 main-sequence A stars at 100/160 µm | ≥24 ± 5% detected at 100 µm (**observation/floor**), similar to F/G/K; no metallicity effect; single and multiple systems at similar rates | [paper](https://academic.oup.com/mnras/article/445/3/2558/1040878) | Lower than earlier A-star rates; young, hot A stars dominate detections |
| Sibthorpe et al., “Analysis of the Herschel DEBRIS Sun-like star sample” | [10.1093/mnras/stx3188](https://doi.org/10.1093/mnras/stx3188) | 2018 | 275 F--K stars in DEBRIS; nearest ~90 of each A--M type | 47/275 = 17.1^{+2.6}_{-2.3}% detected (**observation/floor**); detected f ~10^-5, blackbody radii 7--40 AU; later types lower; steady-state model where all stars are born with a narrow belt and Sol's Kuiper belt is near the median (**model**) | [arXiv:1803.00072](https://arxiv.org/abs/1803.00072) | Model cannot explain hot-dust or very bright systems (transient events) |
| Matra et al., “An Empirical Planetesimal Belt Radius--Stellar Luminosity Relation” | [10.3847/1538-4357/aabcc4](https://doi.org/10.3847/1538-4357/aabcc4) | 2018 | 26 resolved mm Edgeworth--Kuiper analogues | R proportional to L^0.19; intrinsic scatter ~17% (**observation/model fit**); physical placement prior | [arXiv:1804.01094](https://arxiv.org/abs/1804.01094) | Selection bias can reproduce slope/intercept but not low scatter; relation is not proven causal |
| Trilling et al., “Debris Disks around Sun-like Stars” | [10.1086/525514](https://doi.org/10.1086/525514) | 2008 | Nearly 200 FGK at Spitzer 24/70 um; combined AFGKM sample >350 | 24-um FG 4.2^{+2.0}_{-1.1}%; 70-um FG 16.4^{+2.8}_{-2.9}% (**observation/floors**); rates statistically similar A--K with possible later-type decline | [arXiv:0710.5498](https://arxiv.org/abs/0710.5498) | Older heterogeneous sample; 24-um excess is warm dust, not necessarily a resolved asteroid belt |
| Vitense, Krivov, Kobayashi & Lohne, “An improved model of the Edgeworth-Kuiper debris disk” | [10.1051/0004-6361/201118551](https://doi.org/10.1051/0004-6361/201118551) | 2012 | Debiased TNO population plus New Horizons/COBE constraints; collisional model | Solar Kuiper-belt f_d ~10^-7 (**Solar System anchor/model**); exact analogue would not be detected by Herschel/PACS at 10 pc | [arXiv:1202.2257](https://arxiv.org/abs/1202.2257) | Model-dependent small-body extrapolation; not a population frequency |
| Ertel et al., “HOSTS Survey for Exozodiacal Dust: complete survey” | [10.3847/1538-3881/ab7817](https://doi.org/10.3847/1538-3881/ab7817) | 2020 | LBTI N-band nulling; 38 stars, 10 significant excesses | 1-sigma median sensitivity 23 zodis early type/48 Sun-like; Sun-like best-fit median 3 zodis, ~20% significantly dustier (**observations + model fit**); not an asteroid-belt rate | [arXiv:2003.03499](https://arxiv.org/abs/2003.03499) | HZ surface-density metric; cold-dust correlation but no age/spectral-type correlation |
| Wyatt, “Evolution of Debris Disks” (review) | [10.1146/annurev.astro.45.051806.110525](https://doi.org/10.1146/annurev.astro.45.051806.110525) | 2008 | Review of steady-state collisional evolution and surveys | f_max declining approximately as t^-1 (**model result**); useful age envelope, not an intrinsic occurrence law | [review PDF](https://w.astro.berkeley.edu/~kalas/disksite/library/wyatt08a.pdf) | Steady state cannot explain all transient/impact systems |
| Kennedy & Wyatt, “The bright end of the exo-Zodi luminosity function” | [10.1093/mnras/stt900](https://doi.org/10.1093/mnras/stt900) | 2013 | WISE 12 µm warm dust around Sun-like stars | Bright warm dust ~1% of <120 Myr stars, 1 in 10,000 of >Gyr stars (**observation/floor**); two-component model: initial massive warm disks plus random collisions (**model**) | [arXiv:1305.6607](https://arxiv.org/abs/1305.6607) | Cometary delivery from outer belts not ruled out |
| Martin & Livio, “On the formation and evolution of asteroid belts and their potential significance for life” | [10.1093/mnrasl/sls003](https://doi.org/10.1093/mnrasl/sls003) | 2013 | Disc snow-line models; warm-dust temperatures; giant-exoplanet locations | Asteroid belts at the snow line, just inside a giant planet (**model + observation**); <4% of known giants outside the snow line, so compact belts may be uncommon (**observation with selection caveat; speculative**) | [arXiv:1211.0023](https://arxiv.org/abs/1211.0023) | RV/transit giant samples are biased against wide orbits; the authors state this caveat |
| Jackson & Wyatt, “Debris from terrestrial planet formation: the Moon-forming collision” | [10.1111/j.1365-2966.2012.21546.x](https://doi.org/10.1111/j.1365-2966.2012.21546.x) | 2012 | N-body/collisional model of Moon-forming impact debris over 10 Myr | Debris detectable at 24 µm for ~25 Myr; condensates gone in ~1000 yr; ≲10% of stars form terrestrial planets via giant impacts, from warm-dust statistics (**model results**) | [arXiv:1206.4190](https://arxiv.org/abs/1206.4190) | Lifetime depends on the poorly constrained debris size distribution |
| Leinhardt & Stewart, “Collisions between gravity-dominated bodies I: outcome regimes and scaling laws” | [10.1088/0004-637X/745/1/79](https://doi.org/10.1088/0004-637X/745/1/79) | 2012 | Impact-regime analytic/numerical scaling | Regime-dependent largest-remnant and fragment outcomes (**model**); use for whether an impact leaves a swarm | [publisher](https://doi.org/10.1088/0004-637X/745/1/79) | Outcome depends on mass ratio, velocity, angle and structure; no belt occurrence rate |
| DeMeo & Carry, “Solar System evolution from compositional mapping of the asteroid belt” | [10.1038/nature12908](https://doi.org/10.1038/nature12908) | 2014 | Solar asteroid-belt mass/composition synthesis | Present belt is highly depleted and compositionally diverse (**Solar System observation/interpretation**); rejects a single exploded-planet parent as explanation | [publisher](https://doi.org/10.1038/nature12908) | A Solar System argument, not exobelt statistics |
| Nesvorny et al., “Identification and dynamical properties of asteroid families” | [10.2458/azu_uapress_9780816532131-ch016](https://doi.org/10.2458/azu_uapress_9780816532131-ch016) | 2015 | Dynamical/compositional Solar asteroid-family analysis | Collisional families are the observed body-to-swarm pathway (**Solar System observation/model**); useful collision-family analogue | [publisher](https://doi.org/10.2458/azu_uapress_9780816532131-ch016) | Families are not evidence that the whole belt came from one destroyed planet |
| Lestrade et al., “Debris disks around M dwarfs: The Herschel DEBRIS survey” | [10.1051/0004-6361/202451673](https://doi.org/10.1051/0004-6361/202451673) | 2025 | 94 DEBRIS M dwarfs, uniform Herschel/PACS photometry | 2.1^{+2.7}_{-0.7}% detected; survey ~10× shallower than FGK; depth-matched K rate consistent with M (**observation**) | [arXiv:2502.04441](https://arxiv.org/abs/2502.04441) | Rests on two detections; authors note they may be unrepresentative |
| Morey & Lestrade, “On the steady state collisional evolution of debris disks around M dwarfs” | [10.1051/0004-6361/201322567](https://doi.org/10.1051/0004-6361/201322567) | 2014 | Steady-state collisional model fitted to AFGK data, applied to M dwarfs | AFGK disk population consistent with the observed lack of M-dwarf disks (**model**) | [arXiv:1404.1954](https://arxiv.org/abs/1404.1954) | Assumes a bimodal initial disk-mass distribution |
| Fujiwara et al., “AKARI/IRC 18 µm survey of warm debris disks” | [10.1051/0004-6361/201219841](https://doi.org/10.1051/0004-6361/201219841) | 2013 | AKARI all-sky 18 µm × Tycho-2 A–M dwarfs | 24 warm candidates; apparent frequency 2.8 ± 0.6% (**observation/floor**); FGK warm dust too warm for steady state | [arXiv:1211.6365](https://arxiv.org/abs/1211.6365) | All-sky depth; Japan-led |
| Ishihara et al., “Faint warm debris disks around nearby bright stars explored by AKARI and IRSF” | [10.1051/0004-6361/201526215](https://doi.org/10.1051/0004-6361/201526215) | 2017 | 678 nearby main-sequence stars with AKARI 18 µm detections; IRSF photospheres | 53 candidates, ~8% (**observation/floor**); ≥9 too dusty for steady state | [arXiv:1608.04480](https://arxiv.org/abs/1608.04480) | Japan-led |
| Mizuki et al., “Frequencies of Warm Debris Disks Based on Point Source Catalogs of Spitzer, WISE, and Gaia” | [10.3847/1538-3881/ad3df8](https://doi.org/10.3847/1538-3881/ad3df8) | 2024 | Gaia main-sequence stars × WISE W3/W4 × Spitzer 24 µm; 373/485/255 reliable excesses | 22 µm frequencies by type: late-B/A 9.15%, F 1.31%, G 0.46%, K 0.70%, M 0.45% (**observation/floors**); flat below 7000 K | [arXiv:2404.03907](https://arxiv.org/abs/2404.03907) (Table 4) | Largest census; frequencies depend on survey sensitivity; Japan-led |
| Genda, Kobayashi & Kokubo, “Warm Debris Disks Produced by Giant Impacts During Terrestrial Planet Formation” | [10.1088/0004-637X/810/2/136](https://doi.org/10.1088/0004-637X/810/2/136) | 2015 | High-resolution giant-impact simulations plus collisional cascade | ~0.4 M⊕ ejected; excess above stellar IR for ~100 Myr; ~10% Sol-like terrestrial formation probability (**model**) | [arXiv:1508.00977](https://arxiv.org/abs/1508.00977) | Longer bright phase than Jackson & Wyatt's single-impact ~25 Myr because it sums a whole impact stage; Japan-led |
| Kral et al., “Signatures of massive collisions in debris discs” | [10.1051/0004-6361/201424309](https://doi.org/10.1051/0004-6361/201424309) | 2015 | LIDT-DD coupled collisional/dynamical model of a Ceres-sized breakup at 6 AU | Mid-IR detectable from 30 pc for ~10^6 yr; asymmetric for a few 10^5 yr (**model**) | [arXiv:1409.7609](https://arxiv.org/abs/1409.7609) | One breakup geometry; France-led |
| Absil et al., “A near-infrared interferometric survey of debris-disc stars. III” | [10.1051/0004-6361/201321673](https://doi.org/10.1051/0004-6361/201321673) | 2013 | 42 A–K stars, CHARA/FLUOR K band | Hot exozodi 28^{+8}_{-6}% of a biased sample (**observation/floor**) | [arXiv:1307.2488](https://arxiv.org/abs/1307.2488) | Hot (near-IR) dust, not asteroid belts; biased sample |
| Ertel et al., “A near-infrared interferometric survey of debris-disk stars. IV” | [10.1051/0004-6361/201424438](https://doi.org/10.1051/0004-6361/201424438) | 2014 | Magnitude-limited (H < 5) 92 stars, VLTI/PIONIER H band | 11% (9/85) bright hot exozodi; falls toward later types, rises with age (**observation/floor**) | [arXiv:1409.6143](https://arxiv.org/abs/1409.6143) | Hot dust or scattered light; does not confirm a cold/hot correlation |
| Cao et al., “A Catalog of Collected Debris Disks” | [10.1088/1674-4527/acd591](https://doi.org/10.1088/1674-4527/acd591) | 2023 | Literature catalog of 1,095 disks; 612-star subsample with full properties | Warm components mostly 100–500 K, cold 30–160 K; 281 one-belt and 331 two-belt systems; only 5 M stars (**observation/catalog synthesis**) | [RAA PDF](https://www.raa-journal.org/issues/all/2023/v23n8/202307/P020240905531704759889.pdf) | Heterogeneous detections; not an occurrence rate; the temperature ranges are bounded by an input sample's 30 and 500 K limits; China-led |
| Xie, Zhou & Ge, “Planetesimal Accretion in Binary Systems: Could Planets Form Around α Centauri B?” | [10.1088/0004-637X/708/2/1566](https://doi.org/10.1088/0004-637X/708/2/1566) | 2010 | 2×10⁴ planetesimals at 0.5–2.5 AU around α Cen B, 24 binary cases | Collision timescale at 1–2 AU ~(1 + 100 i_B)×10³ yr for binary inclination i_B < 10° (**model**) | [arXiv:1001.2614](https://arxiv.org/abs/1001.2614) | One binary; no incidence; Nanjing-led |

## Evidence

### Eiroa et al. (2013)

- “Debris discs have been detected at a fractional luminosity level down to several times that of the Edgeworth-Kuiper belt.” (Abstract.)
- “The incidence rate … increased … to ~20.2% +/- 2%.” (Abstract.)

### Thureau et al. (2014)

- “we find a detection rate ≥24 ± 5 per cent at 100 µm which is similar to the debris disc rate around main-sequence F/G/K-spectral type stars.” (Abstract.)
- “Stellar properties such as metallicity are found to have no effect on the debris disc incidence.” (Abstract.)
- “Debris discs are found around A stars in single systems and multiple systems at similar rates.” (Abstract.)

### Sibthorpe et al. (2018)

- “Analysis of the 275 F-K stars shows that excess emission … was detected around 47 stars, giving a detection rate of 17.1+2.6-2.3 per cent.” (Abstract.)
- “Most detected discs are concentrated at f ~ 10^-5 … blackbody radii 7-40 AU, which scales to ~40 AU for realistic dust properties.” (Abstract.)
- “The excess emission distributions at all wavelengths were fitted with a steady-state evolution model, showing these are compatible with all stars being born with a narrow belt that then undergoes collisional grinding.” (Abstract; model result.)
- “The emission from the present-day Kuiper belt is predicted to be close to the median of the population, suggesting that half of stars have either depleted their Kuiper belts (similar to the Solar System), or had a lower planetesimal formation efficiency.” (Abstract; model result, not a detection.)

### Matra et al. (2018)

- “A belt's distance R … correlates with … luminosity L_star, following R proportional to L_star^0.19 with a low intrinsic scatter of ~17%.” (Abstract.)
- “Observational bias could produce the slope and intercept … but is unable to reproduce its low scatter.” (Abstract.)

### Trilling et al. (2008)

- “The incidence of debris disks is 4.2+2.0-1.1% at 24 um … and 16.4+2.8-2.9% at 70 um for … Sun-like (FG) stars.” (Abstract.)
- “The excess rates for A, F, G, and K stars are statistically indistinguishable.” (Abstract.)
- “The incidence of debris disks declines very slowly beyond ages of 1 billion years.” (Abstract.)

### Vitense et al. (2012)

- “The in-plane optical depth … is ~10^-6 and their fractional luminosity is f_d ~10^-7.” (Abstract.)
- “Exact EKB analogs cannot be detected with present-day instruments such as Herschel/PACS.” (Abstract.)

### Ertel et al. (2020)

- “We estimate a 1 sigma median sensitivity of 23 zodis for early type stars and 48 zodis for Sun-like stars.” (Abstract.)
- “The majority of Sun-like stars have relatively low HZ dust levels (best-fit median: 3 zodis …), while ~20% are significantly more dusty.” (Abstract.)

### Wyatt (2008)

- Paraphrase, not a verbatim quote: the review's steady-state model gives a maximum fractional luminosity that falls roughly as 1/age (model result).
- The review's steady-state envelope is not evidence that every star has a detectable belt.

### Kennedy & Wyatt (2013)

- “We show that the dustiest old (>Gyr) systems like BD+20 307 are 1 in 10,000 occurrences. Bright warm dust is more common around young (<120Myr) systems, with a ~1% occurrence rate.” (Abstract.)
- “random collisions on the main-sequence are too infrequent to explain the high disk occurrence rate for young stars.” (Abstract.)

### Martin & Livio (2013)

- “we propose that asteroid belts are most likely to form in its vicinity” (the snow line; Abstract).
- “We examine existing observations of giant exo-planets and find that less than 4% are at radial locations outside of the snow line. This definitely may be the consequence of observational selection effects.” (Abstract.)
- “the dearth of giant planets outside the snow line may also suggest that compact asteroid belts are not common” (Abstract; speculative).

### Jackson & Wyatt (2012)

- “the Moon-forming impact would have been readily detectable around other stars in Spitzer 24 micron surveys for around 25 Myr after the impact” (Abstract; model result).
- “the condensates deplete rapidly on ~1000 yr timescales, whereas the boulders deplete predominantly dynamically.” (Abstract.)
- “the low fraction of 10-100 Myr stars found to have warm (~150 K) dust implies that F_TPF ~<10%.” (Abstract; F_TPF is the fraction of stars forming terrestrial planets through giant impacts.)

### Leinhardt & Stewart (2012)

- Paraphrase, not a verbatim quote: their scaling separates accretionary, erosive, disruptive and hit-and-run regimes; a collision does not automatically make a long-lived belt.

### DeMeo & Carry (2014) and Nesvorny et al. (2015)

- The asteroid belt's depleted mass and broad taxonomic structure are Solar System constraints, while collisional families are the observed swarm produced by disruption. Neither supplies an extrasolar belt occurrence rate.

### Lestrade et al. (2025)

- “In the M-dwarf subsample, two debris disks have been detected … This result gives a disk detection rate of 2.1^{+2.7}_{-0.7}% at the 68% confidence level” (Abstract.)
- “the survey of the DEBRIS M-dwarf subsample is about ten times shallower than the surveys of the DEBRIS FGK subsamples” (Abstract.)
- “Hence, the incidence of debris disks does not appear to drop from the K subsample to the M subsample of the DEBRIS program, when considering disks in the same region of physical parameter space.” (Abstract.)

### Morey & Lestrade (2014)

- “this disk population, which has been fit to the AFGK data, is still consistent with the observed lack of disks around M dwarfs with Spitzer.” (Abstract; model result.)

### Fujiwara et al. (2013) and Ishihara et al. (2017)

- “We find 24 warm debris candidates including 8 new candidates among A-K stars. The apparent debris disk frequency is estimated to be 2.8 +/- 0.6%.” (Fujiwara et al., Abstract.)
- “We identified 53 debris-disk candidates including eight new detections from our sample of 678 main-sequence stars. The detection rate of debris disks for this work is ~8%” (Ishihara et al., Abstract.)

### Mizuki et al. (2024)

- “We identified 373, 485, and 255-reliable infrared excesses in the mid-infrared archival data at wavelengths of 12, 22, and 24 μm” (Abstract.)
- “these disk frequencies are relatively flat for both low- and intermediate-mass stars, with a jump at 7000 K for all three wavelengths.” (Abstract.)
- Table 4, WISE W4 rows: late-B and A 9.15 ± 0.40, F 1.31 ± 0.09, G 0.46 ± 0.06, K 0.70 ± 0.07, M 0.45 ± 0.09 (per cent; checked against the arXiv HTML table).

### Genda, Kobayashi & Kokubo (2015)

- “We found that ∼0.4 times the Earth's mass is ejected in total throughout the giant impact stage.” (Abstract.)
- “the infrared excess is almost always higher than the stellar infrared flux throughout the giant impact stage (∼100 Myr) and is sometimes ∼10 times higher immediately after a giant impact.” (Abstract.)
- “The observed fraction of stars with warm debris disks indicates that the formation probability of our solar system-like terrestrial planets is approximately 10%.” (Abstract.)

### Kral et al. (2015)

- “The luminosity excess in the breakup's aftermath should be detectable by mid-IR photometry, from a 30 pc distance, over a period of ∼10^6 years that exceeds the duration of the asymmetric phase of the disc (a few 10^5 years).” (Abstract.)

### Absil et al. (2013) and Ertel et al. (2014)

- “yielding an overall occurrence rate of 28+8−6% for our (biased) sample.” (Absil et al., Abstract.)
- “We find an over-all detection rate of bright exozodiacal dust in the H-band of 11% (9 out of 85 targets) and three tentative detections. The detection rate decreases from early type to late type stars and increases with the age of the host star.” (Ertel et al., Abstract.)

### Cao et al. (2023) and Xie, Zhou & Ge (2010)

- “the temperature of warm dust and cold dust in the two-belt systems mostly falls into the range of 100–500 K and 30–160 K, respectively. As a word of caution, these ranges are influenced by the minimum and maximum dust temperatures of 30 and 500 K respectively in the Chen14 sample.” (Cao et al., §3.2.)
- “the planetesimal collision timescale at 1-2 AU is estimated as: T_col^B ∼ (1 + 100i_B) × 10^3 yrs, where 0 < i_B < 10°” (Xie, Zhou & Ge, journal abstract, item 2; model result.)

## Unresolved questions and limits

- No survey here measures intrinsic A/F/G/K/M outer-belt occurrence down to f_d ~10^-7; the quoted Herschel/Spitzer rates are sensitivity floors.
- No observed sample gives a robust warm asteroid-belt rate jointly by spectral type and age after correcting temperature/composition and photospheric-selection effects. Mizuki et al. (2024) is the closest: large, type-resolved, but sensitivity-limited.
- No completeness-corrected count of stars with a belt at least as bright as Sol's Kuiper belt was found; Sibthorpe et al.'s "half of stars" is a steady-state model inference, and the 17–24% detection floors must not stand in for it.
- M-dwarf outer belts rest on two Herschel detections; Lestrade et al. (2025) remove the evidence for a K-to-M drop but cannot establish the rate.
- Metallicity, low-mass-planet/giant-planet correlations, binarity and collision-made long-lived-belt probabilities have no single established observed answer. They should remain explicit model switches/uncertainties.
- **Non-English literature (checked 2026-12-08):** Japanese (J-STAGE, CiNii, 天文月報, ISAS/JAXA; デブリ円盤, 小惑星帯, 暖かいダスト, 赤外線超過), Chinese (天文学进展, 天文学报, 中国科学, ADS with Chinese affiliations; 碎屑盘, 小行星带, 系外黄道尘, 红外超) and French (theses.fr, HAL, SF2A; disque de débris, ceinture d'astéroïdes, poussière exozodiacale) searches found no paper written in those languages that adds an occurrence number. The Japan-, China- and France-led English-language work above is what those communities contributed.
