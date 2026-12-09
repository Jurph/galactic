# Debris-belt and exozodiacal-dust sources

## Recommendation

These are starting priors, not accepted project constants. Every percentage below is either an **observed, completeness-limited detection floor**, a **model result**, or a **Solar System anchor**.

- **Outer/cold belt, detected:** far-IR survey detection floors are ≥24 ± 5% for A stars at 100 µm (Thureau et al. 2014; **observation, survey floor**), 17.1% for F–K stars with lower rates toward later types (DEBRIS, Sibthorpe et al. 2018; **observation, survey floor**), and 20.2 ± 2% for nearby FGK (DUNES; **observation, survey floor**). The exact M-star incidence is **not observed**. None of these is the fraction of stars with a Sol-like belt: Vitense et al.'s modeled Kuiper belt has f_d ~ 10^-7, below Herschel detectability.
- **Outer/cold belt, intrinsic (model):** the DEBRIS steady-state fit is "compatible with all stars being born with a narrow belt that then undergoes collisional grinding", and predicts today's Kuiper belt sits "close to the median of the population" (Sibthorpe et al. 2018; **model result**). Candidate: every F–K star is born with an outer planetesimal belt; about half keep one at least as bright as Sol's Kuiper belt. This is the only published bridge from detection floors to Sol-level belts found here, and it is model-dependent.
- **Age:** impose a declining maximum dust luminosity (roughly the steady-state collisional model f_max proportional to age^-1; **model result**, Wyatt 2008), while allowing stochastic young/impact outliers. The observed Spitzer sample reports a slow decline after 1 Gyr; exact spectral-type/age intrinsic belt probabilities remain underconstrained.
- **Radius:** for a resolved cold belt use R = R_sun (L_star/L_sun)^0.19, with 17% intrinsic scatter (**observation/model interpretation**, Matra et al. 2018), and then broaden for unresolved/selection effects. Do not equate blackbody radius with physical radius: Sibthorpe et al. find 7--40 AU blackbody radii, scaling to about 40 AU with realistic grains.
- **Warm inner belt:** use no claimed universal intrinsic rate. Spitzer's 24-um FG rate is 4.2^{+2.0}_{-1.1}% (**observation, detection floor**) and 70-um 16.4^{+2.8}_{-2.9}% (**observation, detection floor**); warm excesses depend strongly on age, photospheric calibration, and temperature degeneracy. HOSTS constrains HZ dust rather than asteroid-belt incidence: median 3 zodis around Sun-like stars, ~20% significantly dustier (**model fit to observation**), with 23/48-zodi 1-sigma sensitivity for early/Sun-like stars. Bright warm dust is ~1% of young (<120 Myr) Sun-like stars and 1 in 10,000 of old ones (Kennedy & Wyatt 2013; **observation, WISE detection floor**). Martin & Livio (2013) place asteroid belts at the snow line, just inside a giant planet, and argue compact belts may be uncommon because fewer than 4% of known giant exoplanets lie outside the snow line (**observation with an explicit selection-effect caveat, plus speculative interpretation**).
- **Collision-made belts:** enable a transient warm/high-f state after giant impacts, but do not make it the default belt origin. Debris from a Moon-forming impact would be detectable at 24 µm for ~25 Myr; its vapour condensates deplete in ~1000 yr (Jackson & Wyatt 2012; **model result**). The low fraction of 10–100 Myr stars with warm dust then implies that ≲10% of stars form terrestrial planets through such impacts (same paper; **model inference**). Kennedy & Wyatt (2013) find random main-sequence collisions too infrequent to explain the young-star rate on their own (**model result**). A collisionally produced *long-lived parent-body belt* is possible only if substantial large fragments remain; the Solar asteroid belt is not evidence for an exploded planet (its very low mass and compositional diversity conflict with that origin; Solar System anchor/interpretation).
- There is no observed, completeness-corrected probability for belt occurrence jointly by spectral type, age, metallicity, binarity, or planet architecture at Solar-system dust levels. Treat metallicity and planet correlations as unknown/weak rather than inventing a correction; binary truncation is a physical prior, not a measured universal rate.
- A separately verified, model-dependent Solar asteroid-belt dust fractional luminosity was not found in the primary sources used here; do not silently substitute the Kuiper-belt f_d.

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

## Unresolved questions and limits

- No survey here measures intrinsic A/F/G/K/M outer-belt occurrence down to f_d ~10^-7; the quoted Herschel/Spitzer rates are sensitivity floors.
- No observed sample gives a robust warm asteroid-belt rate jointly by spectral type and age after correcting temperature/composition and photospheric-selection effects.
- No completeness-corrected count of stars with a belt at least as bright as Sol's Kuiper belt was found; Sibthorpe et al.'s "half of stars" is a steady-state model inference, and the 17–24% detection floors must not stand in for it.
- The requested metallicity, binarity, low-mass-planet/giant-planet correlation, and collision-made long-lived-belt probabilities have no single established observed answer. They should remain explicit model switches/uncertainties.
