# Citation support report

Every claim in [SCIENCE-CANDIDATES.md](SCIENCE-CANDIDATES.md) scored against every source cited in its row (review of 2026-12-06). The ranked work list built from it is [MODELING-TODO.md](../../MODELING-TODO.md). Superseded for the items still open by the 2026-12-13 re-score ([modeling-audit-2026-12-13.md](modeling-audit-2026-12-13.md)), which also repaired six broken DOIs.

**Method.** Each row's candidate answer was split into claims at semicolons. Each source's existence was checked against Crossref by script; a DOI that does not resolve to the cited work scores 0. TypeSafe Jev (`jev-1.14.0`) scored each claim–source pair on the rubric below from the source's title and abstract (OpenAlex, Semantic Scholar, arXiv, publisher page, or NASA ADS). Pairs scoring below 2.5 were re-scored on the 8 full-text passages (arXiv HTML) that best match the claim's terms and numbers. Seven low-confidence pairs near the 1.5 boundary went to a reasoning agent, whose score was kept only when its verbatim quote matched the source text. A claim's support is its best score across sources.

**Limits.** Sources without an arXiv full text were judged on the abstract only, and passage retrieval is keyword-based, so a value stated only in a figure or table can be missed. Scores are Jev's expected rubric level: use them as thresholds, not measurements.

| Score | Meaning |
|---|---|
| 0 | source is falsified, retracted, or does not exist |
| 1 | source exists but does not robustly claim what the citation says |
| 2 | source exists and partially supports the claim |
| 3 | source strongly supports the claim |
| 4 | source completely answers the question; the claim is settled |

**Bands.** supported ≥ 2.5 (10 claims); partial 1.5–2.5 (51); unsupported < 1.5 (71). One row of 60 has every claim supported.

## Galaxy (§1)

### Bulge/disk at solar radius [1.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Integrated stellar B/D ~0.3–0.45, but local `rho_bulge/rho_disk ~10^-3–10^-2` | 1.9 | partial | Bland‐Hawthorn & Gerhard 2016 | full-text passages |
| candidate integrated weight 0.35 (0.25 dex scatter), not 40 | 1.4 | unsupported | Dehnen & Binney 1998 | full-text passages |

### Arm width/locus [1.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Logarithmic arms, pitch 12°–14° (candidate 12.8°±2°) | 1.9 | partial | Reid et al. 2014 | full-text passages |
| FWHM 0.25–0.50 kpc at 4–8 kpc (`w/R≈0.04–0.08`), arm-specific radii ~3–12 kpc | 2.0 | partial | Reid et al. 2014 | full-text passages |

### Molecular ring contrast [1.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Broad peak at 4–6 kpc | 1.2 | unsupported | Nakanishi & Sofue 2015 | full-text passages |
| radius 5.0±0.8 kpc, sigma 0.8–1.5 kpc | 1.3 | unsupported | Nakanishi & Sofue 2015 | full-text passages |
| molecular peak 2–4× solar-radius value (nominal 3×) | 1.0 | unsupported | Nakanishi & Sofue 2015 | reasoning-agent adjudication (verified quote) |

### Stars beyond 20-kpc truncation [1.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Broken exponential: break 13–16 kpc, outer scale 1–2 kpc, tail 25–30 kpc | 1.8 | partial | López-Corredoira et al. 2018 | abstract |
| beyond 20 kpc ~0.5–3% of stars inside 20 kpc | 1.0 | unsupported | Robin et al. 2022 | reasoning-agent adjudication (verified quote) |

### Bulge vertical/radial scale [1.2.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Triaxial axes ~1:0.35–0.45:0.25–0.35 | 2.7 | supported | Wegg & Gerhard 2013 | abstract |
| `c/a≈0.25–0.4` (candidate 0.30±0.08), bar angle 20°–30° | 2.8 | supported | Wegg & Gerhard 2013 | abstract |

### Gas arm/interarm [1.2.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Total gas contrast 1.3–2.5 (nominal 1.7) | 1.1 | unsupported | Eden et al. 2013 | full-text passages |
| molecular/CO 2–4 (nominal 2.5) | 1.2 | unsupported | Dobbs & Baba 2014 | full-text passages |

### H II area fraction [1.3.4]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| model prior 0.1–1% of star-forming gas area (nominal 0.3%) | 1.1 | unsupported | Haffner et al. 2009 | abstract |
| diffuse WIM-inclusive definition 1–5% | 1.3 | unsupported | Haffner et al. 2009 | abstract |

