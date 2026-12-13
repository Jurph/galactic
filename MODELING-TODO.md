# Modeling TODO

Candidate priors in [SCIENCE-CANDIDATES.md](docs/research/SCIENCE-CANDIDATES.md) that no cited source states outright. Each item needs a derivation, a simulation, or an explicit modeling choice recorded as such, or a new source that scores it ≥ 2.5. When an item is settled by physics or a source, delete it here and update the candidate row; a recorded design choice moves to the list at the end until a source replaces it.

**Scores** are TypeSafe Jev's expected level on a 0–4 support rubric (0 source missing or falsified, 1 does not claim it, 2 partial, 3 strong, 4 settled) for each claim against each cited source, best source kept. Method of the first pass (2026-12-06): [citation-support.md](docs/research/citation-support.md). Re-scored 2026-12-13 against the current code, with each item's status checked in the code and GENERATION.md: [modeling-audit-2026-12-13.md](docs/research/modeling-audit-2026-12-13.md). Claims marked *now* state what the code does today. Re-runs move a score by about ±0.5: use the bands, not the decimals.

**Unsupported:** best source score < 1.5; no cited source states it. **Partial:** 1.5–2.5; a source supports part, and the rest is our inference. Bracketed numbers point into [SCIENCE-TODO.md](SCIENCE-TODO.md) and [GENERATION.md](GENERATION.md).

**Priority** is cascade size: the number of generated values downstream of the value the item sets, counted in [generation-graph.graphml](generation-graph.graphml) (183 values). Each item was mapped to its value by TypeSafe Jev from a per-row shortlist, asked twice with the options reversed; where the two answers differed (2 items) the larger cascade is used. The bulge-weight and disk-truncation items were reassigned by reading the code: `galaxy.stellar_profile` sets each sector's star count (`stars.py`), so they feed `galaxy.sector_density`. The counts predate the volatile history (2026-12) and are stale for atmosphere and surface items.

| Priority | Downstream values | Items |
|---|---|---|
| Critical | ≥ 100 | 5 |
| High | 50–99 | 4 |
| Medium | 10–49 | 21 |
| Low | < 10 | 22 |

## Critical

- **WDs with surviving planets [2.4.6]** → `system.planet_count` (132 downstream)
  - **Status (2026-12-13):** open — white-dwarf systems still get no planets (`generate.py`); no survival prior or debris channel.
  - partial: «do not use zero. Population prior 1–10% (nominal 3%), while detectable close transiting giants ≪1%» (1.9, best Robert et al. 2024)
  - supported: «debris is a separate channel» (2.5, best Robert et al. 2024)
  - unscored: now: «generate_system_for(record) raises ValueError and refuses to generate any system for a remnant (white-dwarf) host; such hosts have zero planets in the atlas by construction, not by a modeled survival probability» (no scorable source: none cited)

- **Planet count beyond calibrated host/planet domains [3.2]** → `system.planet_count` (132 downstream)
  - **Status (2026-12-13):** partial — Yang, Fulton, Mignon and Bryson calibrate most hosts; out-of-domain hosts keep the uniform fallback.
  - partial: «Yang et al. (2020) now calibrates Kepler-like counts. Legacy host fallback and unmeasured cold populations still need an incidence and multiplicity model.» (2.1, best Yang et al. 2020)
  - unsupported: now: «Main-sequence hosts 3000-7500K use Yang et al. 2020's logistic host-incidence and Poisson(rate 2.6 or 1.9) multiplicity fit; F/G/K 0.3-1.5 Msun hosts additionally draw up to one cold giant per band (2-8 AU p=0.141, 8-32 AU p=0.089) from Fulton et al.; cool dwarfs 0.10-0.75 Msun use Mignon et al. HARPS rate bins; hosts outside all of these (temperatures/masses outside the fitted ranges) still draw the legacy uniform count 1-6 (M dwarfs) or 3-9 (otherwise)» (1.4, best Yang et al. 2020)

- **Innermost orbit / dust rim [3.3]** → `body.orbit.semi_major_axis` (131 downstream)
  - **Status (2026-12-13):** partial — EPOS sets the first orbit for F/G/K inner multis; singletons and other hosts keep the √L fallback.
  - unsupported: «The EPOS 2-400 d fit covers the first orbit for F/G/K inner multis. A first-orbit or dust-rim model for other hosts and singleton systems remains open.» (1.4, best Mulders et al. 2018 (EPOS))
  - partial: now: «F/G/K multi-planet hosts (3900-7300K, >=2 planets) draw the first orbit from EPOS's fitted period distribution (prob per dlnP propto (P/12d)^1.6 below 12d, (P/12d)^-0.9 above, 2-400d range); every other host (singletons, M dwarfs, hosts outside 3900-7300K) still draws the legacy U(0.05,0.4)*sqrt(L) AU innermost orbit» (1.8, best Mulders et al. 2018 (EPOS))

- **Fallback types by insolation outside the Kepler period grids [4.1.1]** → `body.type_draw` (116 downstream)
  - **Status (2026-12-13):** open — the fallback type table by insolation zone is unchanged and still marked TODO.
  - unscored: «Fraction of planets by type (TE terrestrial, SE super-Earth, IG ice giant, GG gas giant) at orbital distance <0.1 AU: rocky/stripped .75–.95» (no scorable source: Dressing & Charbonneau 2015)
  - unsupported: «Fraction of planets by type at orbital distance 0.1–1 AU: TE+SE .70–.90» (1.0, best Fressin et al. 2013)
  - unsupported: «Fraction of planets by type at orbital distance 1–3 AU: TE+SE .35–.60, IG .15–.35» (0.9, best Dressing & Charbonneau 2015)
  - unsupported: «Fraction of planets by type beyond the snow line: IG+GG .35–.70» (0.8, best Fressin et al. 2013)
  - unsupported: now: «pg.generate_planet_type uses a fixed 7-zone (by d_eq AU) weight table with five types (SI/TE/CT/GG/SE and IG) whose numbers are an unsourced heuristic, unchanged since the item was filed, e.g. <0.1 AU: SI .50 TE .25 CT .10 GG .10 SE .05; 0.1-0.5 AU: TE .35 SE .40 SI .15 GG .05 IG .05» (1.2, best Fressin et al. 2013)

