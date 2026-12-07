# Modeling TODO

Candidate priors in [SCIENCE-CANDIDATES.md](docs/research/SCIENCE-CANDIDATES.md) that no cited source states outright. Scores and method are in [citation-support.md](docs/research/citation-support.md). Each item needs a derivation, a simulation, or an explicit modeling choice recorded as such, or a new source that scores it ≥ 2.5. When an item is settled either way, delete it here and update the candidate row.

**Unsupported:** best source score < 1.5; no cited source states it. **Partial:** 1.5–2.5; a source supports part, and the rest is our inference. Bracketed numbers point into [SCIENCE-TODO.md](SCIENCE-TODO.md) and [GENERATION.md](GENERATION.md).

**Priority** is cascade size: the number of generated values downstream of the value the item sets, counted in [generation-graph.graphml](generation-graph.graphml) (183 values). Each item was mapped to its value by TypeSafe Jev from a per-row shortlist, asked twice with the options reversed; where the two answers differed (2 items) the larger cascade is used. The bulge-weight and disk-truncation items were reassigned by reading the code: `galaxy.stellar_profile` sets each sector's star count (`stars.py`), so they feed `galaxy.sector_density`.

| Priority | Downstream values | Items |
|---|---|---|
| Critical | ≥ 100 | 20 |
| High | 50–99 | 8 |
| Medium | 10–49 | 45 |
| Low | < 10 | 49 |

## Critical

- **>100-M☉ / 10–100-M☉ [2.3.3]** → `star.mass` (142 downstream)
  - partial: «With slope α≈2.3 and 110–150-M☉ maximum, model ratio ~0.5–2%» (1.6, best Kroupa 2001)
  - partial: «retain 120 M☉ only as conservative default» (2.0, best Schneider et al. 2018)
  - partial: «population range 100–150 (rare 150–200)» (1.9, best Schneider et al. 2018)

- **WDs with surviving planets [2.4.6]** → `system.planet_count` (132 downstream)
  - partial: «do not use zero. Population prior 1–10% (nominal 3%), while detectable close transiting giants ≪1%» (2.1, best Robert et al. 2024)
  - partial: «debris is a separate channel» (2.1, best Robert et al. 2024)

- **Planet count by spectral class [3.2]** → `system.planet_count` (132 downstream)
  - partial: «Replace uniform integer with zero-inflated/NB: conditional detectable small-planet means M 2.5–4, K/G 2–3, F 1.5–2.5» (2.1, best Yang et al. 2020)

- **Adjacent semimajor-axis ratio [3.4]** → `system.spacing_draw` (132 downstream)
  - partial: «corresponding `a₂/a₁≈1.31–1.84`. Candidate lognormal period ratio centered 1.8, or `a` 1.3–2.0 with 5–15% resonance mixture» (1.6, best Fabrycky et al. 2014)

- **Bulge/disk at solar radius [1.1]** → `galaxy.sector_density` (131 downstream)
  - partial: «Integrated stellar B/D ~0.3–0.45, but local `rho_bulge/rho_disk ~10^-3–10^-2`» (1.9, best Bland‐Hawthorn & Gerhard 2016)
  - unsupported: «candidate integrated weight 0.35 (0.25 dex scatter), not 40» (1.4, best Dehnen & Binney 1998)

- **Stars beyond 20-kpc truncation [1.1]** → `galaxy.sector_density` (131 downstream)
  - partial: «Broken exponential: break 13–16 kpc, outer scale 1–2 kpc, tail 25–30 kpc» (1.8, best López-Corredoira et al. 2018)
  - unsupported: «beyond 20 kpc ~0.5–3% of stars inside 20 kpc» (1.0, best Robin et al. 2022)

- **Innermost orbit / dust rim [3.3]** → `body.orbit.semi_major_axis` (131 downstream)
  - unsupported: «candidate `a1/R_sub` log-uniform 1–10 (median ~3), with M-dwarf truncation/evaporation floor» (1.5, best Monnier & Millan-Gabet 2002)