## Stars (§2)

### >100-M☉ / 10–100-M☉ [2.3.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| With slope α≈2.3 and 110–150-M☉ maximum, model ratio ~0.5–2% | 1.6 | partial | Kroupa 2001 | full-text passages |
| retain 120 M☉ only as conservative default | 2.0 | partial | Schneider et al. 2018 | full-text passages |
| population range 100–150 (rare 150–200) | 1.9 | partial | Schneider et al. 2018 | full-text passages |

### Disk age bins [2.3.4]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Normalized disk-star lookback-age weights: 0–1 Gyr .12; 1–3 .22; 3–6 .25; 6–9 .20; 9–11 .15; 11–13 .06 | 1.4 | unsupported | Mor et al. 2019 | abstract |
| Alternative: thin disk 85% with τ=7 Gyr exponential plus thick disk 15% at 9–12 Gyr | 1.7 | partial | Snaith et al. 2015 | full-text passages |

### WDs with surviving planets [2.4.6]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| do not use zero. Population prior 1–10% (nominal 3%), while detectable close transiting giants ≪1% | 2.1 | partial | Robert et al. 2024 | abstract |
| debris is a separate channel | 2.1 | partial | Robert et al. 2024 | full-text passages |

## System architecture (§3)

### Planet count by spectral class [3.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Replace uniform integer with zero-inflated/NB: conditional detectable small-planet means M 2.5–4, K/G 2–3, F 1.5–2.5 | 2.1 | partial | Yang et al. 2020 | abstract |
| giant branch separately | 2.6 | supported | Hardegree-Ullman et al. 2019 | full-text passages |

### Innermost orbit / dust rim [3.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| `R_sub≈0.03–0.07√L AU` | 3.0 | supported | Monnier & Millan-Gabet 2002 | reasoning-agent adjudication (verified quote) |
| candidate `a1/R_sub` log-uniform 1–10 (median ~3), with M-dwarf truncation/evaporation floor | 1.5 | unsupported | Monnier & Millan-Gabet 2002 | abstract |

### Adjacent semimajor-axis ratio [3.4]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Observed period ratios peak broadly 1.5–2 | 3.2 | supported | Steffen & Hwang 2015 | full-text passages |
| corresponding `a₂/a₁≈1.31–1.84`. Candidate lognormal period ratio centered 1.8, or `a` 1.3–2.0 with 5–15% resonance mixture | 1.6 | partial | Fabrycky et al. 2014 | full-text passages |

## Planet draws (§4)

### Types by insolation [4.1.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Fraction of planets by type (TE terrestrial, SE super-Earth, IG ice giant, GG gas giant) at orbital distance <0.1 AU: rocky/stripped .75–.95 | 1.5 | unsupported | Dressing & Charbonneau 2015 | full-text passages |
| Fraction of planets by type (TE terrestrial, SE super-Earth, IG ice giant, GG gas giant) at orbital distance 0.1–1 AU: TE+SE .70–.90 | 1.4 | unsupported | Fressin et al. 2013 | full-text passages |
| Fraction of planets by type (TE terrestrial, SE super-Earth, IG ice giant, GG gas giant) at orbital distance 1–3 AU: TE+SE .35–.60, IG .15–.35 | 1.0 | unsupported | Dressing & Charbonneau 2015 | abstract |
| Fraction of planets by type (TE terrestrial, SE super-Earth, IG ice giant, GG gas giant) at orbital distance beyond the snow line: IG+GG .35–.70 | 1.0 | unsupported | Fressin et al. 2013 | full-text passages |

### Mass intervals [4.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Replace log-uniform with broken power laws/Forecaster | 4.0 | supported | Chen & Kipping 2016 | reasoning-agent adjudication (verified quote) |
| candidate medians SI .5, TE 1, SE 6–8, IG 10–20 M⊕, GG 1 M_J | 1.3 | unsupported | Chen & Kipping 2016 | abstract |
| scatter .4–.8 dex and brown-dwarf tail | 1.6 | partial | Chen & Kipping 2016 | abstract |