- **Fallback mass intervals outside the Kepler period grids [4.2]** → `body.mass` (105 downstream)
  - **Status (2026-12-13):** open — interval bounds now cite Seager et al. 2007 and Otegi et al. 2020; the log-uniform shape is unsourced.
  - unsupported: «candidate medians SI .5, TE 1, SE 6–8, IG 10–20 M⊕, GG 1 M_J» (1.2, best Chen & Kipping 2016)
  - unsupported: «scatter .4–.8 dex and brown-dwarf tail» (1.1, best Chen & Kipping 2016)
  - partial: now: «Out-of-grid/catalog-gap mass draws are logU (Earth masses) over fixed type ranges: SI 0.03-2, TE 0.3-5, SE 5-25, CT 5-50, IG 5-120, GG 50-5000, with the interval bounds attributed to Seager et al. 2007 and Otegi, Bouchy & Helled 2020 mass-radius relations, but the log-uniform shape itself unsourced» (1.6, best Otegi, Bouchy & Helled 2020)

## High

- **Composition [4.3]** → `body.composition` (97 downstream)
  - **Status (2026-12-13):** open — ice- and gas-giant composition ranges are unsourced uniform draws per type.
  - unsupported: «ice giants heavy elements .5–.9» (1.3, best Mankovich & Fuller 2021)
  - partial: «gas giants H/He .5–.95» (1.6, best Mankovich & Fuller 2021)
  - unscored: now: «Code draws IG ice_content U(.3,.7) and iron_content U(.05,.15) independently per planet, and GG iron_content U(0,.1)+ice_content U(0,.2)+carbon_content U(.05,.2) independently, with no explicit bulk H/He or heavy-element mass fraction tracked at all» (no scorable source: GENERATION.md §4.3)

- **Composition [4.3]** → `body.composition.iron` (91 downstream)
  - **Status (2026-12-13):** open — iron fraction is a flat uniform draw per type; GENERATION.md keeps its own TODO.
  - unsupported: «Correlated compositions: rocky CMF modes .15–.35, high tail .5–.75, low .02–.15» (1.0, best Unterborn et al. 2016)
  - unsupported: now: «iron_content is drawn uniform per type (e.g. TE U(.2,.4), SE U(.15,.35)), a single range per type with no multimodal/correlated structure» (0.9, best Zeng, Sasselov & Jacobsen 2016)