- **Types by insolation [4.1.1]** → `body.type_draw` (116 downstream)
  - unsupported: «Fraction of planets by type (TE terrestrial, SE super-Earth, IG ice giant, GG gas giant) at orbital distance <0.1 AU: rocky/stripped .75–.95» (1.5, best Dressing & Charbonneau 2015)
  - unsupported: «Fraction of planets by type (TE terrestrial, SE super-Earth, IG ice giant, GG gas giant) at orbital distance 0.1–1 AU: TE+SE .70–.90» (1.4, best Fressin et al. 2013)
  - unsupported: «Fraction of planets by type (TE terrestrial, SE super-Earth, IG ice giant, GG gas giant) at orbital distance 1–3 AU: TE+SE .35–.60, IG .15–.35» (1.0, best Dressing & Charbonneau 2015)
  - unsupported: «Fraction of planets by type (TE terrestrial, SE super-Earth, IG ice giant, GG gas giant) at orbital distance beyond the snow line: IG+GG .35–.70» (1.0, best Fressin et al. 2013)

- **Mass intervals [4.2]** → `body.mass` (105 downstream)
  - unsupported: «candidate medians SI .5, TE 1, SE 6–8, IG 10–20 M⊕, GG 1 M_J» (1.3, best Chen & Kipping 2016)
  - partial: «scatter .4–.8 dex and brown-dwarf tail» (1.6, best Chen & Kipping 2016)

- **Disk age bins [2.3.4]** → `system.age` (101 downstream)
  - unsupported: «Normalized disk-star lookback-age weights: 0–1 Gyr .12; 1–3 .22; 3–6 .25; 6–9 .20; 9–11 .15; 11–13 .06» (1.4, best Mor et al. 2019)
  - partial: «Alternative: thin disk 85% with τ=7 Gyr exponential plus thick disk 15% at 9–12 Gyr» (1.7, best Snaith et al. 2015)

## High

- **Composition [4.3]** → `body.composition` (97 downstream)
  - partial: «ice giants heavy elements .5–.9» (1.9, best Mankovich & Fuller 2021)
  - partial: «gas giants H/He .5–.95» (1.8, best Mankovich & Fuller 2021)

- **Composition [4.3]** → `body.composition.iron` (91 downstream)
  - unsupported: «Correlated compositions: rocky CMF modes .15–.35, high tail .5–.75, low .02–.15» (1.1, best Unterborn et al. 2016)

- **Rocky radius scatter [4.4.2]** → `body.radius` (90 downstream)
  - unsupported: «At known mass/CMF/no atmosphere, candidate 2–5% (central 3%)» (1.4, best Chen & Kipping 2016)
  - unsupported: «observed rocky class 5–10% plus envelope tail» (1.4, best Chen & Kipping 2016)

- **Composition [4.3]** → `body.composition.water_drawn` (55 downstream)
  - partial: «rocky water 0–.5» (2.0, best Mankovich & Fuller 2021)

- **Abiotic O₂ around M dwarfs [4.6.2.3]** → `body.atmosphere.kind` (54 downstream)
  - partial: «scenario prior baseline .05, wet/high-XUV .30, dry/sinks .01» (1.9, best Luger & Barnes 2015)

- **Atmosphere classes by insolation/escape [4.6.2.4]** → `body.atmosphere.kind` (54 downstream)
  - partial: «candidate pressure classes exosphere <10⁻⁶, tenuous 10⁻⁶–10⁻², terrestrial 10⁻²–10², volatile-rich >10² bar, plus H/He. Retention logistic λ~10→.1, λ~30→.9 with XUV/age factors» (1.5, best Owen & Wu 2013)

## Medium