### Composition [4.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Correlated compositions: rocky CMF modes .15–.35, high tail .5–.75, low .02–.15 | 1.1 | unsupported | Unterborn et al. 2016 | abstract |
| rocky water 0–.5 | 2.0 | partial | Mankovich & Fuller 2021 | full-text passages |
| ice giants heavy elements .5–.9 | 1.9 | partial | Mankovich & Fuller 2021 | full-text passages |
| gas giants H/He .5–.95 | 1.8 | partial | Mankovich & Fuller 2021 | full-text passages |

### Rocky radius scatter [4.4.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| At known mass/CMF/no atmosphere, candidate 2–5% (central 3%) | 1.4 | unsupported | Chen & Kipping 2016 | abstract |
| observed rocky class 5–10% plus envelope tail | 1.4 | unsupported | Chen & Kipping 2016 | abstract |

### Small-body density scatter [4.4.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Family lognormal σlnρ: compact asteroids .15–.30; porous/comet .3–.6; differentiated .05–.15; icy .15–.30 | 1.4 | unsupported | Carry 2012 | abstract |

### Abiotic O₂ around M dwarfs [4.6.2.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| scenario prior baseline .05, wet/high-XUV .30, dry/sinks .01 | 1.9 | partial | Luger & Barnes 2015 | abstract |
| conditional O₂ 0.1–300 bar, constrained by water/sinks | 2.8 | supported | Harman et al. 2015 | full-text passages |

### Atmosphere classes by insolation/escape [4.6.2.4]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Continuous loss outcome rather than hard observed classes | 2.0 | partial | Owen 2018 | full-text passages |
| candidate pressure classes exosphere <10⁻⁶, tenuous 10⁻⁶–10⁻², terrestrial 10⁻²–10², volatile-rich >10² bar, plus H/He. Retention logistic λ~10→.1, λ~30→.9 with XUV/age factors | 1.5 | partial | Owen & Wu 2013 | abstract |

### Surface pressure [4.6.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Log-uniform: exosphere 10⁻⁸–10⁻⁴ bar; tenuous 10⁻⁴–10⁻²; terrestrial 10⁻²–10^1.5; thick 10^1.5–10³ | 1.0 | unsupported | nssdc.gsfc.nasa.gov/planetary/factsheet/ | web excerpts |
| H/He by envelope fraction | 1.1 | unsupported | nssdc.gsfc.nasa.gov/planetary/factsheet/ | web excerpts |

### Material albedo contributions [4.7.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Bounded mixture `A=clamp(ΣfᵢAᵢ+A_cloud,.02,.95)`, cloud term 0–.65, ±.1 scatter | 1.1 | unsupported | Hapke 2012 | abstract |
| do not treat existing weights as observed ratios | 1.0 | unsupported | Hapke 2012 | abstract |

### Weathered/frosted albedo [4.7.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Fresh fine ice ~.6–.9 (candidate .55–.9), irradiated/dirty .2–.7 | 1.4 | unsupported | Lucey et al. 2014 | abstract |
| weathered surfaces exponential darkening with environment-dependent time, not fixed .4–.6 multiplier | 1.4 | unsupported | Lucey et al. 2014 | abstract |

### Icy-moon darkening [4.7.2; Sol exam]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Fresh .6–.85, mature irradiated .2–.6 | 0.0 | unsupported | 10.1016/j.icarus.2005.05.010 | code: DOI broken |
| dose/contamination latent variables | 0.0 | unsupported | 10.1016/j.icarus.2005.05.010 | code: DOI broken |
| requested age-dose ratio unresolved. Ganymede ~.43, Callisto .20–.22 are anchors | 0.0 | unsupported | 10.1016/j.icarus.2005.05.010 | code: DOI broken |

### Eccentricity >.6 [4.8]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Remove hard cap | 1.2 | unsupported | Kipping 2013 | abstract |
| mixture 80–90% Rayleigh σ=.03–.08 plus 10–20% broad Beta(1.2,3), truncated .95, yielding rare >.6 | 1.7 | partial | Eylen & Albrecht 2015 | abstract |

### Tidal locking by distance/star mass [4.9.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Compute tidal timescale with age, M★, radius, Q/k₂ | 2.9 | supported | Barnes 2017 | full-text passages |
| Q/k₂ log-uniform 10²–10⁵; `P_sync=1−exp(-t_age/t_sync)` | 1.3 | unsupported | Barnes 2017 | full-text passages |

### Despun/free rotators [4.9.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| model outcome after evolution: synchronous 60–80%, resonance 10–30%, asynchronous remainder, strongly parameter-dependent | 1.7 | partial | Barnes 2017 | abstract |