- **Rocky radius scatter [4.4.2]** → `body.radius` (90 downstream)
  - **Status (2026-12-13):** partial — the radius relation is sourced (Zeng et al. 2016, Otegi et al. 2020); the 3% scatter is not.
  - unsupported: «At known mass/CMF/no atmosphere, candidate 2–5% (central 3%)» (1.4, best Chen & Kipping 2016/2017)
  - partial: «observed rocky class 5–10% plus envelope tail» (1.5, best Chen & Kipping 2016/2017)
  - partial: now: «Radius now follows R=(1.07-0.21·CMF)·M^(1/3.7) (Zeng, Sasselov & Jacobsen 2016, consistent with Otegi et al. 2020's R∝M^0.29), with a flat 3% Gaussian scatter factor N(1,0.03) regardless of mass or composition» (1.6, best Zeng, Sasselov & Jacobsen 2016)

- **Composition [4.3]** → `body.composition.water_drawn` (55 downstream)
  - **Status (2026-12-13):** partial — the initial water draw is unsourced U(0, 0.9); the volatile history then evolves it (Luger & Barnes 2015).
  - unsupported: «rocky water 0–.5» (0.9, best Mankovich & Fuller 2021)
  - partial: now: «Initial surface water coverage is still drawn uniform(0, 0.9) with no source (procgen.py COMPOSITION_RANGES_BY_TYPE), but the planet's present water_coverage is the output of a volatile-history simulation (XUV/runaway-greenhouse loss, weathering, impact delivery) applied to that initial draw, not the raw draw itself» (1.6, best volatiles.py module docstring (Luger & Barnes 2015; Haqq-Misra et al. 2016))

## Medium

- **Surface pressure [4.6.3]** → `body.atmosphere.pressure` (38 downstream)
  - **Status (2026-12-13):** open — giant, AB and CT surface pressures are fixed log-uniform fact-sheet ranges.
  - unscored: «Log-uniform: exosphere 10⁻⁸–10⁻⁴ bar; tenuous 10⁻⁴–10⁻²; terrestrial 10⁻²–10^1.5; thick 10^1.5–10³» (no scorable source: NASA Planetary Fact Sheet)
  - unscored: «H/He by envelope fraction» (no scorable source: NASA Planetary Fact Sheet)
  - unscored: now: «Surface pressure for gas/ice giants, AB, CT and non-volatile rocky draws is still uniform(min,max) per atmosphere kind, bracketed only loosely by Solar-System bodies, unchanged since the original item» (no scorable source: NASA Planetary Fact Sheet)

- **Comet/asteroid/interstellar impacts [6.6.3]** → `source.comet` (38 downstream)
  - **Status (2026-12-13):** open (design choice against its source) — the 30% comet share sits outside Jewitt 2017's 5–20%.
  - unsupported: «Inner system candidate 80-95% asteroid, 5-20% comet» (0.9, best Jewitt et al. 2017)
  - unsupported: «outer/young scattering can be comet dominated. Asteroid speeds ~15-25 km/s, comet up to ~72» (1.0, best Guzik et al. 2020)
  - unsupported: now: «Code fixes COMET_SHARE_OF_TAIL at 0.3 of the tail flux everywhere (not distance- or age-dependent beyond the existing disk/snow-line scaling), with comet encounter speed = 1.2x the body's orbital speed, independent of the 80-95%/5-20% split cited originally.» (0.8, best Jewitt et al. 2017)

- **Comet/asteroid/interstellar impacts [6.6.3]** → `source.interstellar` (38 downstream)
  - **Status (2026-12-13):** partial — 1% interstellar share cites Do, Tucker & Tonry 2018, which scores below 2.5 for it.
  - unsupported: «interstellar 1% unresolved/upper prior» (1.3, best Jewitt et al. 2017)
  - unsupported: now: «Code sets INTERSTELLAR_SHARE_OF_TAIL = 0.01 (1%) directly, citing Do, Tucker & Tonry 2018's 'Oumuamua number-density estimate rather than Jewitt et al. 2017's 'upper prior'.» (1.3, best Do, Tucker & Tonry 2018)

- **Material albedo contributions [4.7.1]** → `body.albedo` (34 downstream)
  - **Status (2026-12-13):** partial — rocky bodies with a volatile history use measured spectra (Hu et al. 2012); giants, AB, CT and catalog bodies use the old formula.
  - unsupported: «Bounded mixture `A=clamp(ΣfᵢAᵢ+A_cloud,.02,.95)`, cloud term 0–.65, ±.1 scatter» (1.0, best Hapke 2012)
  - unsupported: «do not treat existing weights as observed ratios» (0.9, best Hapke 2012)
  - partial: now: «For rocky planets with a volatile history, albedo is now star-weighted broadband reflectance of measured mineral/ice/ocean spectra (Hu, Ehlmann & Seager 2012 crust mixtures; Shields et al. 2013 snow/blue-ice by host spectral type; Fresnel ocean reflectance), area-weighted by the simulated surface materials; for giants, AB, CT and non-volatile catalog bodies, the old `pg.generate_albedo` weighted-mean-plus-scatter formula (ice 0.75/water 0.08/rock 0.2/iron 0.15/carbon 0.1, still unsourced) is unchanged» (1.6, best Shields et al. 2013)

- **Weathered/frosted albedo [4.7.2]** → `body.albedo` (34 downstream)
  - **Status (2026-12-13):** partial — liquid-water reworking drives rocky weathering; non-volatile bodies keep fixed darkening multipliers; the rework rate is a design choice.
  - unsupported: «Fresh fine ice ~.6–.9 (candidate .55–.9), irradiated/dirty .2–.7» (0.9, best Lucey et al. 2014)
  - unsupported: «weathered surfaces exponential darkening with environment-dependent time, not fixed .4–.6 multiplier» (1.1, best Lucey et al. 2014)
  - unsupported: now: «For rocky planets with a volatile history, crust weathering state (fraction reworked to clay/granitoid vs fresh basalt/Fe-oxidized) is now a function of cumulative liquid-water-Gyr (capped at 1 Gyr, a design choice) and oxidation state, feeding measured mineral reflectance spectra instead of a fixed darkening multiplier; `settle_albedo`'s fixed `U(0.4,0.6)` airless-weathering multiplier and `U(0.6,0.85)` frost range are still used unchanged for every other body (no volatile history)» (1.1, best Hu, Ehlmann & Seager 2012 §V.4)

- **Icy-moon darkening [4.7.2; Sol exam]** → `body.albedo` (34 downstream)
  - **Status (2026-12-13):** open — no Ganymede/Callisto dose or contamination model; source DOI repaired 2026-12-13 (Carlson et al. 2005).
  - unsupported: «Fresh .6–.85, mature irradiated .2–.6» (0.9, best Carlson et al. 2005)
  - unsupported: «dose/contamination latent variables» (1.4, best Carlson et al. 2005)
  - unsupported: «requested age-dose ratio unresolved. Ganymede ~.43, Callisto .20–.22 are anchors» (0.8, best Carlson et al. 2005)
  - unscored: now: «Icy moons still use the same generic cold-ice-frost branch (U(0.6,0.85)) as any other icy body; no Ganymede/Callisto-specific dose-contamination model or correct citation exists» (no scorable source: none cited)

- **Eccentricity outside the fitted domains and joint architecture [4.8]** → `body.orbit.eccentricity` (30 downstream)
  - **Status (2026-12-13):** partial — Gilbert and Stevenson eccentricity fits are implemented; joint architecture, M dwarfs and RV completeness remain.
  - unsupported: «Kepler size marginals [113] and the detected-RV mixture [114] are implemented. Joint eccentricity, spacing and inclination, inner M dwarfs, and completeness correction of the RV tail remain open.» (1.2, best Gilbert, Petigura & Entrican 2025)
  - unsupported: now: «Eccentricity for systems outside the fitted host/radius/period domain (inner M dwarfs, other domains, catalog draws) still falls back to a flat Rayleigh(0.05,0.6) with no joint spacing/inclination coupling» (1.1, best He et al. 2020)

- **Small-body density scatter [4.4.3]** → `body.density` (28 downstream)
  - **Status (2026-12-13):** open — density scatter is a flat range per type bucket, not Carry 2012's family-conditioned lognormal.
  - unsupported: «Family lognormal σlnρ: compact asteroids .15–.30; porous/comet .3–.6; differentiated .05–.15; icy .15–.30» (1.2, best Carry 2012)
  - unsupported: now: «Density scatter is still a single fixed uniform range per coarse planet-type bucket (±8-15%), not conditioned on asteroid family (compact/porous/differentiated/icy) as Carry 2012 reports» (1.1, best Carry 2012)

- **Capture efficiency vs mass [5.3]** → `history.capture` (26 downstream)
  - **Status (2026-12-13):** partial — mechanism cited (Agnor & Hamilton 2006, Kegerreis 2025); no capture-efficiency curve by mass ratio.
  - supported: «Two-body capture impossible without dissipation» (3.0, best Astakhov et al. 2003)
  - unsupported: «binary exchange candidate .1-10% among suitable slow encounters, massive/small ratio unresolved (sensitivity 0.3-3)» (1.4, best Vokrouhlický, Nesvorný & Levison 2008)
  - unsupported: «Triton-like outcomes percent-level» (1.4, best Vokrouhlický, Nesvorný & Levison 2008)
  - unsupported: now: «Code calibrates whole-body capture efficiency (1.86e-9 per Hill-sphere pass at 2.4 km/s reference) to reproduce exactly one Triton-class capture at Neptune (plus 0.12 at Jupiter, 0.23 at Saturn, 0.30 at Uranus), and partial-capture efficiency (7.6e-5 at 10.8 km/s) to reproduce ~0.3 shreddings at Mars, scaling both by (v_ref/v∞)^2 for other bodies.» (1.0, best Agnor & Hamilton 2006)

- **Primordial moon loss [5.5.1]** → `history.moon_loss` (26 downstream)
  - **Status (2026-12-13):** open (design choice against its source) — the code uses the naive 1 − M/M_J form this item calls wrong.
  - partial: «No empirical fraction» (2.2, best Canup & Ward 2006)
  - unsupported: «broad model loss probability .1-.8 for giants, architecture-dependent, not linear `1-M/MJ`» (1.4, best Canup & Ward 2006)
  - unsupported: now: «Code's moon-loss probability is exactly the clamped linear form `1 - clamp(M/M_Jup, 0.25, 0.9)` (range 0.1-0.75 over Jupiter-to-super-Jupiter masses), the same functional shape the TODO explicitly says should not be used, with GENERATION.md flagging the mass dependence itself as unsourced.» (1.2, best Canup & Ward 2006)

- **Tidal moon destabilization [5.5.2]** → `history.destabilization` (26 downstream)
  - **Status (2026-12-13):** partial — the rate (0.1 per 4.6 Gyr) falls in the cited range but is still flagged unsourced.
  - unsupported: «Candidate .01-.2 per 4.5 Gyr in packed systems» (0.8, best Lainey et al. 2009)
  - partial: «isolated satellite unresolved/Q-dependent» (1.6, best Barnes & O'Brien 2002)
  - unsupported: now: «Code uses a flat rate of 0.1 destabilizations per 4.6 Gyr for any giant planet with >=2 non-captured moons, independent of Q, moon count beyond 2, or packing; the value sits inside the cited .01-.2 range but is cited to Wisdom et al. 2022 (a specific Saturn-moon-loss hypothesis) rather than Lainey et al. 2009's rate estimate.» (1.0, best Wisdom, Dbouk & Militzer et al. 2022)

- **Flyby / stripping [5.5.3]** → `history.near_encounter` (26 downstream)
  - **Status (2026-12-13):** partial — only a flat field-star plus rogue-planet rate; no dense birth-cluster regime. Sources repaired 2026-12-13.
  - unsupported: «No universal ratio» (1.1, best Wang et al. 2024)
  - unsupported: «field rate negligible over 4.5 Gyr, dense birth clusters can strip outer moons» (1.4, best Parker 2020)
  - unsupported: «specify cluster model rather than 40 km/s alone» (0.8, best Wang et al. 2024)
  - unscored: now: «Code models only a flat-rate field-star (0.1/pc^3) plus rogue-planet (20/star) flux at a fixed 40 km/s over the system's full age through 0.3 r_H, with no separate dense-birth-cluster epoch or cluster-density model; GENERATION.md cites Henry et al. 2018 (local RECONS density) and Sumi et al. 2023 (rogue-planet density) for the rate inputs, and still flags speed and stripping-depth as unsourced.» (no scorable source: Henry et al. 2018, Sumi et al. 2023)

- **Giant cooling law [6.2.3]** → `giant.internal_temperature` (21 downstream)
  - **Status (2026-12-13):** partial — an age-evolution exponent was added; the 0.6–1.35× scatter was not widened.
  - unsupported: «use age evolution and 0.3–3× scatter rather than .6–1.35 multiplier» (0.9, best Guillot 1999)
  - unsupported: now: «Internal temperature now is 100 K·(M/M_Jup)^0.3·(age/4.6 Gyr)^−0.3·U(0.6, 1.35): an age-evolution term (t^-0.3) was added since the 2026-12-06 review, but the multiplicative scatter is still 0.6–1.35× rather than the recommended 0.3–3×, and the 0.3/−0.3 exponents remain unfit to any cooling track.» (1.1, best Guillot 1999)

- **Regular moons: count/spacing/mass [7.1.3]** → `satellite.native_budget` (21 downstream)
  - **Status (2026-12-13):** partial — native-moon count, spacing and mass budget are coded; the weights are unsourced.
  - partial: «Solar-System anchor: Galilean 4, Saturn 7, Uranus 5, Neptune 1 (Triton excluded as captured). Candidate retained disk 1–4 substantial moons, spacing 1.3–2.0, total Msat/Mp~10^-4, hierarchical masses» (1.9, best Canup & Ward 2006)

- **Capture disruption/retrograde [7.2.7]** → `satellite.captured_moon` (21 downstream)
  - **Status (2026-12-13):** partial — retrograde capture chance is hard-coded at 0.4, below the claimed .5–.8.
  - unsupported: «Retrograde among captured irregulars candidate .5–.8» (1.0, best Agnor & Hamilton 2006)
  - unsupported: now: «Non-disruptive captures are retrograde with fixed probability 0.4 (hill_planet_radii*U(0.1,0.4) semi-major axis), below the candidate's 0.5-0.8 range and still an uncalibrated constant.» (1.0, best Agnor & Hamilton 2006)

- **Capture disruption/retrograde [7.2.7]** → `satellite.disruption_debris` (21 downstream)
  - **Status (2026-12-13):** open — partial-capture disruption is not conditioned on capture size.
  - unsupported: «disruption conditional on very large close capture .2–.7» (0.9, best Agnor & Hamilton 2006)

- **Capture disruption/retrograde [7.2.7]** → `satellite.captured_moon` (21 downstream)
  - **Status (2026-12-13):** open — `DISRUPTIVE_CAPTURE_CHANCE = 0.7` is still an uncalibrated constant.
  - unsupported: «both ratios otherwise unresolved, and 18% captive/70% disruptive are uncalibrated» (1.0, best Agnor & Hamilton 2006)

- **Giant pressure–temperature profile [6.3.1]** → `giant.effective_temperature` (20 downstream)
  - **Status (2026-12-13):** open — fixed 1.33 × T_eff conversion; no pressure–temperature profile.
  - unsupported: «The Sol exam benchmarks the fixed conversion at observed effective temperature, not a universal temperature ratio or a full atmospheric profile.» (1.0, best Lindal 1992)

- **Retrograde/prograde despun [4.10.2]** → `body.spin.axial_tilt` (15 downstream)
  - **Status (2026-12-13):** partial — tidal outcomes are modeled; the primordial obliquity draw is prograde-only, not isotropic.
  - unsupported: «Replace 30% flip: close-in candidate prograde .7-.9, retrograde .1-.3, resonance .05-.2» (0.9, best Barnes 2017)
  - unsupported: «initially isotropic gives 50% retrograde projections» (1.0, best Barnes 2017)
  - unsupported: now: «Primordial tilt is drawn prograde-only (0-60°, half-Gaussian σ=15°); retrograde outcomes arise only from later giant-impact kicks (isotropic) or (for captured moons) a 40% retrograde formation chance, not from the primary planet's initial spin draw or an explicit tidal-outcome probability table.» (0.9, best Barnes 2017)

- **Free-rotator periods/obliquities [4.10.3]** → `body.spin.axial_tilt` (15 downstream)
  - **Status (2026-12-13):** open — free-rotator obliquity is still a capped half-Gaussian.
  - unscored: «isotropic cos obliquity mixed with cold Rayleigh σ=10°-20°» (no scorable source: NASA Goddard/NSSDCA Planetary Fact Sheet)

- **Day-night contrast/pressure [6.4.2]** → `climate.heat_redistribution` (14 downstream)
  - **Status (2026-12-13):** open — day–night contrast is still P/(1 + P); no radiative or advective timescales.
  - partial: «Use ε≈τrad/τadv, with τrad≈cp p/(gσT³), τadv≈Rp/U, capped 0–1» (1.9, best Koll & Abbot 2016)
  - partial: «contrasts span tens to >1000 K» (1.6, best Komacek & Showman 2016)
  - unscored: now: «heat_redistribution is simply pressure_bar/(1+pressure_bar): airless bodies get 0 (no redistribution, full day/night contrast via the rotator/star-locked temperature profile), thick atmospheres approach 1 (near-uniform temperature), with no dependence on stellar flux, planet radius, or wind speed.» (no scorable source: none cited)

## Low

- **Moon classes/sizes [8.2]** → `moon.composition` (6 downstream)
  - **Status (2026-12-13):** partial — moon varieties and sizes are coded with linear-uniform ranges, not log-uniform or heavy-tailed.
  - unscored: «Classes: rocky/metallic; ice-rock; porous icy; volatile-rich/captured» (no scorable source: JPL Solar System Dynamics)
  - unscored: «rubble-pile. Candidate heavy-tailed/log-uniform sub-100 km to Mars-sized, conditioned on parent and mass budget» (no scorable source: JPL Solar System Dynamics)
  - unscored: now: «Moon mass is drawn `U(mass_range_earth)` per variety (e.g. rocky 0.0001-0.02 M_Earth, icy 0.0005-0.025, organic 0.0005-0.02, terrestrial 0.001-0.1 M_Earth) capped at a fixed max_fraction_of_parent (0.05-0.15), not a log-uniform or heavy-tailed draw, and no rubble-pile class exists.» (no scorable source: none cited)

- **Winds/bands [6.3.2]** → `giant.weather_stream` (4 downstream)
  - **Status (2026-12-13):** partial — wind range 60–350 m/s sits inside the claimed range but is unsourced.
  - unsupported: «Cloud winds 50–450 m/s (Solar System ~10–450)» (1.3, best Sromovsky et al. 2015)

- **Arm width/locus [1.1]** → `galaxy.arm_proximity` (3 downstream)
  - **Status (2026-12-13):** partial — arm pitch is per-arm from Reid et al. 2019 Table 2; the 0.4 kpc arm width is unsourced.
  - supported: «Logarithmic arms, pitch 12°–14° (candidate 12.8°±2°)» (2.6, best Reid et al. 2014)
  - partial: «FWHM 0.25–0.50 kpc at 4–8 kpc (w/R≈0.04–0.08), arm-specific radii ~3–12 kpc» (1.7, best Reid et al. 2014)
  - supported: now: «arm_proximity(radius, azimuth) is a Gaussian exp(-(d/0.4 kpc)^2) to the nearest chord of Reid et al. (2019) Table 2's per-arm finite log-spiral fits (separate pitch before/after each arm's kink); the 0.4 kpc width is fixed for every arm and radius and is explicitly unsourced in code» (2.6, best Reid et al. 2014)

- **Resurfacing rate [6.5.2]** → `surface.resurfacing` (3 downstream)
  - **Status (2026-12-13):** partial — the resurfacing formula exists (max of tidal, melt, ocean, internal terms); coefficients are uncalibrated.
  - unsupported: «Hazard sum plate+volcanic+cryovolcanic+impact» (0.9, best de Kleer et al. 2017)
  - unsupported: «Earth-like τ .1–.3 Gyr, stagnant lid >1 Gyr unless active» (0.8, best Hiesinger et al. 2000)
  - partial: «Io <~1 Ma surface ages» (1.6, best de Kleer et al. 2017)
  - unscored: now: «Resurfacing = clamp(max(tidal (×50 if icy), 2×melt_fraction, 0.6×min(1, ocean_fraction/0.1), internal_size_term), 0, 1), with internal = 1 − clamp(1.3 − 0.35·log10(M/M_Moon), 0, 1): a max of four heuristic hazard proxies, not a summed hazard rate, and not independently calibrated against Earth's 0.1-0.3 Gyr or Io's <1 Myr ages beyond saturating at 1.» (no scorable source: Valencia, O'Connell & Sasselov 2007, O'Neill & Lenardic 2007)

- **Gas arm/interarm [1.2.3]** → `galaxy.gas_density` (2 downstream)
  - **Status (2026-12-13):** open — arm/interarm gas contrast (0.3 + 0.7 × arm proximity) is unchanged.
  - unsupported: «Total gas contrast 1.3–2.5 (nominal 1.7)» (1.0, best Eden et al. 2013)
  - unsupported: «molecular/CO 2–4 (nominal 2.5)» (0.9, best Dobbs & Baba 2014)
  - unsupported: now: «Both H I and H2 (summed, not split) are multiplied by the same unsourced factor (0.3 + 0.7*arm_proximity), i.e. interarm gas is 0.3x the on-arm value (arm_proximity=1) regardless of species» (1.0, best Eden et al. 2013)

- **Tidal dissipation calibration [6.5.1]** → `moon.tidal_heating` (2 downstream)
  - **Status (2026-12-13):** partial — exponents follow Wisdom 2008 Eq. 1, but the cited source was not confirmed by re-scoring; the e/k2/Q distribution is open.
  - unsupported: now: «Wisdom (2008) Eq. 1 fixes the Mp^2.5 R^5 a^-7.5 exponents used in tidal_heating_relative_to_io under low-eccentricity synchronous conditions; this is only a relative power proxy (holding e and k2/Q fixed at Io's values), not an absolute heat-flux prediction for arbitrary e/k2/Q.» (1.4, best Wisdom 2008)
  - unsupported: «The distributions of forcing eccentricity and effective k2/Q, and their coupling to heat flux and resurfacing, remain open» (1.0, best Wisdom 2008)

- **Ring darkening/composition [7.3]** → `rings.age` (2 downstream)
  - **Status (2026-12-13):** partial — `ICE_RING_MAX_K` makes the icy/rocky split temperature-dependent; the pollution timescale is unsourced.
  - partial: «age remains contested» (2.2, best Iess et al. 2019)
  - partial: «darkening timescale unresolved, procedural prior .1–5 Gyr. Icy/rocky ratio by temperature unresolved» (1.6, best Filacchione et al. 2014)
  - unscored: now: «The ice/rock split for a ring is now temperature-determined: ring composition stays ice below 150 K equilibrium temperature; above it, the ring is recast as rock at 10% of the original mass (only the silicate fraction survives), rather than an unresolved ratio.» (no scorable source: none cited)

- **Moon atmospheres [8.3]** → `moon.atmosphere` (2 downstream)
  - **Status (2026-12-13):** partial — Jeans escape gates atmospheres; the base 50%/30% chances and transient channels are unsourced.
  - unsupported: «Dense atmosphere conditional on retention-capable moons candidate .1–.3 (Titan is the strong anchor)» (1.2, best Lorenz et al. 1997)
  - unsupported: «all-moon fraction much lower. Separate dense, transient and exosphere channels» (0.9, best Lorenz et al. 1997)
  - unscored: now: «Atmosphere presence is now gated by a physical Jeans-escape retention check (calculate_escape_velocity_km_s + can_retain_atmosphere) in addition to the fixed 50%/30% variety chance; there is still only one binary dense/none channel, no transient or exosphere state.» (no scorable source: none cited)

- **Free-rotator periods/obliquities [4.10.3]** → `body.spin.rotation_period` (1 downstream)
  - **Status (2026-12-13):** partial — lognormal and uniform period draws, not matched to the fact-sheet population.
  - unscored: «Candidate rocky periods log-uniform 6-120 h, giants 8-30 h, slow tail 1-100 d» (no scorable source: NASA Goddard/NSSDCA Planetary Fact Sheet)
  - unscored: now: «Code draws solid-body rotation period from a lognormal centered on 24 h (σ=0.9) clamped to 4-6000 h (up to 250 d, well beyond the TODO's suggested 1-100 d slow tail), and giant-planet period from flat uniform ranges (GG 9-18 h, IG 13-20 h) rather than a log-uniform 8-30 h range; none of these are fitted to the NASA fact-sheet rotation-period population.» (no scorable source: NASA Goddard/NSSDCA Planetary Fact Sheet)

- **Methane absorption [6.2.2]** → `giant.methane_absorption` (1 downstream)
  - **Status (2026-12-13):** partial — an unsourced 80–40 K proxy; no CH₄ abundance units.
  - unscored: «CH₄ ~10⁻⁴–10⁻² warm gas giants, 10⁻³–few×10⁻² ice giants» (no scorable source: Sromovsky, Fry & Kim 2011)
  - unsupported: «bands strengthen below ~150 K» (1.3, best Karkoschka 1994)
  - partial: «no 80–40 K switch» (1.6, best Fortney et al. 2008)

- **Minimum night temperature [6.4.3]** → `climate.profile_coldest_k` (1 downstream)
  - **Status (2026-12-13):** partial — a fixed 25 K floor anchored to the Moon, not a per-body internal temperature.
  - unsupported: «candidate max(10–30 K,Tinternal), Tnight/Teq .1–1 by pressure/rotation» (1.1, best Wordsworth 2015)
  - unsupported: now: «The generator uses a single fixed 25 K coldest-night floor (anchored to lunar permanently-shadowed craters) for every rotating body regardless of its own internal heat, combined with the same pressure-only redistribution proxy from item 38.» (0.9, best Wordsworth 2015)

- **Surface/bulk abundance [6.7.2]** → `surface.materials` (1 downstream)
  - **Status (2026-12-13):** partial — ice, tholin and sulfur area scales each rest on one body (Europa, Titan, Mars); bulk iron no longer reaches the surface (Weider et al. 2014). No cross-body relation.
  - partial: «No universal multipliers» (1.5, best McDonough & Sun 1995)
  - unsupported: «candidate partition factors .3–3 refractory, .01–1 crustal Fe, .1–10 volatiles, with explicit depth/state» (0.9, best Taylor & McLennan 2009)
  - partial: now: «Surface area/mass scale factors are now each anchored to one measured Solar System body: tholin coat = min(1, 0.91·(carbon+haze)) scaled to Titan (Lopes et al. 2020); water ice = min(1, 1.125·ice) scaled to Europa (King, Fletcher & Ligier 2022); sulfur content = 0.264·bulk_sulfur scaled to Mars Gusev soil (Gellert et al. 2006), bracketing Mercury (Nittler et al. 2011); bulk iron is explicitly withheld from the surface except for bare core fragments, anchored to Mercury's 1-2 wt% surface iron despite its large core (Weider et al. 2014).» (1.8, best Weider et al. 2014)

- **H II area fraction [1.3.4]** → `galaxy.emission_fraction` (0 downstream)
  - **Status (2026-12-13):** partial — the Kennicutt–Schmidt exponent is sourced; the 0.25 normalization is not.
  - unsupported: «model prior 0.1–1% of star-forming gas area (nominal 0.3%)» (1.0, best Haffner et al. 2009)
  - unsupported: «diffuse WIM-inclusive definition 1–5%» (1.1, best Haffner et al. 2009)
  - unsupported: now: «emission_fraction = min(1, 0.25*gas_density^1.4*(0.3+0.7*arm_proximity)), where the 1.4 exponent is the Kennicutt-Schmidt star-formation law and gas_density/arm_proximity are relative to the solar neighborhood (=1 there); the 0.25 leading coefficient is an unsourced normalization, and the quantity is now a relative star-formation-rate proxy rather than a literal HII area fraction calibrated against Haffner et al.'s 0.1-1%/1-5% area measurements» (1.1, best Haffner et al. 2009)

- **Disk mass/radius [5.1]** → `source.disk_flux` (0 downstream)
  - **Status (2026-12-13):** partial — the reservoir scaling cites Andrews 2020, which does not state the exponents used.
  - partial: «Disk mass lognormal around .03 M★ (range .01–.2), radius 30–100 AU (10–300)» (1.6, best Andrews et al. 2013)
  - partial: «scalings Mdisk∝M★^1.0–1.9, Rc∝M★^.5–1.0» (1.5, best Andrews et al. 2013)
  - unsupported: now: «The vagrant reservoir (bombardment.py Target.reservoir_scale, used by source.disk_flux) sets disk mass ∝ M★^1.0 and disk radius ∝ M★^0.7, giving reservoir_scale=(M★/M☉)^0.3/√L at d∝√L, and a fixed disk edge of 50·(M★/M☉)^0.7 AU calibrated to the Kuiper cliff; both exponents are explicitly flagged in code comments as uncertain, citing Andrews (2020)» (1.1, best Andrews, S. M. 2020)

- **Giant core fraction [6.3.1]** → `giant.structure.core_radius` (0 downstream)
  - **Status (2026-12-13):** partial — core mass is a deterministic interpolation by mass, not a broad-tailed draw, and can exceed the claimed upper bound.
  - unsupported: «cores .02–.15 Mplanet gas giants, .1–.3 ice giants, broad tails» (1.5, best Wahl et al. 2017)
  - unsupported: now: «Core mass is a deterministic function of planet mass, not a stochastic draw: gas giants clamp(10, 10+8*(1-M/M_Jup), 18) M_Earth (which falls to 0.03-0.19 of a sub-Jupiter-mass planet, exceeding the claimed .02-.15 upper bound for small giants), and ice giants are fixed at exactly 0.12 M_planet (within but at the low edge of .1-.3, with no tail).» (1.0, best Wahl et al. 2017)

- **Winds/bands [6.3.2]** → `giant.band_contrast` (0 downstream)
  - **Status (2026-12-13):** partial — band count is derived from Rhines scaling (in tension with the claim's premise); contrast range unsourced.
  - unsupported: «do not scale directly with rotation. Bands ubiquitous in known giants» (0.9, best Sromovsky et al. 2015)

- **Winds/bands [6.3.2]** → `giant.belt` (0 downstream)
  - **Status (2026-12-13):** open — belt probability is a flat 65%, below the claimed .8–1.
  - unsupported: «candidate belt probability .8–1 for rapid H/He giants» (1.0, best Sromovsky et al. 2015)

- **Vortices [6.3.3]** → `giant.vortices` (0 downstream)
  - **Status (2026-12-13):** partial — vortex count 0–4 matches the Solar System; no observing-window dependence. Source repaired 2026-12-13 (Trammell et al. 2014).
  - unsupported: «0–4 only as descriptive Solar System prior» (1.3, best Trammell et al. 2014)
  - partial: «counts depend observing window» (2.2, best Trammell et al. 2014)

- **Ice-bearing area [6.4.4]** → `climate.ice_line_k` (0 downstream)
  - **Status (2026-12-13):** open — fixed threshold on the annual mean; GENERATION.md flags the mismatch with Hayne et al.'s maximum-temperature criterion.
  - partial: «Hayne et al. apply 110 K to maximum lunar temperature, not the model's annual profile. Time-dependent airless ice loss and the 198 K thin-atmosphere cutoff remain open» (1.9, best Hayne, Aharonson & Schörghofer 2021)
  - unsupported: now: «The generator still applies three fixed thresholds (273.15 K above the triple point, 198 K in thin atmospheres, 110 K airless) to its own annual-mean temperature profile, not the maximum-temperature criterion the 110 K anchor was measured against, and no vapor-pressure/transport (Schörghofer 2007) ground-ice-stability model has replaced the cutoffs.» (1.3, best Schörghofer 2007)

- **Cloud cover [6.4.7]** → `sky.cloud_coverage` (0 downstream)
  - **Status (2026-12-13):** partial — the Earth N₂–O₂ regime matches Yang et al. 2013; other regimes are uncited design numbers.
  - unsupported: «Temperate N2/O2 water clouds .40–.75 (Earth ~.55–.70)» (1.1, best Stubenrauch et al. 2013)
  - unsupported: «other condensates <.1 to nearly 1» (0.8, best Rossow & Schiffer 1999)
  - unscored: now: «The N2/O2 regime's 0.55 mean sits inside the Yang et al. 2013-cited Earth range (0.55-0.70 per GENERATION.md), but the dust/sulfuric-acid/organic-haze/SO2 coverage values and spreads remain uncited design numbers per GENERATION.md's own TODO.» (no scorable source: none cited)

- **Lowland fraction/relief [6.7.3]** → `surface.relief_scale` (0 downstream)
  - **Status (2026-12-13):** open — relief is a pure gravity power law; no tectonics, erosion or lithosphere term. Source repaired 2026-12-13 (Wieczorek 2007).
  - unsupported: «otherwise unresolved. Gravity is weak trend only» (1.1, best Wieczorek 2007)
  - unscored: now: «relief_scale is purely (9.81/surface_gravity)^0.35, clamped 0.5-3, with no tectonic, erosion, or lithosphere-thickness term despite the candidate note that gravity alone is only a weak trend.» (no scorable source: none cited)

- **Twilight scattering height [6.8]** → `illumination.terminator_width`; spherical geometry is implemented.
  - **Status (2026-12-13):** partial — heuristic z ≈ N·H with geometry and horizon dip; the N cap of 6 is unsourced; no aerosol term.
  - unscored: «No observed six-H law» (no scorable source: USNO)
  - unsupported: «radiative-transfer solution preferred. Heuristic z≈N H, N~4–8, with angular geometry and aerosols explicit» (1.1, best Ugolnikov & Maslov 2017)
  - unsupported: now: «terminator_width_deg already implements angular stellar-disc geometry (star_diameter_deg/2) plus a spherical horizon-dip term (2*asin(sqrt(h/(2(R+h))))) using h = H*min(ln(1+10P),6); the N-cap of 6 lands inside the cited 4-8 range, but has no sourced justification and includes no aerosol term.» (1.0, best Ugolnikov & Maslov 2017)

## Recorded design choices

Settled as explicit choices in GENERATION.md; listed until a source replaces them. Items 16 and 24 above are choices that contradict their own sources, so they stay open.

- **Disk age bins [2.3.4]** → `system.age`: Star ages: flat U(0.01, 10) Gyr, documented as a simplification (GENERATION §2.3.4). Best alternative scored: thin plus thick disk, 1.9 (Snaith et al. 2015).
- **Giant impacts [5.2]** → `history.giant_impact`: Giant-impact counts and mass ratios: simulated per type, flagged unsourced in GENERATION.md; do not match O'Brien et al. 2006 (best 1.1).
- **Crust solidus [6.4.6]** → `climate.melt_fraction`: Crust solidus: fixed 1150 K, documented as a simplification citing Katz et al. (best 1.9).
- **Saturn mid-sized moons; Phobos/Deimos origins [9.5]** → `catalog.moon_origin`: Saturn's mid-sized moons and Phobos/Deimos: origin `unknown`, as recommended (best 2.0).
- **Lowland fraction/relief [6.7.3]** → `surface.basin_fraction`: Lowland fraction (wet and dry worlds): design ranges; the dry band brackets but is not centred on Mars (best 1.3).
- **Lowland fraction/relief [6.7.3]** → `surface.basin_fraction`: Lowland datum and threshold: same code as 63 (best 1.3).