- **Giant impacts [5.2]** → `history.giant_impact` (44 downstream)
  - unsupported: «Terrestrial late accretion 1–5 (Poisson mean 2, range 1–6)» (1.4, best O'Brien et al. 2006)
  - unsupported: «q=.01–.3, mode .05–.15, >.3 rare. Giant-planet rate unresolved/model-only» (1.0, best O'Brien et al. 2006)

- **Atmosphere classes by insolation/escape [4.6.2.4]** → `body.atmosphere.pressure` (38 downstream)
  - partial: «Continuous loss outcome rather than hard observed classes» (2.0, best Owen 2018)

- **Surface pressure [4.6.3]** → `body.atmosphere.pressure` (38 downstream)
  - unsupported: «Log-uniform: exosphere 10⁻⁸–10⁻⁴ bar; tenuous 10⁻⁴–10⁻²; terrestrial 10⁻²–10^1.5; thick 10^1.5–10³» (1.0, best nssdc.gsfc.nasa.gov/planetary/factsheet/)
  - unsupported: «H/He by envelope fraction» (1.1, best nssdc.gsfc.nasa.gov/planetary/factsheet/)

- **Comet/asteroid/interstellar impacts [6.6.3]** → `source.comet` (38 downstream)
  - unsupported: «Inner system candidate 80–95% asteroid, 5–20% comet» (1.5, best Jewitt et al. 2017)
  - partial: «outer/young scattering can be comet dominated. Asteroid speeds ~15–25 km/s, comet up to ~72» (1.6, best Guzik et al. 2019)

- **Comet/asteroid/interstellar impacts [6.6.3]** → `source.interstellar` (38 downstream)
  - partial: «interstellar 1% unresolved/upper prior» (1.9, best Jewitt et al. 2017)

- **Material albedo contributions [4.7.1]** → `body.albedo` (34 downstream)
  - unsupported: «Bounded mixture `A=clamp(ΣfᵢAᵢ+A_cloud,.02,.95)`, cloud term 0–.65, ±.1 scatter» (1.1, best Hapke 2012)
  - unsupported: «do not treat existing weights as observed ratios» (1.0, best Hapke 2012)

- **Weathered/frosted albedo [4.7.2]** → `body.albedo` (34 downstream)
  - unsupported: «Fresh fine ice ~.6–.9 (candidate .55–.9), irradiated/dirty .2–.7» (1.4, best Lucey et al. 2014)
  - unsupported: «weathered surfaces exponential darkening with environment-dependent time, not fixed .4–.6 multiplier» (1.4, best Lucey et al. 2014)

- **Icy-moon darkening [4.7.2; Sol exam]** → `body.albedo` (34 downstream)
  - unsupported: «Fresh .6–.85, mature irradiated .2–.6» (0.0, best 10.1016/j.icarus.2005.05.010)
  - unsupported: «dose/contamination latent variables» (0.0, best 10.1016/j.icarus.2005.05.010)
  - unsupported: «requested age-dose ratio unresolved. Ganymede ~.43, Callisto .20–.22 are anchors» (0.0, best 10.1016/j.icarus.2005.05.010)

- **Eccentricity >.6 [4.8]** → `body.orbit.eccentricity` (30 downstream)
  - unsupported: «Remove hard cap» (1.2, best Kipping 2013)
  - partial: «mixture 80–90% Rayleigh σ=.03–.08 plus 10–20% broad Beta(1.2,3), truncated .95, yielding rare >.6» (1.7, best Eylen & Albrecht 2015)

- **Small-body density scatter [4.4.3]** → `body.density` (28 downstream)
  - unsupported: «Family lognormal σlnρ: compact asteroids .15–.30; porous/comet .3–.6; differentiated .05–.15; icy .15–.30» (1.4, best Carry 2012)

- **Capture efficiency vs mass [5.3]** → `history.capture` (26 downstream)
  - partial: «Two-body capture impossible without dissipation» (2.2, best Astakhov et al. 2003)
  - partial: «binary exchange candidate .1–10% among suitable slow encounters, massive/small ratio unresolved (sensitivity 0.3–3)» (1.6, best Vokrouhlický et al. 2008)
  - partial: «Triton-like outcomes percent-level» (1.7, best Vokrouhlický et al. 2008)

- **Primordial moon loss [5.5.1]** → `history.moon_loss` (26 downstream)
  - unsupported: «No empirical fraction» (1.3, best Canup & Ward 2006)
  - unsupported: «broad model loss probability .1–.8 for giants, architecture-dependent, not linear `1−M/MJ`» (1.4, best Canup & Ward 2006)

- **Tidal moon destabilization [5.5.2]** → `history.destabilization` (26 downstream)
  - unsupported: «Candidate .01–.2 per 4.5 Gyr in packed systems» (1.3, best Lainey et al. 2009)
  - partial: «isolated satellite unresolved/Q-dependent» (1.9, best Barnes & O'Brien 2002)

- **Flyby / stripping [5.5.3]** → `history.near_encounter` (26 downstream)
  - unsupported: «No universal ratio» (1.1, best arXiv:2410.19292)
  - unsupported: «field rate negligible over 4.5 Gyr, dense birth clusters can strip outer moons» (0.9, best arXiv:2410.19292)
  - unsupported: «specify cluster model rather than 40 km/s alone» (1.4, best arXiv:2410.19292)

- **Tidal locking by distance/star mass [4.9.1]** → `body.spin.tidal_lock` (22 downstream)
  - unsupported: «Q/k₂ log-uniform 10²–10⁵; `P_sync=1−exp(-t_age/t_sync)`» (1.3, best Barnes 2017)

- **Internal/absorbed heat [6.2.3]** → `giant.internal_temperature` (21 downstream)
  - partial: «Mature `Fint/Fabs` candidate .02–.3» (2.0, best Wang et al. 2025)
  - unsupported: «use age evolution and 0.3–3× scatter rather than .6–1.35 multiplier» (1.1, best Guillot 1999)

- **Regular moons: count/spacing/mass [7.1.3]** → `satellite.native_budget` (21 downstream)
  - partial: «Solar-System anchor: Galilean 4, Saturn 7, Uranus 5, Neptune 1 (Triton excluded as captured). Candidate retained disk 1–4 substantial moons, spacing 1.3–2.0, total `Msat/Mp~10^-4`, hierarchical masses» (2.0, best ssd.jpl.nasa.gov/sats/phys_par/)

- **Capture disruption/retrograde [7.2.7]** → `satellite.captured_moon` (21 downstream)
  - partial: «Retrograde among captured irregulars candidate .5–.8» (1.6, best Agnor & Hamilton 2006)

- **Capture disruption/retrograde [7.2.7]** → `satellite.disruption_debris` (21 downstream)
  - unsupported: «disruption conditional on very large close capture .2–.7» (1.5, best Agnor & Hamilton 2006)

- **Capture disruption/retrograde [7.2.7]** → `satellite.captured_moon` (21 downstream)
  - unsupported: «both ratios otherwise unresolved, and 18% captive/70% disruptive are uncalibrated» (1.0, best Agnor & Hamilton 2006)

- **1-bar T/T_eff and core fraction [6.3.1]** → `giant.effective_temperature` (20 downstream)
  - unsupported: «T ratio 1.1–1.5 (observed Solar System roughly 1.0–1.7)» (1.2, best Helled et al. 2020)

- **Despun/free rotators [4.9.2]** → `body.spin.despun` (18 downstream)
  - partial: «model outcome after evolution: synchronous 60–80%, resonance 10–30%, asynchronous remainder, strongly parameter-dependent» (1.7, best Barnes 2017)

- **Greenhouse optical depth/pressure [6.4.1]** → `climate.greenhouse_optical_depth` (18 downstream)
  - unsupported: «Use grey relation `τIR≈(3/4)(Ts⁴/Teff⁴−2/3)` and composition opacity» (1.4, best Nakajima et al. 1992)
  - unsupported: «Earth-like τ~1–2, CO₂ 1–100 depending pressure/lines» (1.1, best Nakajima et al. 1992)
  - unsupported: «full CC feedback, not half by default» (1.2, best Nakajima et al. 1992)

- **Retrograde/prograde despun [4.10.2]** → `body.spin.axial_tilt` (15 downstream)
  - unsupported: «Replace 30% flip: close-in candidate prograde .7–.9, retrograde .1–.3, resonance .05–.2» (1.1, best Barnes 2017)
  - unsupported: «initially isotropic gives 50% retrograde projections» (1.0, best Barnes 2017)

- **Free-rotator periods/obliquities [4.10.3]** → `body.spin.axial_tilt` (15 downstream)
  - unsupported: «isotropic cos obliquity mixed with cold Rayleigh σ=10°–20°» (1.1, best nssdc.gsfc.nasa.gov/planetary/factsheet/)

- **Day-night contrast/pressure [6.4.2]** → `climate.heat_redistribution` (14 downstream)
  - partial: «Use `ε≈τrad/τadv`, with `τrad≈cp p/(gσT³)`, `τadv≈Rp/U`, capped 0–1» (1.9, best Koll & Abbot 2016)
  - partial: «contrasts span tens to >1000 K» (2.3, best Komacek & Showman 2016)

## Low

- **Moon classes/sizes [8.2]** → `moon.composition` (6 downstream)
  - unsupported: «Classes: rocky/metallic; ice-rock; porous icy; volatile-rich/captured» (1.4, best ssd.jpl.nasa.gov/sats/phys_par/)
  - unsupported: «rubble-pile. Candidate heavy-tailed/log-uniform sub-100 km to Mars-sized, conditioned on parent and mass budget» (1.2, best ssd.jpl.nasa.gov/sats/phys_par/)

- **Winds/bands [6.3.2]** → `giant.weather_stream` (4 downstream)
  - partial: «Cloud winds 50–450 m/s (Solar System ~10–450)» (1.9, best Sromovsky et al. 2015)

- **Crust solidus [6.4.6]** → `climate.melt_fraction` (4 downstream)
  - partial: «Composition/pressure range: dry peridotite 1400–1500 K, hydrous 1000–1200 K, generic silicate 1100–1500 K; expose water/pressure» (1.8, best Herzberg et al. 2000)

- **Arm width/locus [1.1]** → `galaxy.arm_proximity` (3 downstream)
  - partial: «Logarithmic arms, pitch 12°–14° (candidate 12.8°±2°)» (1.9, best Reid et al. 2014)
  - partial: «FWHM 0.25–0.50 kpc at 4–8 kpc (`w/R≈0.04–0.08`), arm-specific radii ~3–12 kpc» (2.0, best Reid et al. 2014)

- **Resurfacing rate [6.5.2]** → `surface.resurfacing` (3 downstream)
  - unsupported: «Hazard sum plate+volcanic+cryovolcanic+impact» (1.1, best Kleer et al. 2017)
  - unsupported: «Earth-like τ .1–.3 Gyr, stagnant lid >1 Gyr unless active» (1.3, best Hiesinger et al. 2000)
  - partial: «Io <~1 Ma surface ages» (2.0, best Kleer et al. 2017)

- **Global-mean Moon/Europa/Callisto temperatures [10.2]** → `exam.body` (3 downstream)
  - partial: «Yardstick estimates: Moon ~197 K (±15), Europa ~102 K (±10), Callisto ~134 K (±15). Label `global_mean_surface`, not equilibrium or dayside» (1.7, best Ashkenazy 2019)

- **Molecular ring contrast [1.1]** → `galaxy.gas_density` (2 downstream)
  - unsupported: «Broad peak at 4–6 kpc» (1.2, best Nakanishi & Sofue 2015)
  - unsupported: «radius 5.0±0.8 kpc, sigma 0.8–1.5 kpc» (1.3, best Nakanishi & Sofue 2015)
  - unsupported: «molecular peak 2–4× solar-radius value (nominal 3×)» (1.0, best Nakanishi & Sofue 2015)

- **Gas arm/interarm [1.2.3]** → `galaxy.gas_density` (2 downstream)
  - unsupported: «Total gas contrast 1.3–2.5 (nominal 1.7)» (1.1, best Eden et al. 2013)
  - unsupported: «molecular/CO 2–4 (nominal 2.5)» (1.2, best Dobbs & Baba 2014)

- **Tidal heating [6.5.1]** → `moon.tidal_heating` (2 downstream)
  - unsupported: «Constant-Q formula `P=(21/2)(k2/Q)(G Mp²R⁵ne²/a⁶)`, hence conditional `Mp^2.5 R^5 a^-7.5 e²`» (1.3, best Lainey et al. 2009)
  - partial: «broad k₂/Q (1–2 dex), not fixed scaling alone. Io ~80–160 TW, Europa ~5–20 TW» (1.8, best Lainey et al. 2009)

- **Ring darkening/composition [7.3]** → `rings.age` (2 downstream)
  - unsupported: «age remains contested» (1.4, best Iess et al. 2019)
  - unsupported: «darkening timescale unresolved, procedural prior .1–5 Gyr. Icy/rocky ratio by temperature unresolved» (1.3, best Filacchione et al. 2014)

- **Moon atmospheres [8.3]** → `moon.atmosphere` (2 downstream)
  - partial: «Dense atmosphere conditional on retention-capable moons candidate .1–.3 (Titan is the strong anchor)» (2.0, best Lorenz et al. 1997)
  - unsupported: «all-moon fraction much lower. Separate dense, transient and exosphere channels» (1.0, best Lorenz et al. 1997)
  - unsupported: «50%/30% branches unobserved» (0.8, best Lorenz et al. 1997)

- **Saturn mid-sized moons; Phobos/Deimos origins [9.5]** → `catalog.moon_origin` (2 downstream)
  - partial: «Saturn origins remain `unknown`: primordial, ring-derived, or hybrid origins are competing hypotheses. Phobos/Deimos capture versus giant-impact debris remains contested; retain `unknown`» (1.9, best Kuramoto 2024)

- **Free-rotator periods/obliquities [4.10.3]** → `body.spin.rotation_period` (1 downstream)
  - partial: «Candidate rocky periods log-uniform 6–120 h, giants 8–30 h, slow tail 1–100 d» (1.9, best nssdc.gsfc.nasa.gov/planetary/factsheet/)

- **Methane absorption [6.2.2]** → `giant.methane_absorption` (1 downstream)
  - partial: «CH₄ ~10⁻⁴–10⁻² warm gas giants, 10⁻³–few×10⁻² ice giants» (1.9, best arXiv:1503.02476)
  - partial: «bands strengthen below ~150 K» (1.6, best Karkoschka 1994)
  - unsupported: «no 80–40 K switch» (1.0, best Fortney et al. 2008)

- **Minimum night temperature [6.4.3]** → `climate.profile_coldest_k` (1 downstream)
  - partial: «candidate `max(10–30 K,Tinternal)`, `Tnight/Teq` .1–1 by pressure/rotation» (1.7, best Wordsworth 2015)

- **Basin survival [6.6.7]** → `surface.basins` (1 downstream)
  - unsupported: «`S(t)=exp(-t/τreset)` only first approximation» (1.1, best Fernandes et al. 2013)
  - partial: «active surfaces τ .1–.3 Gyr, cold lunar-like large basins survive >3.8 Gyr, warm ice tens Myr–Gyr» (1.7, best Fernandes et al. 2013)

- **Surface/bulk abundance [6.7.2]** → `surface.materials` (1 downstream)
  - unsupported: «No universal multipliers» (1.2, best Taylor & McLennan 2008)
  - unsupported: «candidate partition factors .3–3 refractory, .01–1 crustal Fe, .1–10 volatiles, with explicit depth/state» (1.1, best Taylor & McLennan 2008)

- **H II area fraction [1.3.4]** → `galaxy.emission_fraction` (0 downstream)
  - unsupported: «model prior 0.1–1% of star-forming gas area (nominal 0.3%)» (1.1, best Haffner et al. 2009)
  - unsupported: «diffuse WIM-inclusive definition 1–5%» (1.3, best Haffner et al. 2009)

- **Disk mass/radius [5.1]** → `source.disk_flux` (0 downstream)
  - partial: «Disk mass lognormal around .03 M★ (range .01–.2), radius 30–100 AU (10–300)» (1.8, best Ansdell et al. 2016)
  - partial: «scalings Mdisk∝M★^1.0–1.9, Rc∝M★^.5–1.0» (1.9, best Andrews et al. 2013)

- **1-bar T/T_eff and core fraction [6.3.1]** → `giant.structure.core_radius` (0 downstream)
  - unsupported: «cores .02–.15 Mplanet gas giants, .1–.3 ice giants, broad tails» (1.4, best Wahl et al. 2017)

- **Winds/bands [6.3.2]** → `giant.band_contrast` (0 downstream)
  - partial: «do not scale directly with rotation. Bands ubiquitous in known giants» (1.6, best Sromovsky et al. 2015)

- **Winds/bands [6.3.2]** → `giant.belt` (0 downstream)
  - unsupported: «candidate belt probability .8–1 for rapid H/He giants» (1.4, best Sromovsky et al. 2015)

- **Vortices [6.3.3]** → `giant.vortices` (0 downstream)
  - unsupported: «0–4 only as descriptive Solar System prior» (0.0, best 10.1038/s41550-020-1165-0)
  - unsupported: «counts depend observing window» (0.0, best 10.1038/s41550-020-1165-0)

- **Ice-bearing area [6.4.4]** → `climate.ice_line_k` (0 downstream)
  - partial: «use material-specific vapor-pressure/transport curves, not 198/110-K cutoffs» (1.7, best Schörghofer 2007)

- **Cloud cover [6.4.7]** → `sky.cloud_coverage` (0 downstream)
  - partial: «Temperate N₂/O₂ water clouds .40–.75 (Earth ~.55–.70)» (1.8, best Yang et al. 2013)
  - unsupported: «other condensates <.1 to nearly 1» (1.1, best Rossow & Schiffer 1999)

- **Lowland fraction/relief [6.7.3]** → `surface.basin_fraction` (0 downstream)
  - partial: «Mars lowlands ~one-third to two-fifths under common thresholds» (1.6, best Smith et al. 1999)

- **Lowland fraction/relief [6.7.3]** → `surface.relief_scale` (0 downstream)
  - unsupported: «otherwise unresolved. Gravity is weak trend only» (1.1, best Smith et al. 1999)

- **Lowland fraction/relief [6.7.3]** → `surface.basin_fraction` (0 downstream)
  - partial: «require datum/threshold and include tectonics, erosion, lithosphere» (1.7, best Smith et al. 1999)

- **Twilight width [6.8]** → `illumination.terminator_width` (0 downstream)
  - unsupported: «No observed six-H law» (1.0, best aa.usno.navy.mil/faq/RST_defs)
  - unsupported: «radiative-transfer solution preferred. Heuristic `z≈N H`, N~4–8, with angular geometry and aerosols explicit» (1.3, best Ugolnikov & Maslov 2017)
