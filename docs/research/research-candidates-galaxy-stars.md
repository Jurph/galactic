# Candidate research answers: Galaxy and Stars

These are candidate implementation values, not accepted changes to the generator. “Direct” means a measured catalogue/fit; “model” means an inference or extrapolation. Ratios that depend on an arbitrary aperture are stated explicitly.

## Galaxy (§1)

### Bulge/disk normalization [1.1]
- **Observation:** there is no single local “bulge/disk ratio”: at the solar circle the bulge/bar density is a tiny tail of the disk, while an integrated bulge-to-disk mass ratio is aperture-dependent. Milky Way reviews give stellar bulge/bar mass about `1.5–2.0e10 Msun` and disk stellar mass about `4–5e10 Msun` (roughly **0.3–0.45 integrated**). At `R=Rsun≈8.2 kpc`, use a smooth bulge+disk model and expect **rho_bulge/rho_disk ~10^-3–10^-2** (not the integrated ratio).
- **Candidate:** retain a separate integrated component weight of `B/D=0.35` (lognormal scatter 0.25 dex), but normalize the local draw with `f_bulge(Rsun)=0.001–0.01`; do not use `40` as a local density multiplier.
- **Evidence/confidence:** model fit/review, medium; local ratio is model-dependent and poorly constrained by extinction.
- **Sources:** Bland-Hawthorn & Gerhard 2016, *ARA&A* 54, 529, DOI [10.1146/annurev-astro-081915-051426](https://doi.org/10.1146/annurev-astro-081915-051426); McMillan 2017, *MNRAS* 465, 76, DOI [10.1093/mnras/stw2759](https://doi.org/10.1093/mnras/stw2759).

### Spiral-arm geometry [1.1]
- **Observation:** maser parallaxes fit logarithmic arms with pitch angles around **12°–14°** (arm-dependent); arm loci are not all anchored at one radius. The commonly traced major arms intersect the solar neighbourhood, with tangent/locus radii spanning roughly **3–12 kpc**. CO/HII/maser arm widths are typically a few hundred pc, increasing with radius.
- **Candidate:** logarithmic spiral `r=r_ref exp((theta-theta_ref) tan p)`, `p=12.8°±2°`; arm Gaussian full width at half maximum **0.25–0.50 kpc at R=4–8 kpc** (fractional width `w/R=0.04–0.08`), with arm-specific `r_ref=3–5 kpc` rather than a universal 4 kpc/20° phase.
- **Evidence/confidence:** direct VLBI maser fit, high for pitch angle, medium for width/phase.
- **Source:** Reid et al. 2019, *ApJ* 885, 131, DOI [10.3847/1538-4357/ab4a11](https://doi.org/10.3847/1538-4357/ab4a11).
- **Adopted:** Use Table 2's finite maser-fit intervals and pitches on both sides of each kink,
  with `β = −atan2(y, x)` in the project frame. No inferred joins or far-side continuations. Keep the
  old gas enhancement width: the measured maser scatter does not calibrate neutral gas.

### Molecular ring [1.1]
- **Observation:** molecular gas surface density peaks in the molecular ring/bar-end region at **R≈4–6 kpc** and declines toward the solar circle (`R≈8.2 kpc`); the exact peak shifts with tracer and deprojection. CO surveys support a broad enhancement, not a delta-function ring.
- **Candidate:** ring radius `R_ring=5.0±0.8 kpc`, radial sigma `0.8–1.5 kpc`; peak molecular-gas surface density **2–4× the R=Rsun value** (use 3× nominal). Treat this as a CO/H2 contrast, not total HI+H2 gas.
- **Evidence/confidence:** direct CO longitude/velocity surveys plus Galactic model, medium-high.
- **Sources:** Dame, Hartmann & Thaddeus 2001, *ApJ* 547, 792, DOI [10.1086/318388](https://doi.org/10.1086/318388); Nakanishi & Sofue 2016, *PASJ* 68, 5, DOI [10.1093/pasj/psv108](https://doi.org/10.1093/pasj/psv108).
- **Adopted:** McMillan (2017), [§2.3, Eq. (4) and Table 1](https://arxiv.org/html/1608.00971#S2.SS3),
  supplies separate smooth H I and H₂ radial profiles rather than a single peak contrast. At his
  8.33 kpc reference they are 10 and 2 M☉ pc⁻²; their peaks occur at 5.29 and 4.24 kpc. These are
  model baselines, not resolved CO peaks or measurements of spiral-arm contrast.

### Stellar disk truncation [1.1]
- **Observation:** the outer stellar disk is not observed to end sharply at 20 kpc. Gaia/2MASS star counts show a disk extending beyond 20 kpc, with a gradual outer break/steepening around **R≈13–16 kpc** and sparse populations to at least **~20–25 kpc** (tracer dependent).
- **Candidate:** replace hard cutoff by broken exponential: inner scale length `2.3–2.8 kpc`; break `R_break=13–16 kpc`; outer scale `1.0–2.0 kpc`; allow tail to `25–30 kpc`. For an explicit 20-kpc diagnostic, expected stars beyond 20 kpc are **~0.5–3% of stars inside 20 kpc** (selection-corrected model range), not zero.
- **Evidence/confidence:** Gaia star-count/model inference, medium; extinction and halo contamination dominate the tail.
- **Sources:** Robin et al. 2022, *A&A* 667, A98, DOI [10.1051/0004-6361/202244577](https://doi.org/10.1051/0004-6361/202244577); Wang et al. 2020, *ApJ* 893, 91, DOI [10.3847/1538-4357/ab7b7f](https://doi.org/10.3847/1538-4357/ab7b7f).

### Bulge shape [1.2.1]
- **Observation:** the inner Milky Way is a barred, box/peanut bulge, triaxial rather than spherical. Typical density fits have principal-axis ratios approximately **1 : 0.35–0.45 : 0.25–0.35**, bar angle to Sun–GC line **~20°–30°**, and vertical/radial scale ratio **~0.25–0.4** (depending on whether “radial” means major-axis scale or in-plane effective scale).
- **Candidate:** axis ratios `(a,b,c)=(1,0.4,0.3)`, bar angle `27°±5°`; replace 600-pc isotropic vertical scale with `c/a=0.30±0.08`. If `a=1.5–2.0 kpc`, this gives vertical scale `0.45–0.60 kpc`.
- **Evidence/confidence:** red-clump star-count fits, high for triaxiality/box-peanut; medium for one-number axis ratios.
- **Sources:** Wegg & Gerhard 2013, *MNRAS* 435, 1874, DOI [10.1093/mnras/stt1376](https://doi.org/10.1093/mnras/stt1376); Bland-Hawthorn & Gerhard 2016 (review), DOI above.
- **Adopted:** McMillan 2017 [§2.1, Eqs. (1–2)](https://arxiv.org/html/1608.00971#S2.SS1)
  provides an axisymmetric approximation (`q = 0.5`, core 0.075 kpc, Gaussian taper 2.1 kpc,
  slope 1.8). We use its profile and retain the §5 best-fit bulge mass, not the triaxial candidate
  above. `q` is a parameter of the approximation, not a measured axis ratio of the real bar.

### Gas arm/interarm contrast [1.2.3]
- **Observation:** arm/interarm contrast depends strongly on tracer and resolution. CO molecular gas and dense-gas tracers show stronger contrasts than HI; a practical Milky-Way-scale azimuthal surface-density contrast is **~2–4 in molecular gas**, while total gas is closer to **~1.3–2** after arm width and diffuse gas are included.
- **Candidate:** for total gas use arm/interarm `C=1.7` (range `1.3–2.5`); for H2/CO use `C=2.5` (range `2–4`). Interpret the current `0.3/0.7` as a low-contrast mixture and raise arm fraction only if modeling molecular gas specifically.
- **Evidence/confidence:** observational arm/interarm maps and review synthesis, medium; no unique global number.
- **Sources:** Eden et al. 2013, *MNRAS* 431, 1587, DOI [10.1093/mnras/stt277](https://doi.org/10.1093/mnras/stt277); Dobbs & Baba 2014, *PASP* 126, 129, DOI [10.1086/675652](https://doi.org/10.1086/675652).

### H II-region area fraction [1.3.4]
- **Observation:** no robust all-sky measurement of the *projected geometric area* of H II regions divided by gas area exists; catalogues are incomplete and the answer depends on the ionization threshold and whether diffuse WIM is included. Compact H II regions occupy a small fraction of the disk.
- **Candidate (explicit model estimate, not direct observation):** use **`f_area(HII)=0.1–1%` of star-forming gas area**, log-uniform with nominal `0.3%`; use `1–5%` only when counting diffuse ionized gas/WIM rather than discrete nebulae. Keep the existing Schmidt-law exponent 1.4 for luminosity, but do not interpret its 0.25 coefficient as an area fraction.
- **Evidence/confidence:** unresolved observational quantity; low confidence/model prior. This item should remain marked unresolved until a specified area definition and completeness model are chosen.
- **Sources:** Haffner et al. 2009, *RMP* 81, 969, DOI [10.1103/RevModPhys.81.969](https://doi.org/10.1103/RevModPhys.81.969); Anderson et al. 2014, *ApJS* 212, 1, DOI [10.1088/0067-0049/212/1/1](https://doi.org/10.1088/0067-0049/212/1/1).

## Stars (§2)

### Upper IMF cutoff [2.3.3]
- **Observation:** resolved young clusters contain stars above 100 Msun; the effective maximum is environment/sample dependent, and a universal 120 Msun cutoff is not established. A Salpeter/Kroupa high-mass slope `alpha≈2.3` gives, for a hard 120-Msun maximum, `N(100–120)/N(10–100)≈0.011` (about 1.1%). Extending to 150 Msun gives ~2%; the ratio is intrinsically uncertain because the upper tail is sparsely sampled and masses are model-dependent.
- **Candidate:** retain `M_max=120 Msun` only as a conservative default, with population-level range `100–150 Msun` (rare environments `150–200`); draw high masses with `dN/dM∝M^-2.3`. Implementation ratio: **0.5–2%** above 100 Msun relative to 10–100 Msun for `M_max=110–150`; do not claim a measured universal ratio.
- **Evidence/confidence:** direct cluster IMF fits, medium; upper-tail ratio model-derived.
- **Sources:** Crowther et al. 2010, *MNRAS* 408, 731, [ADS record](https://ui.adsabs.harvard.edu/abs/2010MNRAS.408..731C); Schneider et al. 2018, *Science* 359, 69, DOI [10.1126/science.aan0722](https://doi.org/10.1126/science.aan0722); Kroupa 2001, DOI [10.1046/j.1365-8711.2001.04022.x](https://doi.org/10.1046/j.1365-8711.2001.04022.x).

### Star-formation history [2.3.4]
- **Observation:** the disk age distribution is not uniform. Solar-neighbourhood/chemical-evolution reconstructions generally find an old thick-disk episode, a lower-SFR interval, and renewed thin-disk formation; Gaia-based work places substantial thin-disk activity in the last ~8 Gyr. The exact SFH is selection/model dependent.
- **Candidate age-bin weights for disk stars (lookback age; normalized):** `0–1 Gyr 0.12`, `1–3 0.22`, `3–6 0.25`, `6–9 0.20`, `9–11 0.15`, `11–13 0.06`; use a smooth piecewise-linear SFR rather than uniform 0–10 Gyr. For a simpler two-component draw: thin disk 85% with exponentially declining `tau=7 Gyr`, thick disk 15% concentrated at 9–12 Gyr. These are candidate priors, not a direct census.
- **Evidence/confidence:** reconstructed ages/chemical abundances, medium-low; local age selection and radial migration are major caveats.
- **Sources:** Snaith et al. 2015, *A&A* 578, A87, DOI [10.1051/0004-6361/201425517](https://doi.org/10.1051/0004-6361/201425517); Mor et al. 2019, *A&A* 624, L1, DOI [10.1051/0004-6361/201834676](https://doi.org/10.1051/0004-6361/201834676).

### White dwarfs with surviving planets [2.4.6]
- **Observation:** surviving planetary material is directly demonstrated around several white dwarfs (e.g. WD 1145+017’s transiting disintegrating body; WD 1856+534’s transiting giant planet). These detections do **not** measure the fraction of all white dwarfs with surviving planets: strong geometric and detection selection applies, and planets can be hidden at wide separations or represented only by debris/accretion signatures.
- **Candidate:** leave the requested ratio **unresolved observationally**. For a population prior, use `f_surviving_planet=1–10%` of WDs (nominal 3%, log-uniform), with a separate `f_detectable_transiting_close_giant <<1%`; do not set it to zero. If “planet” includes remnant debris/asteroids, use a distinct higher channel rather than conflating it with intact planets.
- **Evidence/confidence:** direct detections establish existence only; occurrence prior is model-based, low confidence.
- **Sources:** Vanderburg et al. 2015, *Nature* 526, 546, DOI [10.1038/nature15527](https://doi.org/10.1038/nature15527); Vanderburg et al. 2020, *Nature* 585, 363, DOI [10.1038/s41586-020-2713-y](https://doi.org/10.1038/s41586-020-2713-y); Guidry et al. 2024, *MNRAS* 528, 424, DOI [10.1093/mnras/stad3840](https://doi.org/10.1093/mnras/stad3840).