### Retrograde/prograde despun [4.10.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Replace 30% flip: close-in candidate prograde .7–.9, retrograde .1–.3, resonance .05–.2 | 1.1 | unsupported | Barnes 2017 | full-text passages |
| initially isotropic gives 50% retrograde projections | 1.0 | unsupported | Barnes 2017 | abstract |

### Free-rotator periods/obliquities [4.10.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Candidate rocky periods log-uniform 6–120 h, giants 8–30 h, slow tail 1–100 d | 1.9 | partial | nssdc.gsfc.nasa.gov/planetary/factsheet/ | web excerpts |
| isotropic cos obliquity mixed with cold Rayleigh σ=10°–20° | 1.1 | unsupported | nssdc.gsfc.nasa.gov/planetary/factsheet/ | web excerpts |

## Encounter history (§5)

### Disk mass/radius [5.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Disk mass lognormal around .03 M★ (range .01–.2), radius 30–100 AU (10–300) | 1.8 | partial | Ansdell et al. 2016 | full-text passages |
| scalings Mdisk∝M★^1.0–1.9, Rc∝M★^.5–1.0 | 1.9 | partial | Andrews et al. 2013 | abstract |

### Giant impacts [5.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Terrestrial late accretion 1–5 (Poisson mean 2, range 1–6) | 1.4 | unsupported | O'Brien et al. 2006 | abstract |
| q=.01–.3, mode .05–.15, >.3 rare. Giant-planet rate unresolved/model-only | 1.0 | unsupported | O'Brien et al. 2006 | abstract |

### Capture efficiency vs mass [5.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Two-body capture impossible without dissipation | 2.2 | partial | Astakhov et al. 2003 | abstract |
| binary exchange candidate .1–10% among suitable slow encounters, massive/small ratio unresolved (sensitivity 0.3–3) | 1.6 | partial | Vokrouhlický et al. 2008 | abstract |
| Triton-like outcomes percent-level | 1.7 | partial | Vokrouhlický et al. 2008 | abstract |

### Primordial moon loss [5.5.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| No empirical fraction | 1.3 | unsupported | Canup & Ward 2006 | abstract |
| broad model loss probability .1–.8 for giants, architecture-dependent, not linear `1−M/MJ` | 1.4 | unsupported | Canup & Ward 2006 | abstract |

### Tidal moon destabilization [5.5.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Candidate .01–.2 per 4.5 Gyr in packed systems | 1.3 | unsupported | Lainey et al. 2009 | abstract |
| isolated satellite unresolved/Q-dependent | 1.9 | partial | Barnes & O'Brien 2002 | full-text passages |

### Flyby / stripping [5.5.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| No universal ratio | 1.1 | unsupported | arXiv:2410.19292 | abstract |
| field rate negligible over 4.5 Gyr, dense birth clusters can strip outer moons | 0.9 | unsupported | arXiv:2410.19292 | abstract |
| specify cluster model rather than 40 km/s alone | 1.4 | unsupported | arXiv:2410.19292 | abstract |

## Giants (§6.2–§6.3)

### Methane absorption [6.2.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| CH₄ ~10⁻⁴–10⁻² warm gas giants, 10⁻³–few×10⁻² ice giants | 1.9 | partial | arXiv:1503.02476 | abstract |
| bands strengthen below ~150 K | 1.6 | partial | Karkoschka 1994 | abstract |
| no 80–40 K switch | 1.0 | unsupported | Fortney et al. 2008 | reasoning-agent adjudication (verified quote) |

### Internal/absorbed heat [6.2.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Mature `Fint/Fabs` candidate .02–.3 | 2.0 | partial | Wang et al. 2025 | reasoning-agent adjudication (verified quote) |
| use age evolution and 0.3–3× scatter rather than .6–1.35 multiplier | 1.1 | unsupported | Guillot 1999 | abstract |

### 1-bar T/T_eff and core fraction [6.3.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| T ratio 1.1–1.5 (observed Solar System roughly 1.0–1.7) | 1.2 | unsupported | Helled et al. 2020 | abstract |
| cores .02–.15 Mplanet gas giants, .1–.3 ice giants, broad tails | 1.4 | unsupported | Wahl et al. 2017 | abstract |

### Winds/bands [6.3.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Cloud winds 50–450 m/s (Solar System ~10–450) | 1.9 | partial | Sromovsky et al. 2015 | abstract |
| do not scale directly with rotation. Bands ubiquitous in known giants | 1.6 | partial | Sromovsky et al. 2015 | full-text passages |
| candidate belt probability .8–1 for rapid H/He giants | 1.4 | unsupported | Sromovsky et al. 2015 | abstract |

### Vortices [6.3.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| 0–4 only as descriptive Solar System prior | 0.0 | unsupported | 10.1038/s41550-020-1165-0 | code: DOI broken |
| counts depend observing window | 0.0 | unsupported | 10.1038/s41550-020-1165-0 | code: DOI broken |

## Solid-body climate (§6.4)

### Greenhouse optical depth/pressure [6.4.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Use grey relation `τIR≈(3/4)(Ts⁴/Teff⁴−2/3)` and composition opacity | 1.4 | unsupported | Nakajima et al. 1992 | abstract |
| Earth-like τ~1–2, CO₂ 1–100 depending pressure/lines | 1.1 | unsupported | Nakajima et al. 1992 | abstract |
| full CC feedback, not half by default | 1.2 | unsupported | Nakajima et al. 1992 | abstract |

### Day-night contrast/pressure [6.4.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Use `ε≈τrad/τadv`, with `τrad≈cp p/(gσT³)`, `τadv≈Rp/U`, capped 0–1 | 1.9 | partial | Koll & Abbot 2016 | full-text passages |
| contrasts span tens to >1000 K | 2.3 | partial | Komacek & Showman 2016 | full-text passages |

### Minimum night temperature [6.4.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| No 25-K universal floor | 3.0 | supported | Keating et al. 2019 | reasoning-agent adjudication (verified quote) |
| candidate `max(10–30 K,Tinternal)`, `Tnight/Teq` .1–1 by pressure/rotation | 1.7 | partial | Wordsworth 2015 | abstract |

### Ice-bearing area [6.4.4]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| use material-specific vapor-pressure/transport curves, not 198/110-K cutoffs | 1.7 | partial | Schörghofer 2007 | abstract |

### Crust solidus [6.4.6]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Composition/pressure range: dry peridotite 1400–1500 K, hydrous 1000–1200 K, generic silicate 1100–1500 K; expose water/pressure | 1.8 | partial | Herzberg et al. 2000 | abstract |

### Cloud cover [6.4.7]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Temperate N₂/O₂ water clouds .40–.75 (Earth ~.55–.70) | 1.8 | partial | Yang et al. 2013 | full-text passages |
| other condensates <.1 to nearly 1 | 1.1 | unsupported | Rossow & Schiffer 1999 | abstract |

## Tides, resurfacing, impacts and surface (§6.5–§6.8)

### Tidal heating [6.5.1]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Constant-Q formula `P=(21/2)(k2/Q)(G Mp²R⁵ne²/a⁶)`, hence conditional `Mp^2.5 R^5 a^-7.5 e²` | 1.3 | unsupported | Lainey et al. 2009 | abstract |
| broad k₂/Q (1–2 dex), not fixed scaling alone. Io ~80–160 TW, Europa ~5–20 TW | 1.8 | partial | Lainey et al. 2009 | abstract |

### Resurfacing rate [6.5.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Hazard sum plate+volcanic+cryovolcanic+impact | 1.1 | unsupported | Kleer et al. 2017 | abstract |
| Earth-like τ .1–.3 Gyr, stagnant lid >1 Gyr unless active | 1.3 | unsupported | Hiesinger et al. 2000 | abstract |
| Io <~1 Ma surface ages | 2.0 | partial | Kleer et al. 2017 | abstract |

### Comet/asteroid/interstellar impacts [6.6.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Inner system candidate 80–95% asteroid, 5–20% comet | 1.5 | unsupported | Jewitt et al. 2017 | abstract |
| outer/young scattering can be comet dominated. Asteroid speeds ~15–25 km/s, comet up to ~72 | 1.6 | partial | Guzik et al. 2019 | full-text passages |
| interstellar 1% unresolved/upper prior | 1.9 | partial | Jewitt et al. 2017 | full-text passages |

### Basin survival [6.6.7]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| `S(t)=exp(-t/τreset)` only first approximation | 1.1 | unsupported | Fernandes et al. 2013 | abstract |
| active surfaces τ .1–.3 Gyr, cold lunar-like large basins survive >3.8 Gyr, warm ice tens Myr–Gyr | 1.7 | partial | Fernandes et al. 2013 | abstract |

### Surface/bulk abundance [6.7.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| No universal multipliers | 1.2 | unsupported | Taylor & McLennan 2008 | abstract |
| candidate partition factors .3–3 refractory, .01–1 crustal Fe, .1–10 volatiles, with explicit depth/state | 1.1 | unsupported | Taylor & McLennan 2008 | abstract |

### Lowland fraction/relief [6.7.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Mars lowlands ~one-third to two-fifths under common thresholds | 1.6 | partial | Smith et al. 1999 | abstract |
| otherwise unresolved. Gravity is weak trend only | 1.1 | unsupported | Smith et al. 1999 | abstract |
| require datum/threshold and include tectonics, erosion, lithosphere | 1.7 | partial | Smith et al. 1999 | abstract |

### Twilight width [6.8]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| No observed six-H law | 1.0 | unsupported | aa.usno.navy.mil/faq/RST_defs | web excerpts |
| radiative-transfer solution preferred. Heuristic `z≈N H`, N~4–8, with angular geometry and aerosols explicit | 1.3 | unsupported | Ugolnikov & Maslov 2017 | abstract |

## Satellites, rings and moons (§7–§8)

### Regular moons: count/spacing/mass [7.1.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Solar-System anchor: Galilean 4, Saturn 7, Uranus 5, Neptune 1 (Triton excluded as captured). Candidate retained disk 1–4 substantial moons, spacing 1.3–2.0, total `Msat/Mp~10^-4`, hierarchical masses | 2.0 | partial | ssd.jpl.nasa.gov/sats/phys_par/ | web excerpts |

### Capture disruption/retrograde [7.2.7]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Retrograde among captured irregulars candidate .5–.8 | 1.6 | partial | Agnor & Hamilton 2006 | abstract |
| disruption conditional on very large close capture .2–.7 | 1.5 | unsupported | Agnor & Hamilton 2006 | abstract |
| both ratios otherwise unresolved, and 18% captive/70% disruptive are uncalibrated | 1.0 | unsupported | Agnor & Hamilton 2006 | abstract |

### Ring darkening/composition [7.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Saturn ring ice .90–.99, contaminant .01–.10 | 2.5 | supported | Filacchione et al. 2014 | abstract |
| age remains contested | 1.4 | unsupported | Iess et al. 2019 | abstract |
| darkening timescale unresolved, procedural prior .1–5 Gyr. Icy/rocky ratio by temperature unresolved | 1.3 | unsupported | Filacchione et al. 2014 | abstract |

### Moon classes/sizes [8.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Classes: rocky/metallic; ice-rock; porous icy; volatile-rich/captured | 1.4 | unsupported | ssd.jpl.nasa.gov/sats/phys_par/ | web excerpts |
| rubble-pile. Candidate heavy-tailed/log-uniform sub-100 km to Mars-sized, conditioned on parent and mass budget | 1.2 | unsupported | ssd.jpl.nasa.gov/sats/phys_par/ | web excerpts |

### Moon atmospheres [8.3]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Dense atmosphere conditional on retention-capable moons candidate .1–.3 (Titan is the strong anchor) | 2.0 | partial | Lorenz et al. 1997 | abstract |
| all-moon fraction much lower. Separate dense, transient and exosphere channels | 1.0 | unsupported | Lorenz et al. 1997 | abstract |
| 50%/30% branches unobserved | 0.8 | unsupported | Lorenz et al. 1997 | abstract |

## Catalog and exam yardsticks (§9–§10)

### Saturn mid-sized moons; Phobos/Deimos origins [9.5]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Saturn origins remain `unknown`: primordial, ring-derived, or hybrid origins are competing hypotheses. Phobos/Deimos capture versus giant-impact debris remains contested; retain `unknown` | 1.9 | partial | Kuramoto 2024 | abstract |

### Global-mean Moon/Europa/Callisto temperatures [10.2]

| Claim | Best | Band | Source | Basis |
|---|---|---|---|---|
| Yardstick estimates: Moon ~197 K (±15), Europa ~102 K (±10), Callisto ~134 K (±15). Label `global_mean_surface`, not equilibrium or dayside | 1.7 | partial | Ashkenazy 2019 | full-text passages |
