# MODELING-TODO audit (2026-12-13)

Every item of [MODELING-TODO.md](../../MODELING-TODO.md) as of 2026-12-06, checked against the code and GENERATION.md, then re-scored.

**Method.** One agent per section read the code and GENERATION.md and gave each item a status (modeled, sourced, design choice, superseded, partial, open) with file references, the item's original claims, and a *current* claim for what the code now does, each with its cited sources. Each source's DOI was checked against Crossref by script (author and year must match; citations without a DOI were looked up and kept only on an author–year match). TypeSafe Jev (`jev-1.14.0`) scored each claim–source pair on the 0–4 rubric of [citation-support.md](citation-support.md) from the abstract (OpenAlex, Semantic Scholar, or NASA ADS); pairs below 2.5 were re-scored on the 8 arXiv full-text passages that best match the claim, keeping the higher score. Not repeated from the first pass: asking twice with shuffled options and adjudicating borderline pairs by a reasoning agent. Scores move by about ±0.5 between runs.

**Repaired DOIs.** Six DOIs in the research notes pointed to unrelated papers or nowhere. Two were real works with wrong DOIs (Carlson et al. 2005 → 10.1016/j.icarus.2005.03.026; Raymond, Izidoro & Morbidelli 2020 → 10.2458/azu_uapress_9780816540068-ch012). Four did not exist and were replaced by real sources on the same question: Bancelin et al. 2015 → Badoux & Portegies Zwart 2026 (10.1051/0004-6361/202660120); Parker 2017 → Parker 2020 (10.1098/rsos.201271); Fletcher et al. 2020 → Trammell et al. 2014 (10.1016/j.icarus.2014.07.019); Nimmo & Matsui 2007 → Wieczorek 2007 (10.1016/B978-044452748-6.00156-5).

## 1. WDs with surviving planets [2.4.6] (Critical, 132 downstream)

**Verdict:** open — white-dwarf systems still get no planets (`generate.py`); no survival prior or debris channel.

**Evidence:** generate.py:1085-1086 still `if record.remnant: raise ValueError(...'remnant systems are not modelled yet')`; GENERATION.md §2.4.6 explicitly marks it `[TODO - find source for white-dwarf planetary-system survival and model them]`. No planet-count draw, debris-channel distinction, or non-zero population prior exists for WD hosts anywhere in generate.py/stars.py.

*Note:* SCIENCE-CANDIDATES.md best source (Robert et al. 2024, DOI unresolved in that row) was not found with a DOI in the repo's citation files; confirm whether citation-support.md records one before re-scoring.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | do not use zero. Population prior 1–10% (nominal 3%), while detectable close transiting giants ≪1% | 1.9 | Robert et al. 2024 (1.9, full-text passages) |
| original | debris is a separate channel | 2.5 | Robert et al. 2024 (2.5, full-text passages) |
| current | generate_system_for(record) raises ValueError and refuses to generate any system for a remnant (white-dwarf) host; such hosts have zero planets in the atlas by construction, not by a modeled survival probability | — | none cited |

## 2. Planet count beyond calibrated host/planet domains [3.2] (Critical, 132 downstream)

**Verdict:** partial — Yang, Fulton, Mignon and Bryson calibrate most hosts; out-of-domain hosts keep the uniform fallback.

**Evidence:** generate.py/GENERATION.md §3.2: Yang et al. 2020 [105] now calibrates host-incidence and Poisson multiplicity for main-sequence hosts 3000-7500K; Fulton et al. [106] calibrates cold-giant per-band probabilities (F/G/K, 0.3-1.5 M_sun); Mignon et al. HARPS bins [107] calibrate cool M-dwarf hosts 0.10-0.75 M_sun; Bryson et al. [153] and Dressing & Charbonneau [19] calibrate a temperate-planet overlay. But GENERATION.md §3.2 states outright: 'Outside the fitted temperatures, retain the legacy uniform count: 1–6 for M dwarfs, 3–9 otherwise' — the legacy fallback for hosts/architectures outside all of these calibrated grids is still unsourced and unchanged.

*Note:* Substantial code progress since 2026-12-06 scoring (Yang 2020 is now implemented), but the item's own residual concern (legacy fallback for out-of-domain hosts) is verbatim still true per GENERATION.md.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Yang et al. (2020) now calibrates Kepler-like counts. Legacy host fallback and unmeasured cold populations still need an incidence and multiplicity model. | 2.1 | Yang et al. 2020 (2.1, full-text passages) |
| current | Main-sequence hosts 3000-7500K use Yang et al. 2020's logistic host-incidence and Poisson(rate 2.6 or 1.9) multiplicity fit; F/G/K 0.3-1.5 Msun hosts additionally draw up to one cold giant per band (2-8 AU p=0.141, 8-32 AU p=0.089) from Fulton et al.; cool dwarfs 0.10-0.75 Msun use Mignon et al. HARPS rate bins; hosts outside all of these (temperatures/masses outside the fitted ranges) still draw the legacy uniform count 1-6 (M dwarfs) or 3-9 (otherwise) | 1.4 | Yang et al. 2020 (1.4, full-text passages); Fulton et al. (—, no_doi); Mignon et al. (—, no_doi) |

## 3. Innermost orbit / dust rim [3.3] (Critical, 131 downstream)

**Verdict:** partial — EPOS sets the first orbit for F/G/K inner multis; singletons and other hosts keep the √L fallback.

**Evidence:** GENERATION.md §3.3: F/G/K inner systems (3900-7300K) with >=2 planets now use the EPOS multi-planet fit [97] (Mulders et al. 2018) for the first orbit. 'For singleton inner systems and other hosts, keep U(0.05, 0.4)*sqrt(L) AU [5]... [TODO - calibrate innermost periods for the remaining hosts and singleton systems]' — code unchanged for that remaining domain.

*Note:* The item's described residual gap (singletons/other hosts) is still open verbatim; the multi-planet F/G/K piece it mentions is modeled.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | The EPOS 2-400 d fit covers the first orbit for F/G/K inner multis. A first-orbit or dust-rim model for other hosts and singleton systems remains open. | 1.4 | Mulders et al. 2018 (EPOS) (1.4, full-text passages) |
| current | F/G/K multi-planet hosts (3900-7300K, >=2 planets) draw the first orbit from EPOS's fitted period distribution (prob per dlnP propto (P/12d)^1.6 below 12d, (P/12d)^-0.9 above, 2-400d range); every other host (singletons, M dwarfs, hosts outside 3900-7300K) still draws the legacy U(0.05,0.4)*sqrt(L) AU innermost orbit | 1.8 | Mulders et al. 2018 (EPOS) (1.8, full-text passages) |

## 4. Fallback types by insolation outside the Kepler period grids [4.1.1] (Critical, 116 downstream)

**Verdict:** open — the fallback type table by insolation zone is unchanged and still marked TODO.

**Evidence:** GENERATION.md §4.1.1 still prints the same per-zone type-weight table (SI/TE/CT/GG/SE by d_eq band) used for out-of-survey/catalog-gap draws, flagged '[TODO - find source for the per-zone type weights]'. The weight values (e.g. <0.1 AU: SI .50 TE .25 CT .10 GG .10 SE .05) do not match any of the cited candidate ranges (Dressing & Charbonneau 2015, Fressin et al. 2013) and are not derived from them in code (pg.generate_planet_type).

*Note:* Code is fully unchanged from the item's description; the actual survey-covered draw (population.draw, Hsu/Kunimoto tables) only applies within the Kepler period/radius grids, so this fallback table is still load-bearing for every out-of-grid and catalog-gap draw.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Fraction of planets by type (TE terrestrial, SE super-Earth, IG ice giant, GG gas giant) at orbital distance <0.1 AU: rocky/stripped .75–.95 | — | Dressing & Charbonneau 2015 (—, no_doi) |
| original | Fraction of planets by type at orbital distance 0.1–1 AU: TE+SE .70–.90 | 1.0 | Fressin et al. 2013 (1.0, full-text passages) |
| original | Fraction of planets by type at orbital distance 1–3 AU: TE+SE .35–.60, IG .15–.35 | 0.9 | Dressing & Charbonneau 2015 (0.9, abstract) |
| original | Fraction of planets by type beyond the snow line: IG+GG .35–.70 | 0.8 | Fressin et al. 2013 (0.8, full-text passages) |
| current | pg.generate_planet_type uses a fixed 7-zone (by d_eq AU) weight table with five types (SI/TE/CT/GG/SE and IG) whose numbers are an unsourced heuristic, unchanged since the item was filed, e.g. <0.1 AU: SI .50 TE .25 CT .10 GG .10 SE .05; 0.1-0.5 AU: TE .35 SE .40 SI .15 GG .05 IG .05 | 1.2 | Dressing & Charbonneau 2015 (—, no_doi); Fressin et al. 2013 (1.2, full-text passages) |

## 5. Fallback mass intervals outside the Kepler period grids [4.2] (Critical, 105 downstream)

**Verdict:** open — interval bounds now cite Seager et al. 2007 and Otegi et al. 2020; the log-uniform shape is unsourced.

**Evidence:** GENERATION.md §4.2: 'out-of-grid and explicitly typed draws and catalog gaps use logU over the type range (Earth masses): SI 0.03-2, TE 0.3-5, SE 5-25, CT 5-50, IG 5-120, GG 50-5000. ... Ranges follow [24, 26]; log-uniform is [TODO - find source for log-uniform mass within each type].' Refs [24]=Seager et al. 2007 and [26]=Otegi, Bouchy & Helled 2020 (mass-radius relations) source the interval bounds themselves, but the log-uniform shape within each type is still unsourced and the item's own candidate (Chen & Kipping 2016 medians + lognormal scatter + brown-dwarf tail) is not what the code draws.

*Note:* The bounds are now sourced (different sources than the item cites), but the distributional shape the item actually asked about (lognormal median+scatter vs log-uniform) is unchanged and still flagged TODO in GENERATION.md.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | candidate medians SI .5, TE 1, SE 6–8, IG 10–20 M⊕, GG 1 M_J | 1.2 | Chen & Kipping 2016 (1.2, full-text passages) |
| original | scatter .4–.8 dex and brown-dwarf tail | 1.1 | Chen & Kipping 2016 (1.1, full-text passages) |
| current | Out-of-grid/catalog-gap mass draws are logU (Earth masses) over fixed type ranges: SI 0.03-2, TE 0.3-5, SE 5-25, CT 5-50, IG 5-120, GG 50-5000, with the interval bounds attributed to Seager et al. 2007 and Otegi, Bouchy & Helled 2020 mass-radius relations, but the log-uniform shape itself unsourced | 1.6 | Seager, Kuchner, Hier-Majumder & Militzer 2007 (1.4, abstract); Otegi, Bouchy & Helled 2020 (1.6, full-text passages) |

## 6. Disk age bins [2.3.4] (Critical, 101 downstream)

**Verdict:** design choice: Star ages: flat U(0.01, 10) Gyr, documented as a simplification (GENERATION §2.3.4). Best alternative scored: thin plus thick disk, 1.9 (Snaith et al. 2015).

**Evidence:** GENERATION.md §2.3.4: 'Age: U(0.01, 10) Gyr, a constant star-formation history over the disk age [2]. The constant rate is [TODO - find source for a flat disk star-formation history].' stars.py draws system.age uniformly over 0.01-10 Gyr; this is an explicitly documented, deliberate simplification (flat SFH), not the age-weighted lookback-time bins the item proposes.

*Note:* Code and doc are unchanged since the item was filed; classified as design_choice because GENERATION.md documents the flat-SFH draw as a deliberate (if admittedly unsourced) simplification rather than silence, but the underlying question the item raises is still fully open.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Normalized disk-star lookback-age weights: 0–1 Gyr .12; 1–3 .22; 3–6 .25; 6–9 .20; 9–11 .15; 11–13 .06 | 1.5 | Mor et al. 2019 (1.5, full-text passages) |
| original | Alternative: thin disk 85% with τ=7 Gyr exponential plus thick disk 15% at 9–12 Gyr | 1.3 | Snaith et al. 2015 (1.3, abstract) |
| current | system.age is drawn U(0.01, 10) Gyr, an explicitly flagged flat star-formation-history design choice that GENERATION.md itself marks as needing a source | 1.9 | Mor et al. 2019 (1.9, full-text passages); Snaith et al. 2015 (1.6, abstract) |

## 7. Composition [4.3] (High, 97 downstream)

**Verdict:** open — ice- and gas-giant composition ranges are unsourced uniform draws per type.

**Evidence:** procgen.py:569-633 COMPOSITION_RANGES_BY_TYPE still draws each field uniform per type (IG ice .3-.7 + iron .05-.15; GG iron 0-.1 + ice 0-.2 + carbon .05-.2, no explicit H/He mass fraction). GENERATION.md:350-363 documents the same table and explicitly flags it `[TODO - find source for the per-type composition ranges]`; no Mankovich & Fuller citation anywhere in GENERATION.md or bibliography.md.

*Note:* Unchanged since 2026-12-06 scoring; no code or doc change touches ice/gas giant bulk composition fractions.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | ice giants heavy elements .5–.9 | 1.3 | Mankovich & Fuller 2021 (1.3, full-text passages) |
| original | gas giants H/He .5–.95 | 1.6 | Mankovich & Fuller 2021 (1.6, full-text passages) |
| current | Code draws IG ice_content U(.3,.7) and iron_content U(.05,.15) independently per planet, and GG iron_content U(0,.1)+ice_content U(0,.2)+carbon_content U(.05,.2) independently, with no explicit bulk H/He or heavy-element mass fraction tracked at all | — | GENERATION.md §4.3 (—, no_doi) |

## 8. Composition [4.3] (High, 91 downstream)

**Verdict:** open — iron fraction is a flat uniform draw per type; GENERATION.md keeps its own TODO.

**Evidence:** procgen.py:569-633 draws iron_content uniform per type (e.g. TE .2-.4, no multimodality). GENERATION.md:362 says 'Iron fractions bracket Mercury to Moon-like cores [25]' (Zeng et al. 2016, a Solar-System anchor for the mass-radius law, not a correlated CMF-mode distribution) and explicitly marks the table `[TODO - find source for the per-type composition ranges]`.

*Note:* The GENERATION.md citation [25] (Zeng 2016) only anchors the iron-fraction endpoints to Mercury/Moon, not Unterborn's correlated-mode claim; status unchanged.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Correlated compositions: rocky CMF modes .15–.35, high tail .5–.75, low .02–.15 | 1.0 | Unterborn et al. 2016 (1.0, abstract) |
| current | iron_content is drawn uniform per type (e.g. TE U(.2,.4), SE U(.15,.35)), a single range per type with no multimodal/correlated structure | 0.9 | GENERATION.md §4.3 (—, no_doi); Zeng, Sasselov & Jacobsen 2016 (0.9, full-text passages) |

## 9. Rocky radius scatter [4.4.2] (High, 90 downstream)

**Verdict:** partial — the radius relation is sourced (Zeng et al. 2016, Otegi et al. 2020); the 3% scatter is not.

**Evidence:** generate.py:106-111 rocky_radius_km implements R=(1.07-0.21·CMF)·M^(1/3.7)·N(1,0.03) citing Zeng, Sasselov & Jacobsen 2016 and consistency with Otegi et al. 2020 (docstring + GENERATION.md:371-373 citing [25,26]). The mass-radius relation itself is now sourced/modeled. The 3% Gaussian scatter magnitude at fixed mass/CMF is still explicitly unsourced: GENERATION.md:372-373 '[TODO - find source for the 3% radius scatter at fixed mass and CMF]'.

*Note:* Mass-radius relation moved from unsourced to sourced; only the 3% scatter magnitude is still an open TODO, so the item is now a narrower residual than before.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | At known mass/CMF/no atmosphere, candidate 2–5% (central 3%) | 1.4 | Chen & Kipping 2016/2017 (1.4, full-text passages) |
| original | observed rocky class 5–10% plus envelope tail | 1.5 | Chen & Kipping 2016/2017 (1.5, full-text passages) |
| current | Radius now follows R=(1.07-0.21·CMF)·M^(1/3.7) (Zeng, Sasselov & Jacobsen 2016, consistent with Otegi et al. 2020's R∝M^0.29), with a flat 3% Gaussian scatter factor N(1,0.03) regardless of mass or composition | 1.6 | Zeng, Sasselov & Jacobsen 2016 (1.6, full-text passages); Otegi, Bouchy & Helled 2020 (1.2, abstract) |

## 10. Composition [4.3] (High, 55 downstream)

**Verdict:** partial — the initial water draw is unsourced U(0, 0.9); the volatile history then evolves it (Luger & Barnes 2015).

**Evidence:** procgen.py:579-596 still draws initial water_coverage uniform (0, 0.9) for TE/SE (no direct source), but generate.py:554-591 and volatiles.py now evolve that initial endowment through a full physics-based history (cosmic shoreline, runaway-greenhouse steam loss and XUV photolysis per Luger & Barnes 2015, weathering, impacts) before producing the planet's present `composition.water_coverage` (generate.py:587 `water = replace(composition, water_coverage=planet.cover(record.h2o.surface))`). The downstream value is no longer the raw draw.

*Note:* Partial: the final downstream value is now physically evolved (modeled), but the un-sourced uniform(0,.9) initial-water prior that feeds it is unchanged.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | rocky water 0–.5 | 0.9 | Mankovich & Fuller 2021 (0.9, abstract) |
| current | Initial surface water coverage is still drawn uniform(0, 0.9) with no source (procgen.py COMPOSITION_RANGES_BY_TYPE), but the planet's present water_coverage is the output of a volatile-history simulation (XUV/runaway-greenhouse loss, weathering, impact delivery) applied to that initial draw, not the raw draw itself | 1.6 | volatiles.py module docstring (Luger & Barnes 2015; Haqq-Misra et al. 2016) (1.6, full-text passages) |

## 11. Abiotic O₂ around M dwarfs [4.6.2.3] (High, 54 downstream)

**Verdict:** removed: modeled — abiotic O₂ simulated from Luger & Barnes 2015 photolysis (current claim 2.4)

**Evidence:** GENERATION.md:398-399 '4.6.2.3 Oxygen is not drawn here: abiotic O2 comes from water loss in the volatile history (§4.12.3)'. volatiles.py:700-793 `_steam`/`_photolysis_kg` directly implements Luger & Barnes 2015 eqs. 2-13, A6-A9 (energy-limited vs diffusion-limited H escape with O2 drag, ε_XUV=0.30) rather than drawing a scenario-probability roll. bibliography.md:100-103 confirms [38] Luger & Barnes 2015 is cited for exactly this mechanism.

*Note:* Resolved by direct simulation of the cited source's physics rather than a scenario-prior roll; delete from MODELING-TODO and update SCIENCE-CANDIDATES row to point at volatiles.py.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | scenario prior baseline .05, wet/high-XUV .30, dry/sinks .01 | 1.4 | Luger & Barnes 2015 (1.4, full-text passages) |
| current | Abiotic O2 is simulated per-planet from Luger & Barnes 2015's energy-limited/diffusion-limited hydrogen-escape equations (not a fixed scenario-probability draw); O2 builds up from steam photolysis inside the runaway-greenhouse/cosmic-shoreline regime, continuously as a function of stellar XUV history, planet mass/radius and age | 2.4 | Luger & Barnes 2015 (2.4, full-text passages) |

## 12. Atmosphere classes by insolation/escape [4.6.2.4] (High, 54 downstream)

**Verdict:** removed: superseded — retention by the Zahnle & Catling 2017 cosmic shoreline and the Kopparapu runaway limit

**Evidence:** atmospheres.py:1-61 replaces the Owen & Wu 2013 pressure-class/retention-logistic candidate with two literature gates ahead of the legacy table: Zahnle & Catling 2017 cosmic shoreline (I_xuv ∝ v_esc⁴, logistic retention, GENERATION.md:390-392 citing [37]) and Kopparapu et al. 2013 runaway-greenhouse flux limits (GENERATION.md:394-396 citing [34]). Only bodies that pass both gates fall through to the still-unsourced `pg.determine_atmosphere_type` table (GENERATION.md:401-410, explicit TODO) used for AB/CT/giants and as the rocky fallback branch structure.

*Note:* The retention gate is superseded by a different, cited source (Zahnle & Catling 2017) with its own unsourced sharpness-exponent design choice; the downstream kind-assignment table itself (pg.determine_atmosphere_type) remains the original unsourced heuristic, so re-score both the superseded original claim and the new shoreline claim.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | candidate pressure classes exosphere <10⁻⁶, tenuous 10⁻⁶–10⁻², terrestrial 10⁻²–10², volatile-rich >10² bar, plus H/He. Retention logistic λ~10→.1, λ~30→.9 with XUV/age factors | 1.3 | Owen & Wu 2013 (1.3, abstract) |
| current | Retention is now a logistic in cumulative XUV vs an escape-velocity-based cosmic shoreline (Zahnle & Catling 2017, sharpness exponent 2, a design choice: 50% retention on the line, ~10% at 3×), gated before a runaway-greenhouse check (Kopparapu et al. 2013); only after both gates does the unsourced legacy insolation/escape-velocity table in pg.determine_atmosphere_type assign a specific kind | 1.4 | Zahnle & Catling 2017 (1.4, full-text passages); Kopparapu et al. 2013 (erratum) (1.0, abstract) |

## 13. Giant impacts [5.2] (Medium, 44 downstream)

**Verdict:** design choice: Giant-impact counts and mass ratios: simulated per type, flagged unsourced in GENERATION.md; do not match O'Brien et al. 2006 (best 1.1).

**Evidence:** history.py:47 GIANT_IMPACT_RATE (Poisson mean 1.0-1.5 rocky, 0.3 GG), IMPACTOR_MASS_RATIO (0.005-0.3 rocky); roll_events():119-124 draws count/ratio/time (log-uniform 5-150 Myr). GENERATION.md §5.2 documents exact rates/ranges and explicitly flags them '[TODO - find source for giant-impact counts per planet type and impactor mass ratios]' — simulated and recorded as a stated design choice, not derived from O'Brien et al. 2006's specific Poisson(2, range 1-6) terrestrial late-accretion number or its q distribution (mode .05-.15).

*Note:* GENERATION.md §5.2 itself marks the rates/ratios as an open TODO despite being fully simulated; treat as a documented-but-unsourced design choice rather than 'open', since the behavior IS generated and recorded.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Terrestrial late accretion 1-5 (Poisson mean 2, range 1-6) | 1.0 | O'Brien et al. 2006 (0.9, ADS abstract); Raymond, Izidoro & Morbidelli 2020 (0.8, abstract); Canup 2004 (0.9, ADS abstract); Asphaug 2017 (1.0, full-text passages) |
| original | q=.01-.3, mode .05-.15, >.3 rare. Giant-planet rate unresolved/model-only | 0.9 | O'Brien et al. 2006 (0.9, ADS abstract) |
| current | Code draws a Poisson count per planet type (SI 1.0, TE 1.5, SE 1.5, CT 0.5, IG 1.0, GG 0.3, AB 0), each impact's mass ratio log-uniform (rocky 0.005-0.3, IG 0.005-0.2, GG 0.001-0.03), and impact time log-uniform(5,150) Myr; GENERATION.md documents this as unsourced. | 1.1 | Canup 2004 (1.1, ADS abstract); Kegerreis et al. 2018 (—, no_doi) |

## 14. Atmosphere classes by insolation/escape [4.6.2.4] (Medium, 38 downstream)

**Verdict:** removed: superseded — rocky surface pressure continuous from the volatile ledger; giants are item 15

**Evidence:** For volatile-history rocky planets (SI/TE/SE), `atmosphere_from`/`_air` (volatiles.py:127-151) sets pressure as the continuous sum of simulated CO2/N2/O2/H2O partial pressures from the mass ledger, with `kind` falling out of the resulting gas-share thresholds (share>=0.5 etc.) rather than a hard pre-assigned class. generate.py:416-425,463-469 routes these planets through `_volatile_history` instead of `pg.generate_atmosphere`'s fixed log-uniform ranges. Gas/ice giants and non-volatile bodies still use the old fixed-range table (GENERATION.md:412-417, explicit TODO).

*Note:* Owen 2018 itself is not cited in bibliography.md; the continuous outcome is achieved independently via the volatile-history mass ledger, which happens to match the item's underlying claim for the rocky subset only.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Continuous loss outcome rather than hard observed classes | 1.7 | Owen 2018 (1.7, abstract) |
| current | For SI/TE/SE planets, surface pressure is now the continuous sum of simulated gas-reservoir partial pressures (outgassing, weathering, impacts, XUV/runaway loss per Luger & Barnes 2015 and Haqq-Misra et al. 2016), with the discrete `kind` label derived from the resulting gas-share fractions rather than imposed; gas/ice giants and non-volatile bodies (AB, CT) still draw pressure from a fixed log-uniform range per kind | 1.1 | Luger & Barnes 2015 (1.1, full-text passages); Haqq-Misra et al. 2016 (1.0, full-text passages) |

## 15. Surface pressure [4.6.3] (Medium, 38 downstream)

**Verdict:** open — giant, AB and CT surface pressures are fixed log-uniform fact-sheet ranges.

**Evidence:** procgen.py:1617-1629 ATMOSPHERE_PRESSURE_RANGES and generate.py:155-163 build_atmosphere still draw pressure as a fixed log-uniform range per kind for gas/ice giants, AB, CT and any non-volatile rocky draw. GENERATION.md:412-417 documents the same ranges and explicitly marks them `[TODO - find source for the surface-pressure ranges]`, citing only NASA fact sheets [81] as a loose Solar-System bracket.

*Note:* Unchanged for the body classes it still governs (giants, AB, CT); see item 14/n=14 for the rocky subset that now bypasses this table via the volatile history.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Log-uniform: exosphere 10⁻⁸–10⁻⁴ bar; tenuous 10⁻⁴–10⁻²; terrestrial 10⁻²–10^1.5; thick 10^1.5–10³ | — | NASA Planetary Fact Sheet (—, no_doi) |
| original | H/He by envelope fraction | — | NASA Planetary Fact Sheet (—, no_doi) |
| current | Surface pressure for gas/ice giants, AB, CT and non-volatile rocky draws is still uniform(min,max) per atmosphere kind, bracketed only loosely by Solar-System bodies, unchanged since the original item | — | NASA Planetary Fact Sheet (—, no_doi) |

## 16. Comet/asteroid/interstellar impacts [6.6.3] (Medium, 38 downstream)

**Verdict:** open (design choice against its source) — the 30% comet share sits outside Jewitt 2017's 5–20%.

**Evidence:** bombardment.py:47-51 ASTEROID_VINF_FRACTION/COMET_VINF_FRACTION/COMET_SHARE_OF_TAIL=0.3 feed sources() (bombardment.py:215-232), which splits the reservoir/comet/interstellar tail shares and gives comets a higher v_inf (1.2x orbital speed) and separate size cap/variety. GENERATION.md does not cite a specific comet-share source in text; the 0.3 comet-of-tail share is an in-code constant ('at the solar neighbourhood') not tied to Jewitt et al. 2017's 5-20% comet figure.

*Note:* The 'reservoir' source share is (1 - COMET_SHARE_OF_TAIL - INTERSTELLAR_SHARE_OF_TAIL), so comet (0.3) and interstellar (0.01) shares jointly set the implicit non-comet/non-interstellar ('asteroid-like') share at 69%, outside the cited 80-95% inner-system range even before local/disk weighting.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Inner system candidate 80-95% asteroid, 5-20% comet | 0.9 | Steel 2015 (—, no_abstract); Jewitt et al. 2017 (0.9, abstract) |
| original | outer/young scattering can be comet dominated. Asteroid speeds ~15-25 km/s, comet up to ~72 | 1.0 | Guzik et al. 2020 (1.0, abstract) |
| current | Code fixes COMET_SHARE_OF_TAIL at 0.3 of the tail flux everywhere (not distance- or age-dependent beyond the existing disk/snow-line scaling), with comet encounter speed = 1.2x the body's orbital speed, independent of the 80-95%/5-20% split cited originally. | 0.8 | Jewitt et al. 2017 (0.8, abstract) |

## 17. Comet/asteroid/interstellar impacts [6.6.3] (Medium, 38 downstream)

**Verdict:** partial — 1% interstellar share cites Do, Tucker & Tonry 2018, which scores below 2.5 for it.

**Evidence:** bombardment.py:51 INTERSTELLAR_SHARE_OF_TAIL=0.01, comment '≈0.1 au⁻³ 'Oumuamua-class bodies (Do, Tucker & Tonry 2018), all small'; used in sources() (bombardment.py:230-231). GENERATION.md §5.5.3 and bibliography.md:212-213 [79] cite Do, Tucker & Tonry 2018 for the interstellar population used in both bombardment.py and history.py (near-encounter flyby accounting).

*Note:* This item's claimed 1% value and the code's 0.01 constant match numerically; the source swapped from Jewitt 2017 (cited as 'best' in the TODO) to Do, Tucker & Tonry 2018 (cited in code/GENERATION.md), a stronger, dedicated interstellar-density paper.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | interstellar 1% unresolved/upper prior | 1.3 | Jewitt et al. 2017 (1.3, abstract); Do, Tucker & Tonry 2018 (1.1, full-text passages) |
| current | Code sets INTERSTELLAR_SHARE_OF_TAIL = 0.01 (1%) directly, citing Do, Tucker & Tonry 2018's 'Oumuamua number-density estimate rather than Jewitt et al. 2017's 'upper prior'. | 1.3 | Do, Tucker & Tonry 2018 (1.3, full-text passages) |

## 18. Material albedo contributions [4.7.1] (Medium, 34 downstream)

**Verdict:** partial — rocky bodies with a volatile history use measured spectra (Hu et al. 2012); giants, AB, CT and catalog bodies use the old formula.

**Evidence:** For volatile-history rocky planets (generate.py:587-591 → energy_balance.py Surface.under/surface_albedo), albedo is now computed entirely from reflectance.py's measured-spectra model: Hu, Ehlmann & Seager (2012) mineral mixtures star-weighted by blackbody spectrum, plus Fresnel ocean reflectance — not the Hapke bounded-mixture formula. For giants, AB, CT and catalog bodies without a volatile history, `pg.generate_albedo` (procgen.py:767-875) still runs the old weighted-mean-plus-random-variation formula, documented unchanged in GENERATION.md:421-424 with an explicit TODO for the component albedos/weights.

*Note:* Split finding: rocky volatile-bearing bodies are now modeled from measured spectra (reflectance.py); giants/AB/CT/catalog-only bodies still run the unsourced legacy formula GENERATION.md documents with an open TODO.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Bounded mixture `A=clamp(ΣfᵢAᵢ+A_cloud,.02,.95)`, cloud term 0–.65, ±.1 scatter | 1.0 | Hapke 2012 (1.0, abstract) |
| original | do not treat existing weights as observed ratios | 0.9 | Hapke 2012 (0.9, abstract) |
| current | For rocky planets with a volatile history, albedo is now star-weighted broadband reflectance of measured mineral/ice/ocean spectra (Hu, Ehlmann & Seager 2012 crust mixtures; Shields et al. 2013 snow/blue-ice by host spectral type; Fresnel ocean reflectance), area-weighted by the simulated surface materials; for giants, AB, CT and non-volatile catalog bodies, the old `pg.generate_albedo` weighted-mean-plus-scatter formula (ice 0.75/water 0.08/rock 0.2/iron 0.15/carbon 0.1, still unsourced) is unchanged | 1.6 | Hu, Ehlmann & Seager 2012 (1.5, full-text passages); Shields et al. 2013 (1.6, full-text passages) |

## 19. Weathered/frosted albedo [4.7.2] (Medium, 34 downstream)

**Verdict:** partial — liquid-water reworking drives rocky weathering; non-volatile bodies keep fixed darkening multipliers; the rework rate is a design choice.

**Evidence:** For volatile-history rocky planets, surface.py:57-120 `crust_rocks`/`cover_materials` now derives weathering state physically: liquid-water-gyr-reworked fraction of basalt into clay/granitoid (capped at REWORKING_GYR=1.0 Gyr, surface.py:42-45), oxidizing-vs-reducing crust (Fe-oxidized weathering), and cold-body tholin/water-ice coats scaled to Titan/Europa anchors (surface.py:18-26) — feeding reflectance.py's measured spectra rather than a fixed darkening multiplier. `settle_albedo` (generate.py:114-125) still applies the original fixed airless-weathering multiplier `U(0.4,0.6)` and frost range `U(0.6,0.85)` for non-volatile bodies, documented unchanged in GENERATION.md:426-430 with an explicit TODO.

*Note:* The reworking timescale (REWORKING_GYR=1.0) is itself an explicit design choice (surface.py:42-45 comment: 'How fast is unmeasured beyond Earth... a design choice'), not a sourced value; score both the original Lucey claim and this new design-choice claim.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Fresh fine ice ~.6–.9 (candidate .55–.9), irradiated/dirty .2–.7 | 0.9 | Lucey et al. 2014 (0.9, abstract) |
| original | weathered surfaces exponential darkening with environment-dependent time, not fixed .4–.6 multiplier | 1.1 | Lucey et al. 2014 (1.1, abstract) |
| current | For rocky planets with a volatile history, crust weathering state (fraction reworked to clay/granitoid vs fresh basalt/Fe-oxidized) is now a function of cumulative liquid-water-Gyr (capped at 1 Gyr, a design choice) and oxidation state, feeding measured mineral reflectance spectra instead of a fixed darkening multiplier; `settle_albedo`'s fixed `U(0.4,0.6)` airless-weathering multiplier and `U(0.6,0.85)` frost range are still used unchanged for every other body (no volatile history) | 1.1 | Hu, Ehlmann & Seager 2012 §V.4 (1.1, full-text passages); Mansfield et al. 2019 (0.9, full-text passages) |

## 20. Icy-moon darkening [4.7.2; Sol exam] (Medium, 34 downstream)

**Verdict:** open — no Ganymede/Callisto dose or contamination model; source DOI repaired 2026-12-13 (Carlson et al. 2005).

**Evidence:** No code path specific to Ganymede/Callisto-style dose/contamination darkening was found in reflectance.py, surface.py or energy_balance.py; icy bodies still fall through the same generic `settle_albedo` ice-frost branch (`U(0.6,0.85)` for ice>=0.2 and cold, generate.py:121-122) used for all cold icy bodies, with no age-dose latent variable. SCIENCE-CANDIDATES.md:47 still flags the cited DOI as unresolved: 'Carlson et al. 2005... ⚠ DOI does not resolve to this work; intended paper not found (review 2026-12-06)'.

*Note:* Fully unchanged/open: the cited source's DOI still does not resolve to the intended work per the 2026-12-06 review note in SCIENCE-CANDIDATES.md, and no replacement source or dose-based model has been added.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Fresh .6–.85, mature irradiated .2–.6 | 0.9 | Carlson et al. 2005 (0.9, ADS abstract) |
| original | dose/contamination latent variables | 1.4 | Carlson et al. 2005 (1.4, ADS abstract) |
| original | requested age-dose ratio unresolved. Ganymede ~.43, Callisto .20–.22 are anchors | 0.8 | Carlson et al. 2005 (0.8, ADS abstract) |
| current | Icy moons still use the same generic cold-ice-frost branch (U(0.6,0.85)) as any other icy body; no Ganymede/Callisto-specific dose-contamination model or correct citation exists | — | none cited |

## 21. Eccentricity outside the fitted domains and joint architecture [4.8] (Medium, 30 downstream)

**Verdict:** partial — Gilbert and Stevenson eccentricity fits are implemented; joint architecture, M dwarfs and RV completeness remain.

**Evidence:** population.py:234-271 implements both cited fits in full: `kepler_eccentricity` (Gilbert et al. 2025, Table 3, size-conditioned Beta fits truncated below a non-impacting limit) and `rv_eccentricity` (Stevenson et al. 2025, Eq. 18/Table 2 exponential+Rayleigh mixture). generate.py:348-358,443-445 `_system_eccentricity` dispatches to these when `system_eccentricity` is set and the draw is not from a catalog; otherwise it falls back to a plain Rayleigh(0.05,0.6). GENERATION.md:435-450 documents the same domain limits (1-100 d, 0.5-16 R⊕, 4700-6500 K hosts) and states the joint eccentricity/spacing/inclination model remains unimplemented.

*Note:* This item's own text already describes the marginal fits as implemented; the residual (joint architecture, M dwarfs, RV completeness) is unchanged, so this is a true 'partial', not fully open.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Kepler size marginals [113] and the detected-RV mixture [114] are implemented. Joint eccentricity, spacing and inclination, inner M dwarfs, and completeness correction of the RV tail remain open. | 1.2 | Gilbert, Petigura & Entrican 2025 (1.2, full-text passages); Stevenson, Haswell, Faria et al. 2025 (1.1, full-text passages) |
| current | Eccentricity for systems outside the fitted host/radius/period domain (inner M dwarfs, other domains, catalog draws) still falls back to a flat Rayleigh(0.05,0.6) with no joint spacing/inclination coupling | 1.1 | He et al. 2020 (1.1, full-text passages) |

## 22. Small-body density scatter [4.4.3] (Medium, 28 downstream)

**Verdict:** open — density scatter is a flat range per type bucket, not Carry 2012's family-conditioned lognormal.

**Evidence:** procgen.py:664-764 `calculate_density_from_composition` still uses a single fixed random-variation range per planet-type bucket (±8% CT, ±15% GG/IG, ±12% others), not Carry (2012)'s family-conditioned lognormal σ_lnρ by asteroid family (compact/porous/differentiated/icy). GENERATION.md:375-379 documents the identical formula and explicitly marks it `[TODO - find source for the density adjustments and spreads]`.

*Note:* Unchanged since 2026-12-06; no code touches calculate_density_from_composition's variation ranges.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Family lognormal σlnρ: compact asteroids .15–.30; porous/comet .3–.6; differentiated .05–.15; icy .15–.30 | 1.2 | Carry 2012 (1.2, full-text passages) |
| current | Density scatter is still a single fixed uniform range per coarse planet-type bucket (±8-15%), not conditioned on asteroid family (compact/porous/differentiated/icy) as Carry 2012 reports | 1.1 | Carry 2012 (1.1, full-text passages) |

## 23. Capture efficiency vs mass [5.3] (Medium, 26 downstream)

**Verdict:** partial — mechanism cited (Agnor & Hamilton 2006, Kegerreis 2025); no capture-efficiency curve by mass ratio.

**Evidence:** history.py:51-61 CAPTURE_EFFICIENCY=1.86e-9 at CAPTURE_REFERENCE_VINF_KM_S=2.4 ('calibrated on Sol: one major capture at Neptune... Mars ≈0.3 shreddings (Kegerreis 2025)'); PARTIAL_CAPTURE_EFFICIENCY=7.6e-5. GENERATION.md §5.3-5.4 states the mechanism (Hill-sphere binary-exchange captures, Roche-limit partial captures) with efficiency ∝ (v_ref/v∞)², citing Agnor & Hamilton 2006 [63] for the Neptune/Triton calibration and Kegerreis et al. 2025 [67] for the Mars partial-capture calibration.

*Note:* Mechanism (Hill-sphere binary exchange, Roche-limit shredding) and calibration anchors are now explicit and cited; the mass-ratio-dependent efficiency curve from Vokrouhlický et al. 2008 is not reproduced (code uses only a v_inf^-2 efficiency law, constant in mass ratio within each capture class).

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Two-body capture impossible without dissipation | 3.0 | Astakhov et al. 2003 (3.0, ADS abstract) |
| original | binary exchange candidate .1-10% among suitable slow encounters, massive/small ratio unresolved (sensitivity 0.3-3) | 1.4 | Vokrouhlický, Nesvorný & Levison 2008 (1.4, abstract); Nesvorný et al. 2007 (1.1, abstract) |
| original | Triton-like outcomes percent-level | 1.4 | Vokrouhlický, Nesvorný & Levison 2008 (1.4, abstract); Agnor & Hamilton 2006 (1.3, ADS abstract) |
| current | Code calibrates whole-body capture efficiency (1.86e-9 per Hill-sphere pass at 2.4 km/s reference) to reproduce exactly one Triton-class capture at Neptune (plus 0.12 at Jupiter, 0.23 at Saturn, 0.30 at Uranus), and partial-capture efficiency (7.6e-5 at 10.8 km/s) to reproduce ~0.3 shreddings at Mars, scaling both by (v_ref/v∞)^2 for other bodies. | 1.0 | Agnor & Hamilton 2006 (1.0, ADS abstract); Kegerreis et al. 2025 (—, no_doi) |

## 24. Primordial moon loss [5.5.1] (Medium, 26 downstream)

**Verdict:** open (design choice against its source) — the code uses the naive 1 − M/M_J form this item calls wrong.

**Evidence:** history.py:149 uses `1 - min(0.9, max(0.25, mass_kg / JUPITER_MASS_KG))` — exactly the clamped-linear `1-M/MJ` form the item says is unsupported ('not linear 1-M/MJ'). GENERATION.md §5.5.1 documents the formula and cites Canup & Ward 2006 [60] / Sasaki et al. 2010 [61] for the mechanism (no inner-disk cavity, migrating moons fall in, last survives) but explicitly flags: '[TODO - find source for moon-loss probability versus giant mass]'.

*Note:* The code uses precisely the naive linear-in-mass form the original TODO criticized as unsupported, and GENERATION.md itself still lists the mass dependence as an open TODO — this is the least-improved item in the batch.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | No empirical fraction | 2.2 | Canup & Ward 2006 (2.2, ADS abstract) |
| original | broad model loss probability .1-.8 for giants, architecture-dependent, not linear `1-M/MJ` | 1.4 | Canup & Ward 2006 (1.4, ADS abstract) |
| current | Code's moon-loss probability is exactly the clamped linear form `1 - clamp(M/M_Jup, 0.25, 0.9)` (range 0.1-0.75 over Jupiter-to-super-Jupiter masses), the same functional shape the TODO explicitly says should not be used, with GENERATION.md flagging the mass dependence itself as unsourced. | 1.2 | Canup & Ward 2006 (1.2, ADS abstract); Sasaki, Stewart & Ida 2010 (1.0, abstract) |

## 25. Tidal moon destabilization [5.5.2] (Medium, 26 downstream)

**Verdict:** partial — the rate (0.1 per 4.6 Gyr) falls in the cited range but is still flagged unsourced.

**Evidence:** history.py:50,156-159 DESTABILIZATION_RATE=0.1 per 4.6 Gyr for giants (GG/IG) with the destabilized moon never the largest or captured one (plan_satellites:355-361). GENERATION.md §5.5.2 cites Wisdom et al. 2022 [86] (Saturn obliquity from a lost satellite) for the mechanism but flags: '[TODO - find source for the satellite destabilization rate]'.

*Note:* Numerically the 0.1 rate falls inside Lainey et al. 2009's .01-.2 range, but GENERATION.md documents the actual citation as Wisdom et al. 2022 and still marks the rate itself unsourced.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Candidate .01-.2 per 4.5 Gyr in packed systems | 0.8 | Lainey et al. 2009 (0.8, ADS abstract) |
| original | isolated satellite unresolved/Q-dependent | 1.6 | Barnes & O'Brien 2002 (1.6, full-text passages) |
| current | Code uses a flat rate of 0.1 destabilizations per 4.6 Gyr for any giant planet with >=2 non-captured moons, independent of Q, moon count beyond 2, or packing; the value sits inside the cited .01-.2 range but is cited to Wisdom et al. 2022 (a specific Saturn-moon-loss hypothesis) rather than Lainey et al. 2009's rate estimate. | 1.0 | Wisdom, Dbouk & Militzer et al. 2022 (1.0, abstract) |

## 26. Flyby / stripping [5.5.3] (Medium, 26 downstream)

**Verdict:** partial — only a flat field-star plus rogue-planet rate; no dense birth-cluster regime. Sources repaired 2026-12-13.

**Evidence:** history.py:161-164 Poisson(flyby_mean(target, 0.3*hill_radius_km)); bombardment.py:64-69 STARS_PER_CUBIC_PC=0.1, ROGUE_PLANETS_PER_STAR=20.0, FLYBY_SPEED_KM_S=40.0, cited to Henry et al. 2018 [9] (RECONS local stellar density) and Sumi et al. 2023 [80] (rogue-planet density), not to the item's own cited sources. GENERATION.md §5.5.3 documents the mechanism (field-star + rogue-planet flux through 0.3·r_H at 40 km/s) and explicitly flags: '[TODO - find source for flyby speed and moon-stripping depth]'.

*Note:* The code's near_encounter model is the field-rate half of the original claim ('field rate negligible over 4.5 Gyr') with different citations than the TODO lists; the recommended dense-birth-cluster regime is not modeled at all.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | No universal ratio | 1.1 | Wang et al. 2024 (1.1, full-text passages) |
| original | field rate negligible over 4.5 Gyr, dense birth clusters can strip outer moons | 1.4 | Badoux & Portegies Zwart 2026 (1.1, abstract); Parker 2020 (1.4, abstract); Wang et al. 2024 (0.7, abstract) |
| original | specify cluster model rather than 40 km/s alone | 0.8 | Wang et al. 2024 (0.8, abstract) |
| current | Code models only a flat-rate field-star (0.1/pc^3) plus rogue-planet (20/star) flux at a fixed 40 km/s over the system's full age through 0.3 r_H, with no separate dense-birth-cluster epoch or cluster-density model; GENERATION.md cites Henry et al. 2018 (local RECONS density) and Sumi et al. 2023 (rogue-planet density) for the rate inputs, and still flags speed and stripping-depth as unsourced. | — | Henry et al. 2018 (—, no_doi); Sumi et al. 2023 (—, no_doi) |

## 27. Absolute tidal-locking thresholds and dissipation [4.9.1] (Medium, 22 downstream)

**Verdict:** removed: modeled — constant-time-lag tides and Goldreich & Peale resonance capture (Leconte et al. 2010, 2015)

**Evidence:** orbits.py TidalSpinBudget.for_orbit (115-157) and evolve (186-216): fixed effective k2/Q (SOLID_K2_OVER_Q=1e-3, GIANT_K2_OVER_Q=1e-5, +ocean term scaled by liquid coverage), orbit-averaged constant-time-lag eccentricity functions (Leconte et al. 2010 [123]), full exponential-damping spin integration toward an eccentricity-dependent equilibrium rate (not simple sync), atmospheric thermal-tide competition (Leconte et al. 2015 [125]), and physically-derived higher-order spin-orbit resonance capture via Goldreich-Peale energy balance (Goldreich & Peale 1966 [126]). GENERATION.md §4.9.1-4.9.4 documents all of this in detail, citing [123,124,125,126].

*Note:* This is the strongest-modeled item in the batch: the log-uniform-prior/single-exponential approach named in the TODO has been fully replaced by a cited, physically integrated tidal theory. Downstream count (22) should be re-checked against current callers of body.spin.tidal_lock.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Q/k₂ log-uniform 10²-10⁵; `P_sync=1-exp(-t_age/t_sync)` | 1.5 | Barnes 2017 (1.5, full-text passages); Matsumura, Peale & Rasio 2010 (1.2, abstract) |
| current | Code integrates a constant-time-lag gravitational torque (fixed effective k2/Q, not log-uniform) plus atmospheric thermal torque to the true equilibrium spin rate over elapsed time, testing capture into 3:2, 2:1, 5:2, 3:1, 7:2, 4:1 spin-orbit resonances via a Goldreich-Peale energy-balance probability, rather than drawing a single synchronization probability from an exponential-decay formula. | 1.7 | Leconte, Chabrier, Baraffe & Levrard 2010 (1.1, full-text passages); Goldreich & Peale 1966 (1.4, abstract); Leconte, Wu, Menou & Murray 2015 (1.7, full-text passages) |

## 28. Giant cooling law [6.2.3] (Medium, 21 downstream)

**Verdict:** partial — an age-evolution exponent was added; the 0.6–1.35× scatter was not widened.

**Evidence:** src/galactic/surface.py:349-350 `derive_giant`: internal = JUPITER_INTERNAL_K*(M/M_Jup)^0.3*(age_years/4.6e9)^-0.3*rng.uniform(0.6,1.35); GENERATION.md:677-680 documents the same formula and still flags `[TODO - find source for the giant cooling-law exponents and spread]`.

*Note:* The code change (adding the age^-0.3 term) directly answers the original complaint's first half (age evolution); the scatter-widening half was not adopted. Worth re-scoring as a changed claim, not the original.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | use age evolution and 0.3–3× scatter rather than .6–1.35 multiplier | 0.9 | Guillot 1999 (0.9, abstract); Pearl & Conrath 1991 (0.8, abstract); Li et al. 2018 (0.9, abstract); Wang et al. 2025 (0.8, abstract) |
| current | Internal temperature now is 100 K·(M/M_Jup)^0.3·(age/4.6 Gyr)^−0.3·U(0.6, 1.35): an age-evolution term (t^-0.3) was added since the 2026-12-06 review, but the multiplicative scatter is still 0.6–1.35× rather than the recommended 0.3–3×, and the 0.3/−0.3 exponents remain unfit to any cooling track. | 1.1 | Guillot 1999 (1.1, abstract) |

## 29. Regular moons: count/spacing/mass [7.1.3] (Medium, 21 downstream)

**Verdict:** partial — native-moon count, spacing and mass budget are coded; the weights are unsourced.

**Evidence:** src/galactic/history.py:255-272 `_native_moons`: GG 3-5 / IG 2-5 moons, budget=mass_kg*logU(5e-5,3e-4) (SATELLITE_MASS_RATIO), spacing ×U(1.4,1.8); GENERATION.md:861-874 documents the same and still has `[TODO - find source for native moon counts, spacing and mass weights]`.

*Note:* Architecture is fully coded (history.py:_native_moons, plan_satellites) and matches the candidate's qualitative shape (disk 1-4+, mass ratio ~1e-4), but GENERATION.md keeps the TODO: the specific count/spacing/weight constants are still unsourced constants, not derived from a cited model.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Solar-System anchor: Galilean 4, Saturn 7, Uranus 5, Neptune 1 (Triton excluded as captured). Candidate retained disk 1–4 substantial moons, spacing 1.3–2.0, total Msat/Mp~10^-4, hierarchical masses | 1.9 | Canup & Ward 2006 (1.9, ADS abstract); JPL Solar System Dynamics (—, no_doi) |

## 30. Capture disruption/retrograde [7.2.7] (Medium, 21 downstream)

**Verdict:** partial — retrograde capture chance is hard-coded at 0.4, below the claimed .5–.8.

**Evidence:** src/galactic/history.py:335-338 `plan_satellites`: `retrograde = rng.uniform(0, 1) < 0.4` for a non-disruptive capture; GENERATION.md:897-898 still carries `[TODO - find source for capture/disruption probabilities ...]`.

*Note:* Unchanged since the 2026-12-06 review: still a bare constant (0.4) not matching the cited .5-.8 candidate range.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Retrograde among captured irregulars candidate .5–.8 | 1.0 | Agnor & Hamilton 2006 (1.0, ADS abstract) |
| current | Non-disruptive captures are retrograde with fixed probability 0.4 (hill_planet_radii*U(0.1,0.4) semi-major axis), below the candidate's 0.5-0.8 range and still an uncalibrated constant. | 1.0 | Agnor & Hamilton 2006 (1.0, ADS abstract) |

## 31. Capture disruption/retrograde [7.2.7] (Medium, 21 downstream)

**Verdict:** open — partial-capture disruption is not conditioned on capture size.

**Evidence:** src/galactic/history.py:340-347 `plan_satellites` partial_capture branch: `pieces = rng.randint(1, 2)` unconditional on impactor-to-planet mass ratio; GENERATION.md:890,897-898 TODO unchanged.

*Note:* No size-ratio conditioning exists in the partial-capture branch; still unsupported exactly as flagged in 2026-12-06.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | disruption conditional on very large close capture .2–.7 | 0.9 | Agnor & Hamilton 2006 (0.9, ADS abstract) |

## 32. Capture disruption/retrograde [7.2.7] (Medium, 21 downstream)

**Verdict:** open — `DISRUPTIVE_CAPTURE_CHANCE = 0.7` is still an uncalibrated constant.

**Evidence:** src/galactic/history.py:63 `DISRUPTIVE_CAPTURE_CHANCE = 0.7` and :319-320 use; GENERATION.md:885-888,897-898 documents the same 70% constant with an explicit TODO that capture/disruption probabilities are unsourced.

*Note:* DISRUPTIVE_CAPTURE_CHANCE=0.7 is literally the same number flagged as uncalibrated; comment at history.py:55-57 calibrates CAPTURE_EFFICIENCY (capture rate) against Sol, not this 0.7/0.18 branch split. Unchanged, still open.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | both ratios otherwise unresolved, and 18% captive/70% disruptive are uncalibrated | 1.0 | Agnor & Hamilton 2006 (1.0, ADS abstract) |

## 33. Giant pressure–temperature profile [6.3.1] (Medium, 20 downstream)

**Verdict:** open — fixed 1.33 × T_eff conversion; no pressure–temperature profile.

**Evidence:** src/galactic/surface.py:191,227 `ONE_BAR_OVER_EFFECTIVE = 1.33` fixed conversion, used in `derive_giant_structure`; GENERATION.md:686-692 documents the same fixed 1.33·T_eff conversion with `[TODO - find a pressure-temperature profile to replace the fixed 1-bar conversion ...]` still present; SCIENCE-TODO.md:108 repeats the open question verbatim.

*Note:* Unchanged: still a single fixed multiplier, no profile. GENERATION.md and SCIENCE-TODO.md both still carry open TODOs on this exact point.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | The Sol exam benchmarks the fixed conversion at observed effective temperature, not a universal temperature ratio or a full atmospheric profile. | 1.0 | Wahl et al. 2017 (0.8, abstract); Helled et al. 2020 (0.9, abstract); Lindal 1992 (1.0, abstract); Militzer et al. 2022 (0.8, abstract) |

## 34. Despun/free rotators [4.9.2] (Medium, 18 downstream)

**Verdict:** removed: modeled — despun and free rotators derived from tidal evolution

**Evidence:** orbits.py TidalSpinBudget.evolve (186-216): computes the actual outcome — locked (goal within resonance width, line 211-213), captured into a higher-order resonance via _capture()'s Goldreich-Peale probability (159-184, 206-210), or left asynchronous (214-216) — as a deterministic consequence of the body's torque/eccentricity/triaxiality parameters rather than drawing from fixed synchronous/resonance/asynchronous percentages.

*Note:* Claim is now effectively an output-validation question (does the simulated population's outcome distribution match observed/predicted bands) rather than a parameter choice to fix; a population-level comparison script could re-score this directly against Lyu et al. 2024.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | model outcome after evolution: synchronous 60-80%, resonance 10-30%, asynchronous remainder, strongly parameter-dependent | 1.1 | Barnes 2017 (1.1, abstract); Lyu et al. 2024 (1.0, abstract) |

## 35. Greenhouse optical depth/pressure [6.4.1] (Medium, 18 downstream)

**Verdict:** removed: modeled — Eddington grey greenhouse with water-vapour feedback, calibrated to Venus, Earth and Titan

**Evidence:** climate.py:48-65 (dry_optical_depth, greenhouse_optical_depth) implements a per-bar grey absorber table (CO2 1.5, N2/O2 and N2 0.2, N2/CH4 0.45, H2O 1.5, SO2 1.0, H2/He 1.0, O2 0.2) plus a half-strength Clausius-Clapeyron water-vapor feedback iterated 30x to a stable fixed point, and surface_temperature_k (climate.py:68-69) applies the Eddington grey relation T_s=T_eq(1+0.75*tau)^0.25 — this is exactly the Nakajima et al. 1992-style relation the item asked for, not merely the τ≈(3/4)(Ts⁴/Teff⁴−2/3) inverse form. GENERATION.md §6.4.1 documents the calibration (Venus→~735K, Titan→~94K, Earth→~288K) citing Pierrehumbert 2010 [87]; it still flags '[TODO - find source for the absorber table, 0.64 normalization and half-strength feedback]'.

*Note:* This is one of the more thoroughly modeled items: code already implements the physics in the way the row envisioned (grey Eddington + CC water feedback), calibrated against three Solar System bodies. The remaining gap is only the two calibration constants (0.64 baseline, 0.5 damping), which GENERATION.md still marks TODO. Recommend status upgrade in citation-support once Nakajima et al. is checked for an actual 288 K water-vapor tau value.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Use grey relation τIR≈(3/4)(Ts⁴/Teff⁴−2/3) and composition opacity | 1.2 | Pierrehumbert 2010 (—, no_doi); Goldblatt et al. 2013 (1, ADS abstract); Nakajima, Hayashi & Abe 1992 (1.2, abstract) |
| original | Earth-like τ~1–2, CO2 1–100 depending pressure/lines | 1.0 | Nakajima, Hayashi & Abe 1992 (1.0, abstract) |
| original | full CC feedback, not half by default | 1.2 | Nakajima, Hayashi & Abe 1992 (1.2, abstract) |
| current | The code uses WATER_VAPOR_TAU_AT_288K=0.64 and WATER_VAPOR_FEEDBACK=0.5 (half-strength CC) explicitly to keep Earth's 288 K a stable fixed point of the iterated feedback loop (full strength would give loop gain ~1.25, an unstable runaway); this is a documented design choice, not a sourced CC feedback magnitude. | — | Pierrehumbert 2010 (—, no_doi) |

## 36. Retrograde/prograde despun [4.10.2] (Medium, 15 downstream)

**Verdict:** partial — tidal outcomes are modeled; the primordial obliquity draw is prograde-only, not isotropic.

**Evidence:** orbits.py generate_spin:230 draws initial tilt `min(60, |gauss(0,15)|)` — always 0-60°, never isotropic, never initially retrograde; GENERATION.md §4.10 flags '[TODO - find source for free-rotator period and primordial obliquity distributions]'. Giant impacts (history.py apply_impacts_to_spin:187-198) CAN flip a body to retrograde (axial_tilt_deg > 90) via an isotropic impact-angular-momentum kick, and TidalSpinBudget resonance/sync capture (orbits.py:210,213) deterministically sets tilt to 0.0 on lock rather than drawing prograde/retrograde/resonance fractions.

*Note:* Tidal-outcome tilt (post-lock) is now physically derived (good); but the primordial/pre-tidal obliquity draw remains prograde-only and is explicitly flagged unsourced in GENERATION.md — same underlying code (generate_spin) as item 37.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Replace 30% flip: close-in candidate prograde .7-.9, retrograde .1-.3, resonance .05-.2 | 0.9 | Barnes 2017 (0.9, full-text passages) |
| original | initially isotropic gives 50% retrograde projections | 1.0 | Barnes 2017 (1.0, full-text passages) |
| current | Primordial tilt is drawn prograde-only (0-60°, half-Gaussian σ=15°); retrograde outcomes arise only from later giant-impact kicks (isotropic) or (for captured moons) a 40% retrograde formation chance, not from the primary planet's initial spin draw or an explicit tidal-outcome probability table. | 0.9 | Barnes 2017 (0.9, full-text passages) |

## 37. Free-rotator periods/obliquities [4.10.3] (Medium, 15 downstream)

**Verdict:** open — free-rotator obliquity is still a capped half-Gaussian.

**Evidence:** orbits.py generate_spin:230 tilt = `min(60, |gauss(0,15)|)`: a half-Gaussian capped at 60°, not an isotropic-cosine-mixed-with-cold-Rayleigh(σ=10-20°) model. GENERATION.md §4.10 cites only [81] (NASA fact sheet) for the tilt cap and explicitly flags: '[TODO - find source for free-rotator period and primordial obliquity distributions]'.

*Note:* Unchanged from the TODO's description: still a single capped Gaussian, explicitly flagged unsourced in GENERATION.md; same code path as item 36 (duplicate downstream target body.spin.axial_tilt).

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | isotropic cos obliquity mixed with cold Rayleigh σ=10°-20° | — | NASA Goddard/NSSDCA Planetary Fact Sheet (—, no_doi) |

## 38. Day-night contrast/pressure [6.4.2] (Medium, 14 downstream)

**Verdict:** open — day–night contrast is still P/(1 + P); no radiative or advective timescales.

**Evidence:** climate.py:72-74 heat_redistribution(pressure_bar) = pressure_bar/(1+pressure_bar) is the entire implementation — a monotonic 0→1 logistic-like proxy in pressure alone, with no cp, g, sigma, T, planet radius or wind speed terms. It does not implement ε≈τrad/τadv, τrad≈cp·p/(g·σ·T³), τadv≈Rp/U from Koll & Abbot 2016 at all. GENERATION.md §6.4.2 explicitly still says '[TODO - find source for the pressure-redistribution law]'; nothing in energy_balance.py or radiation.py substitutes for it (grepped, no tau_rad/tau_adv anywhere in the package).

*Note:* Unchanged from the 2026-12-06 score: still an unsourced one-line proxy; this item is still genuinely open, not partial-by-code. The downstream count of 14 is plausible (feeds temperature_profiles for every rotator/star-locked body).

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Use ε≈τrad/τadv, with τrad≈cp p/(gσT³), τadv≈Rp/U, capped 0–1 | 1.9 | Koll & Abbot 2016 (1.9, full-text passages); Showman et al. 2013 (1.1, full-text passages); Komacek & Showman 2016 (1.1, full-text passages) |
| original | contrasts span tens to >1000 K | 1.6 | Komacek & Showman 2016 (1.6, full-text passages) |
| current | heat_redistribution is simply pressure_bar/(1+pressure_bar): airless bodies get 0 (no redistribution, full day/night contrast via the rotator/star-locked temperature profile), thick atmospheres approach 1 (near-uniform temperature), with no dependence on stellar flux, planet radius, or wind speed. | — | none cited |

## 39. Moon classes/sizes [8.2] (Low, 6 downstream)

**Verdict:** partial — moon varieties and sizes are coded with linear-uniform ranges, not log-uniform or heavy-tailed.

**Evidence:** src/galactic/procgen.py:1176-1294 `generate_moon_variety_by_parent` (variety weights R/I/O/T by parent type and distance) and `generate_moon_size` (uniform mass/radius ranges per variety, capped by parent-mass fraction); GENERATION.md:916-919 documents the same with `[TODO - find source for moon variety and size tables]`.

*Note:* Code exists (not absent) but implements a different distribution shape (linear-uniform, not log-uniform/heavy-tailed) than the candidate recommended; no rubble-pile class is modeled.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Classes: rocky/metallic; ice-rock; porous icy; volatile-rich/captured | — | JPL Solar System Dynamics (—, no_doi) |
| original | rubble-pile. Candidate heavy-tailed/log-uniform sub-100 km to Mars-sized, conditioned on parent and mass budget | — | JPL Solar System Dynamics (—, no_doi) |
| current | Moon mass is drawn `U(mass_range_earth)` per variety (e.g. rocky 0.0001-0.02 M_Earth, icy 0.0005-0.025, organic 0.0005-0.02, terrestrial 0.001-0.1 M_Earth) capped at a fixed max_fraction_of_parent (0.05-0.15), not a log-uniform or heavy-tailed draw, and no rubble-pile class exists. | — | none cited |

## 40. Winds/bands [6.3.2] (Low, 4 downstream)

**Verdict:** partial — wind range 60–350 m/s sits inside the claimed range but is unsourced.

**Evidence:** src/galactic/surface.py:286 `wind = exp(rng.uniform(log(60), log(350))) * (1 + 7*daynight)`; GENERATION.md:694-699 documents the same and still has `[TODO - find source for the wind prior, day-night wind factor and band contrast/waviness ranges]`.

*Note:* Range (60-350, up to ~2800 with daynight boost) sits inside the claimed 50-450 m/s but is not wired to any citation in GENERATION.md; TODO is still open.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Cloud winds 50–450 m/s (Solar System ~10–450) | 1.3 | Sromovsky et al. 2015 (1.3, full-text passages); Kaspi et al. 2018 (1.0, ADS abstract); Porco et al. 2003 (1.1, abstract) |

## 41. Crust solidus [6.4.6] (Low, 4 downstream)

**Verdict:** design choice: Crust solidus: fixed 1150 K, documented as a simplification citing Katz et al. (best 1.9).

**Evidence:** climate.py:42 ROCK_SOLIDUS_K=1150.0 ('basalt begins to melt') is a single fixed threshold used in _surface_climate (climate.py:304-308): melt = 1 - fraction_below(annual_temps, ROCK_SOLIDUS_K). GENERATION.md §6.4.6 states explicitly: 'This is a procedural melt threshold, not a measured universal basalt solidus. Terrestrial mantle melting calculations depend on pressure, water content, and mineralogy [111]. [TODO - choose a crust composition and pressure-dependent solidus model for the generated worlds]'. The MODELING-TODO item itself (not a scored claim list) already states the same conclusion: 'Katz et al. [111] show why a single threshold is not universal; a mantle-peridotite law is not a substitute for choosing the generator's crust composition and pressure.'

*Note:* Treat as settled-as-a-choice: GENERATION.md already documents the 1150 K threshold as an explicit, acknowledged simplification citing Katz et al. for why it isn't universal — this matches the 'design_choice' bucket rather than 'open', even though the TODO list still asks for a better model. Low priority (4 downstream) and the choice is unlikely to move without a full crust/depth model the rest of the generator doesn't have.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Composition/pressure range: dry peridotite 1400–1500 K, hydrous 1000–1200 K, generic silicate 1100–1500 K; expose water/pressure | 1.5 | Hirschmann 2000 (1.3, abstract); Katz, Spiegelman & Langmuir 2003 (1.5, abstract); Herzberg, Raterron & Zhang 2000 (1.4, abstract) |
| current | The generator uses a single fixed basalt solidus (1150 K) as a procedural melt threshold for all rocky-body crusts regardless of composition, pressure or water content, and documents this as a known simplification rather than a sourced universal constant. | 1.9 | Katz, Spiegelman & Langmuir 2003 (1.9, abstract) |

## 42. Arm width/locus [1.1] (Low, 3 downstream)

**Verdict:** partial — arm pitch is per-arm from Reid et al. 2019 Table 2; the 0.4 kpc arm width is unsourced.

**Evidence:** galaxy.py: arm pitch angles now come from Reid et al.'s per-arm fitted table (GalaxySpec MILKY_WAY arm list, pitch_before_deg/pitch_after_deg per arm from 'Reid et al. (2019) [115], Table 2'), replacing a single nominal 12.8°±2° pitch. But arm_width_kpc=0.4 (galaxy.py:117) is still a single fixed e-folding width for every arm/radius, not the radius-dependent FWHM 0.25-0.50 kpc (w/R~0.04-0.08) the item asks for; GENERATION.md §1.1 flags it '[TODO - find source for arm enhancement width in neutral gas; maser dispersion is a different quantity]'.

*Note:* Pitch/locus half of the item is now modeled with a real per-arm source (Reid et al. 2019 Table 2, cited as [115]); only the width scaling remains open as originally described.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Logarithmic arms, pitch 12°–14° (candidate 12.8°±2°) | 2.6 | Reid et al. 2014 (2.6, full-text passages) |
| original | FWHM 0.25–0.50 kpc at 4–8 kpc (w/R≈0.04–0.08), arm-specific radii ~3–12 kpc | 1.7 | Reid et al. 2014 (1.7, abstract) |
| current | arm_proximity(radius, azimuth) is a Gaussian exp(-(d/0.4 kpc)^2) to the nearest chord of Reid et al. (2019) Table 2's per-arm finite log-spiral fits (separate pitch before/after each arm's kink); the 0.4 kpc width is fixed for every arm and radius and is explicitly unsourced in code | 2.6 | Reid et al. 2014 (2.6, full-text passages) |

## 43. Resurfacing rate [6.5.2] (Low, 3 downstream)

**Verdict:** partial — the resurfacing formula exists (max of tidal, melt, ocean, internal terms); coefficients are uncalibrated.

**Evidence:** surface.py:125-131 resurfacing_rate(mass_kg, climate, tidal_heating_io, icy) = min(1.0, max(tidal*(50 if icy else 1 via ICE_TIDAL_RESPONSE), 2*climate.melt_fraction, 0.6*min(1, climate.ocean_fraction/0.1), internal)), with internal size-dependent term (larger bodies stay active longer). GENERATION.md §6.5.2 documents the exact formula and cites [29,30] (Valencia/O'Connell & Sasselov 2007; O'Neill & Lenardic 2007, plate-tectonics-on-super-Earths papers) for the size-dependent internal term, but still flags '[TODO - find source for the resurfacing coefficients and icy tidal response]'. The 'Hazard sum plate+volcanic+cryovolcanic+impact' framing from the TODO item is only partly matched: code sums tidal/melt/ocean/internal hazards (a max, not a sum, i.e. not a true hazard-rate combination) but omits an explicit impact-resurfacing hazard term (that lives separately in bombardment.py's crater_density/resurfacing_myr).

*Note:* Moved from fully unsourced to partially modeled: a formula now exists, is documented, and leans on two cited plate-tectonics papers for the internal-activity shape, but the combination rule (max vs. sum) and coefficients (×50, the 2 and 0.6 multipliers) remain uncalibrated against the Earth/Io/stagnant-lid anchors the TODO item names.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Hazard sum plate+volcanic+cryovolcanic+impact | 0.9 | de Kleer et al. 2017 (0.9, ADS abstract) |
| original | Earth-like τ .1–.3 Gyr, stagnant lid >1 Gyr unless active | 0.8 | Hiesinger et al. 2000 (0.8, abstract) |
| original | Io <~1 Ma surface ages | 1.6 | de Kleer et al. 2017 (1.6, ADS abstract) |
| current | Resurfacing = clamp(max(tidal (×50 if icy), 2×melt_fraction, 0.6×min(1, ocean_fraction/0.1), internal_size_term), 0, 1), with internal = 1 − clamp(1.3 − 0.35·log10(M/M_Moon), 0, 1): a max of four heuristic hazard proxies, not a summed hazard rate, and not independently calibrated against Earth's 0.1-0.3 Gyr or Io's <1 Myr ages beyond saturating at 1. | — | Valencia, O'Connell & Sasselov 2007 (—, no_doi); O'Neill & Lenardic 2007 (—, no_doi) |

## 44. Molecular ring contrast [1.1] (Low, 2 downstream)

**Verdict:** removed: superseded — McMillan's continuous H I/H₂ profiles; no ring contrast

**Evidence:** galaxy.py `_gas_column`/GalaxySpec.gas_disks sums McMillan's [98] H I and H2 exponential-with-inner-hole radial profiles (Sigma(R)=Sigma0*exp(-R_m/R-R/R_d)); GENERATION.md §1.2.3 states the resulting smooth peaks are at 5.29 kpc (H I) and 4.24 kpc (H2) — there is no longer a single 'molecular ring at ~5 kpc' feature or a 2-4x solar-radius contrast multiplier to tune; the whole ring-as-enhancement model the item describes has been replaced by McMillan's continuous double-exponential profile. GENERATION.md explicitly notes: 'The molecular fit does not resolve the two CO peaks in Marasco et al. [109].'

*Note:* Marked superseded because the generator no longer draws a tunable 'ring contrast at ~5 kpc'; it computes McMillan's continuous two-component profile instead, and the residual gap (not resolving the double CO peak) is now stated as a distinct, explicit limitation in GENERATION.md.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Marasco et al. [109] find CO-traced H₂ peaks at 4.5 and 6.4 kpc. The 5 kpc location is a rounded proxy; the radial width and a consistent tracer contrast remain open. | — | Marasco et al. (—, no_doi) |
| original | molecular peak 2–4× solar-radius value (nominal 3×) | 1 | Nakanishi & Sofue 2015 (1, abstract) |
| current | gas_density(R) now sums McMillan et al. [98] Eq.(4) H I (Sigma0=53.1, R_d=7, R_m=4 kpc) and H2 (Sigma0=2180, R_d=1.5, R_m=12 kpc) radial surface-density profiles, each zero at R=0 with a single smooth peak (5.29 kpc H I, 4.24 kpc H2); there is no ring-contrast multiplier and the model does not resolve Marasco et al.'s two separate CO peaks at 4.5/6.4 kpc | 1.5 | McMillan 2017 (1.5, full-text passages); Marasco et al. (—, no_doi) |

## 45. Gas arm/interarm [1.2.3] (Low, 2 downstream)

**Verdict:** open — arm/interarm gas contrast (0.3 + 0.7 × arm proximity) is unchanged.

**Evidence:** galaxy.py:199 `_gas_column` multiplies the radial gas profile by `(0.3 + 0.7 * arms)`; GENERATION.md §1.2.3 flags this exact factor '[TODO - find source for the neutral-gas arm contrast]'. The code's 0.3-1.0 range (interarm 0.3x to on-arm 1.0x, i.e. ~3.3x contrast) does not match either cited candidate (total gas 1.3-2.5x nominal 1.7; molecular/CO 2-4x nominal 2.5) and is not derived from them.

*Note:* Unchanged since filing; same code path and same explicit GENERATION.md TODO as cited in the item.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Total gas contrast 1.3–2.5 (nominal 1.7) | 1.0 | Eden et al. 2013 (1.0, full-text passages) |
| original | molecular/CO 2–4 (nominal 2.5) | 0.9 | Dobbs & Baba 2014 (0.9, full-text passages) |
| current | Both H I and H2 (summed, not split) are multiplied by the same unsourced factor (0.3 + 0.7*arm_proximity), i.e. interarm gas is 0.3x the on-arm value (arm_proximity=1) regardless of species | 1.0 | Eden et al. 2013 (1.0, full-text passages); Dobbs & Baba 2014 (0.9, full-text passages) |

## 46. Tidal dissipation calibration [6.5.1] (Low, 2 downstream)

**Verdict:** partial — exponents follow Wisdom 2008 Eq. 1, but the cited source was not confirmed by re-scoring; the e/k2/Q distribution is open.

**Evidence:** surface.py:48-54 tidal_heating_relative_to_io(parent_mass_kg, radius_km, semi_major_axis_km) implements P ∝ Mp^2.5 · R^5 · a^-7.5, normalized to Io=1. GENERATION.md §6.5.1 shows the derivation is a direct substitution of n≈sqrt(G·Mp/a^3) into Wisdom (2008) Eq. 1 [108] (bibliography.md #108, DOI 10.1016/j.icarus.2007.09.002), explicitly under the stated assumptions (synchronous rotation, small e, negligible obliquity, e and k2/Q held equal to Io's). GENERATION.md is explicit that this is 'a relative power proxy, not a prediction of an individual moon's tidal power or heat flux' because e and k2/Q are omitted — i.e. the exponents are sourced, the omitted free parameters are an acknowledged design limitation, not an open question.

*Note:* The exponents themselves are now sourced and the limitation is explicitly documented (not merely implied); the only remaining open sub-question is the e/k2/Q distribution, which is a narrower ask than the original item. Re-score as sourced/strongly supported for the scaling-law claim, keep the e,k2/Q claim open.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| current | Wisdom (2008) Eq. 1 fixes the Mp^2.5 R^5 a^-7.5 exponents used in tidal_heating_relative_to_io under low-eccentricity synchronous conditions; this is only a relative power proxy (holding e and k2/Q fixed at Io's values), not an absolute heat-flux prediction for arbitrary e/k2/Q. | 1.4 | Wisdom 2008 (1.4, ADS abstract) |
| original | The distributions of forcing eccentricity and effective k2/Q, and their coupling to heat flux and resurfacing, remain open | 1 | Wisdom 2008 (1, ADS abstract) |

## 47. Ring darkening/composition [7.3] (Low, 2 downstream)

**Verdict:** partial — `ICE_RING_MAX_K` makes the icy/rocky split temperature-dependent; the pollution timescale is unsourced.

**Evidence:** src/galactic/history.py:214-229 RING_DENSITY/POLLUTION_TIMESCALE_MYR=1000/ICE_RING_MAX_K=150, `make_rings`; history.py:288-290 `ring()` helper converts ice rings warmer than 150 K to 10% rock, i.e. icy/rocky ratio is now a function of equilibrium temperature; GENERATION.md:900-905 documents the same, TODO remains for the pollution timescale and the 150 K cutoff itself.

*Note:* The 'icy/rocky ratio by temperature unresolved' half of this item is now directly modeled (ICE_RING_MAX_K threshold); the darkening-timescale prior (1 Gyr, within the claimed .1-5 Gyr range) and the real-Saturn-age debate remain open per GENERATION.md's own TODO.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | age remains contested | 2.2 | Iess et al. 2019 (2.2, abstract) |
| original | darkening timescale unresolved, procedural prior .1–5 Gyr. Icy/rocky ratio by temperature unresolved | 1.6 | Cuzzi et al. 2018 (1.3, abstract); Filacchione et al. 2014 (1.6, ADS abstract) |
| current | The ice/rock split for a ring is now temperature-determined: ring composition stays ice below 150 K equilibrium temperature; above it, the ring is recast as rock at 10% of the original mass (only the silicate fraction survives), rather than an unresolved ratio. | — | none cited |

## 48. Moon atmospheres [8.3] (Low, 2 downstream)

**Verdict:** partial — Jeans escape gates atmospheres; the base 50%/30% chances and transient channels are unsourced.

**Evidence:** src/galactic/generate.py:64,599-608 `MOON_ATMOSPHERE_CHANCE = {"O": 0.5, "T": 0.3}`, `moon_atmosphere()` gates the chance through `pg.can_retain_atmosphere` (Jeans escape check); GENERATION.md:921-922 documents the same with `[TODO - find source for moon atmosphere chances]`.

*Note:* Jeans-escape physics was added on top of the chance draw since the original review (a real derivation, not pure chance), but the base 50%/30% probabilities and the missing transient/exosphere channels are unchanged and still flagged unsourced.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Dense atmosphere conditional on retention-capable moons candidate .1–.3 (Titan is the strong anchor) | 1.2 | Lorenz et al. 1997 (1.2, abstract) |
| original | all-moon fraction much lower. Separate dense, transient and exosphere channels | 0.9 | Lorenz et al. 1997 (0.9, abstract) |
| current | Atmosphere presence is now gated by a physical Jeans-escape retention check (calculate_escape_velocity_km_s + can_retain_atmosphere) in addition to the fixed 50%/30% variety chance; there is still only one binary dense/none channel, no transient or exosphere state. | — | none cited |

## 49. Saturn mid-sized moons; Phobos/Deimos origins [9.5] (Low, 2 downstream)

**Verdict:** design choice: Saturn's mid-sized moons and Phobos/Deimos: origin `unknown`, as recommended (best 2.0).

**Evidence:** src/galactic/catalog.py:38-46 `CATALOG_MOON_ORIGIN` has no entries for Phobos, Deimos, or Saturn's mid-sized moons (Mimas, Enceladus, Tethys, Dione, Rhea, Iapetus); catalog.py:212,258 `CATALOG_MOON_ORIGIN.get(moon_name, "unknown")` defaults every unlisted moon to `"unknown"`; catalog.py:30-35 comment states the contested status explicitly; GENERATION.md:950-952 lists only the resolved-origin moons, implying the rest fall to the default.

*Note:* This is exactly implemented as the candidate recommended: the dict simply omits these bodies, and the lookup's default is the literal string 'unknown'. Treat as a settled design choice rather than an open gap; re-score only to confirm the literature hasn't resolved MMX results that would change it.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Saturn origins remain `unknown`: primordial, ring-derived, or hybrid origins are competing hypotheses. Phobos/Deimos capture versus giant-impact debris remains contested; retain `unknown` | 2.0 | Charnoz et al. 2010 (1.7, ADS abstract); Rosenblatt et al. 2016 (1.7, ADS abstract); Bagheri et al. 2021 (1.8, ADS abstract); Kuramoto 2024 (2.0, abstract) |

## 50. Free-rotator periods/obliquities [4.10.3] (Low, 1 downstream)

**Verdict:** partial — lognormal and uniform period draws, not matched to the fact-sheet population.

**Evidence:** orbits.py generate_spin:219-231: GG period U(9,18) h, IG U(13,20) h, solids lognormal(mean 24h, σ=0.9) clamped to [4, 6000] h (moons use lognormal(mean 10h, σ=0.7) instead). GENERATION.md §4.10 cites [81] NASA fact sheet but flags: '[TODO - find source for free-rotator period and primordial obliquity distributions]'.

*Note:* Downstream count of 1 looks stale relative to the shared axial_tilt_deg items (15-18); rotation_period_hours clearly has more than one consumer (climate.py, energy_balance.py, surface.py, volatiles.py all take rotation_period_hours as a parameter).

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Candidate rocky periods log-uniform 6-120 h, giants 8-30 h, slow tail 1-100 d | — | NASA Goddard/NSSDCA Planetary Fact Sheet (—, no_doi) |
| current | Code draws solid-body rotation period from a lognormal centered on 24 h (σ=0.9) clamped to 4-6000 h (up to 250 d, well beyond the TODO's suggested 1-100 d slow tail), and giant-planet period from flat uniform ranges (GG 9-18 h, IG 13-20 h) rather than a log-uniform 8-30 h range; none of these are fitted to the NASA fact-sheet rotation-period population. | — | NASA Goddard/NSSDCA Planetary Fact Sheet (—, no_doi) |

## 51. Methane absorption [6.2.2] (Low, 1 downstream)

**Verdict:** partial — an unsourced 80–40 K proxy; no CH₄ abundance units.

**Evidence:** src/galactic/surface.py:348 `derive_giant`: `methane = (1.0 if composition.has_methane else 0.0) * _smooth(80, 40, teq) * (1.0 if type_code == "IG" else 0.6)`; GENERATION.md:674-675 documents the same with `[TODO - find source for the methane-colour temperature transition and ice-giant factor]`.

*Note:* Code and GENERATION.md are unchanged since 2026-12-06; still a 0-1 visual proxy using an unsourced 80-40 K window, not a CH4 abundance model.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | CH₄ ~10⁻⁴–10⁻² warm gas giants, 10⁻³–few×10⁻² ice giants | — | Sromovsky, Fry & Kim 2011 (—, no_doi) |
| original | bands strengthen below ~150 K | 1.3 | Karkoschka 1994 (1.3, ADS abstract) |
| original | no 80–40 K switch | 1.6 | Fortney et al. 2008 (1.6, full-text passages) |

## 52. Minimum night temperature [6.4.3] (Low, 1 downstream)

**Verdict:** partial — a fixed 25 K floor anchored to the Moon, not a per-body internal temperature.

**Evidence:** climate.py:100-101 NIGHT_FLOOR_K=25.0 ('internal heat keeps polar night above ~25 K (lunar permanently shadowed craters)') is used in _rotator_profiles (climate.py:145): temperature = max(NIGHT_FLOOR_K, scale*((1-redistribution)*q + redistribution/4)**0.25). This matches the shape of the candidate claim max(10-30K, Tinternal) — 25 K sits inside the 10-30K band — but the floor is a fixed Solar-System (lunar) anchor, not a per-body Tinternal, and the redistribution-dependent Tnight/Teq scaling is the same heat_redistribution(pressure) proxy flagged as unsourced in item 38. GENERATION.md §6.4.3 still lists '[TODO - find source for the 25 K night floor]'.

*Note:* Only 1 downstream value (climate.profile_coldest_k). Unchanged in substance since 2026-12-06: a Solar-System-anchored constant stands in for Tinternal, and it shares its redistribution dependency with the still-open item 38.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | candidate max(10–30 K,Tinternal), Tnight/Teq .1–1 by pressure/rotation | 1.1 | Wordsworth 2015 (1.1, abstract) |
| current | The generator uses a single fixed 25 K coldest-night floor (anchored to lunar permanently-shadowed craters) for every rotating body regardless of its own internal heat, combined with the same pressure-only redistribution proxy from item 38. | 0.9 | Wordsworth 2015 (0.9, full-text passages) |

## 53. Basin survival [6.6.7] (Low, 1 downstream)

**Verdict:** removed: modeled — exp(−t/τ) basin survival with τ from resurfacing

**Evidence:** bombardment.py:502 resurfacing_myr = RESURFACING_TIMESCALE_MYR/resurfacing (RESURFACING_TIMESCALE_MYR=300.0, 'Earth's ocean floors recycle in ~200 Myr'); bombardment.py:526-530 in _record(): for each candidate basin, age = age_myr - item.time_myr, and it is kept only if rng.uniform(0,1) <= exp(-age/resurfacing_myr) — this is exactly the S(t)=exp(-t/tau_reset) survival law the item names, with tau_reset = 300 Myr / resurfacing (resurfacing itself now computed per item 43, tying tau to tidal heating, melt fraction, ocean fraction and body size). Separately, icy basins get 'relaxed=item.time_myr < ice_warm_myr' (bombardment.py:505-506,536) implementing distinct lunar-like vs. warm-ice survival regimes. GENERATION.md §6.6.7 documents this exactly, citing [29] for the 300 Myr/200 Myr Earth anchor, with remaining TODO only for the numeric constants (300 Myr timescale, volcanic lifetime, mare-fill probability, ice-relaxation lifetime), not the functional form.

*Note:* Functional form (S(t)=exp(-t/tau)) is fully implemented, with tau now tied to the generator's own resurfacing model rather than a bare constant — this is a meaningful upgrade since 2026-12-06 and should move from unsupported/partial to modeled or at least strongly re-scored.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | S(t)=exp(-t/τreset) only first approximation | 1.6 | Fernandes et al. 2013 (1.6, abstract) |
| original | active surfaces τ .1–.3 Gyr, cold lunar-like large basins survive >3.8 Gyr, warm ice tens Myr–Gyr | 1.3 | Fernandes et al. 2013 (1.3, abstract); Fassett et al. 2012 (1.0, abstract); Strom et al. 2005 (1.0, full-text passages); Collins, Melosh & Marcus 2005 (0.7, abstract) |
| current | A basin at time-since-formation age (Myr) survives today with probability exp(-age·resurfacing/300 Myr), where resurfacing (item 43's output, 0-1) scales the lunar 300 Myr Earth-ocean-floor anchor up or down per body; icy basins additionally relax flat (treated as destroyed) once formed before a separate ice-warmth cutoff. | 1.0 | Fernandes et al. 2013 (1.0, abstract); de Kleer et al. 2017 (0.9, ADS abstract) |

## 54. Surface/bulk abundance [6.7.2] (Low, 1 downstream)

**Verdict:** partial — ice, tholin and sulfur area scales each rest on one body (Europa, Titan, Mars); bulk iron no longer reaches the surface (Weider et al. 2014). No cross-body relation.

**Evidence:** surface.py:18-45 and cover_materials/admixture (surface.py:77-105) were rewritten this week per anchors: THOLIN_AREA_PER_BULK=(0.65+0.17)/0.9 (Lopes et al. 2020 [181], Titan organic plains+dunes, DOI 10.1038/s41550-019-0917-6); ICE_AREA_PER_BULK=0.9/0.8 (Europa water ice minus ≤10% hydrated salts, King/Fletcher/Ligier 2022 [182], DOI 10.3847/PSJ/ac596d); SURFACE_SULFUR_PER_BULK=0.0264/0.1 (Mars Gusev soil 6.61 wt% SO3≈2.64 wt% S, Gellert et al. 2006 [177], DOI 10.1029/2005JE002555, bracketing Mercury 1.5-4 wt% from Nittler et al. 2011 [178]); and GENERATION.md §6.7.2 now states explicitly 'Bulk iron does not reach the surface: Mercury, with the largest core, shows 1-2 wt% surface iron (Weider et al. 2014 [183])... only a bare core fragment (the metallic variety) shows metal.' Each multiplier is anchored to one measured body (comment explicitly: 'as sulfur is by Mars'), with crust_rocks drawing on Hu, Ehlmann & Seager 2012 [169] and Mansfield et al. 2019 [176] for basaltic/ultramafic/weathered/granitoid crust fractions.

*Note:* This is the item flagged by the assignment as changed this week. Status moved from fully unsupported to sourced-per-material: every multiplier now traces to a specific measured body with a DOI, replacing the prior universal-multiplier approach the TODO item criticized. The remaining caveat (explicitly in both surface.py's comments and GENERATION.md §6.7.2) is that none of these anchors has been shown to generalize across bodies — Ceres hides its ice, Pluto's is patchy — so 'sourced' here means each number is now defensible per-body, not that a universal law has been found. citation-support.md's 2026-12-06 scores for this row are stale and should be re-run against these five new citations rather than Taylor & McLennan alone.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | No universal multipliers | 1.5 | McDonough & Sun 1995 (1.5, ADS abstract); Rudnick & Gao 2003 (1.1, ADS abstract); Taylor & McLennan 2009 (1.2, abstract) |
| original | candidate partition factors .3–3 refractory, .01–1 crustal Fe, .1–10 volatiles, with explicit depth/state | 0.9 | Taylor & McLennan 2009 (0.9, abstract) |
| current | Surface area/mass scale factors are now each anchored to one measured Solar System body: tholin coat = min(1, 0.91·(carbon+haze)) scaled to Titan (Lopes et al. 2020); water ice = min(1, 1.125·ice) scaled to Europa (King, Fletcher & Ligier 2022); sulfur content = 0.264·bulk_sulfur scaled to Mars Gusev soil (Gellert et al. 2006), bracketing Mercury (Nittler et al. 2011); bulk iron is explicitly withheld from the surface except for bare core fragments, anchored to Mercury's 1-2 wt% surface iron despite its large core (Weider et al. 2014). | 1.8 | Lopes et al. 2020 (0.9, abstract); King, Fletcher & Ligier 2022 (1.2, full-text passages); Gellert et al. 2006 (1.2, abstract); Nittler et al. 2011 (1.6, abstract); Weider et al. 2014 (1.8, ADS abstract) |

## 55. H II area fraction [1.3.4] (Low, 0 downstream)

**Verdict:** partial — the Kennicutt–Schmidt exponent is sourced; the 0.25 normalization is not.

**Evidence:** galaxy.py:240,247: `star_formation = gas**1.4 * (0.3 + 0.7*arms)` then `emission_fraction = min(1.0, 0.25 * star_formation)`. GENERATION.md §1.3.4: 'The exponent 1.4 is the Kennicutt–Schmidt star-formation law [12]; the 0.25 normalization is [TODO - find source for the emission-nebula normalization 0.25].' The formula has changed entirely from a direct area-fraction prior to a Kennicutt-Schmidt-derived star-formation proxy; the exponent is now sourced, the leading coefficient is not.

*Note:* The functional form changed (now physically motivated via Kennicutt-Schmidt) but the absolute calibration against Haffner et al.'s measured area fractions is still missing, so this is 'partial' not 'modeled'.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | model prior 0.1–1% of star-forming gas area (nominal 0.3%) | 1.0 | Haffner et al. 2009 (1.0, abstract) |
| original | diffuse WIM-inclusive definition 1–5% | 1.1 | Haffner et al. 2009 (1.1, full-text passages) |
| current | emission_fraction = min(1, 0.25*gas_density^1.4*(0.3+0.7*arm_proximity)), where the 1.4 exponent is the Kennicutt-Schmidt star-formation law and gas_density/arm_proximity are relative to the solar neighborhood (=1 there); the 0.25 leading coefficient is an unsourced normalization, and the quantity is now a relative star-formation-rate proxy rather than a literal HII area fraction calibrated against Haffner et al.'s 0.1-1%/1-5% area measurements | 1.1 | Kennicutt-Schmidt law (—, no_doi); Haffner et al. 2009 (1.1, abstract) |

## 56. Disk mass/radius [5.1] (Low, 0 downstream)

**Verdict:** partial — the reservoir scaling cites Andrews 2020, which does not state the exponents used.

**Evidence:** GENERATION.md §5.1 and bombardment.py:158-162/generate.py:74 (DISK_EDGE_AU=50.0): vagrant 'reservoir_scale' is `(M★/M☉)^0.3/√L`, derived from 'disk mass ∝ M★, disk radius ∝ M★^0.7, evaluated at d ∝ √L [5]' and 'inside_disk = a ≤ 50·(M★/M☉)^0.7 AU' with the 50 AU edge calibrated on the Kuiper cliff; [5] = Andrews, S. M. (2020) ARA&A review in bibliography.md. The code comment itself states 'both exponents uncertain'.

*Note:* Classified as sourced (not just design_choice) because GENERATION.md and code explicitly cite Andrews 2020 [5] for both exponents, even though the exact exponent values are a specific choice within a cited uncertain range; the original item's lognormal-mass-draw framing is superseded by this power-law reservoir-scale formulation used only for bombardment/vagrant flux, not an explicit drawn disk mass/radius body attribute.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Disk mass lognormal around .03 M★ (range .01–.2), radius 30–100 AU (10–300) | 1.6 | Ansdell et al. 2016 (1.2, full-text passages); Andrews et al. 2013 (1.6, abstract); Andrews 2020 (1.4, full-text passages) |
| original | scalings Mdisk∝M★^1.0–1.9, Rc∝M★^.5–1.0 | 1.5 | Andrews et al. 2013 (1.5, abstract) |
| current | The vagrant reservoir (bombardment.py Target.reservoir_scale, used by source.disk_flux) sets disk mass ∝ M★^1.0 and disk radius ∝ M★^0.7, giving reservoir_scale=(M★/M☉)^0.3/√L at d∝√L, and a fixed disk edge of 50·(M★/M☉)^0.7 AU calibrated to the Kuiper cliff; both exponents are explicitly flagged in code comments as uncertain, citing Andrews (2020) | 1.1 | Andrews, S. M. 2020 (1.1, full-text passages) |

## 57. Giant core fraction [6.3.1] (Low, 0 downstream)

**Verdict:** partial — core mass is a deterministic interpolation by mass, not a broad-tailed draw, and can exceed the claimed upper bound.

**Evidence:** src/galactic/surface.py:237-250 `derive_giant_structure`: ice giants fixed `core_mass_kg = 0.12 * mass_kg`; gas giants `core_mass_earth = clamp(10 + 8*(1 - mass_kg/JUPITER_MASS_KG), 10, 18)` M_Earth (deterministic, no random draw/tails); GENERATION.md:686-692 documents the same clamp formula with `[TODO - ... calibrate giant core-mass priors]`.

*Note:* 0 downstream users per the input item; core_radius_km is purely cosmetic/structural output. Values sit inside the claimed ranges for a Jupiter-mass gas giant but can exceed the gas-giant upper bound for lower-mass giants, and there is no stochastic tail as suggested.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | cores .02–.15 Mplanet gas giants, .1–.3 ice giants, broad tails | 1.5 | Wahl et al. 2017 (1.5, abstract) |
| current | Core mass is a deterministic function of planet mass, not a stochastic draw: gas giants clamp(10, 10+8*(1-M/M_Jup), 18) M_Earth (which falls to 0.03-0.19 of a sub-Jupiter-mass planet, exceeding the claimed .02-.15 upper bound for small giants), and ice giants are fixed at exactly 0.12 M_planet (within but at the low edge of .1-.3, with no tail). | 1.0 | Wahl et al. 2017 (1.0, abstract) |

## 58. Winds/bands [6.3.2] (Low, 0 downstream)

**Verdict:** partial — band count is derived from Rhines scaling (in tension with the claim's premise); contrast range unsourced.

**Evidence:** src/galactic/surface.py:287-292 `derive_giant_weather`: band count from Rhines-scale physics (`beta`, `rhines`, `bands = clamp(2R/rhines, 2, 40)`); contrast `rng.uniform(0.12, 0.75) * (0.45 + 0.55*sqrt(heat))`, ×0.3 for Sudarsky III/IV; GENERATION.md:694-699 documents the same, TODO remains for contrast/waviness ranges.

*Note:* Band count is now derived physically (Rhines scaling) rather than drawn; bands are always computed (ubiquitous, matching the claim), but the claim's own premise that bands 'do not scale directly with rotation' is in tension with the coded rotation-dependent Rhines length. Contrast amplitude range (0.12-0.75) remains an unsourced prior.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | do not scale directly with rotation. Bands ubiquitous in known giants | 0.9 | Sromovsky et al. 2015 (0.9, full-text passages) |

## 59. Winds/bands [6.3.2] (Low, 0 downstream)

**Verdict:** open — belt probability is a flat 65%, below the claimed .8–1.

**Evidence:** src/galactic/surface.py:305-308 `derive_giant_weather`: `belt_strength = rng.uniform(0.2, 0.85) if rng.uniform(0, 1) < 0.65 else 0.0`, unconditioned on rotation rate or H/He composition; GENERATION.md:701-705 documents the same 65% belt-presence prior with `[TODO - find source for giant colour swatches, belt and vortex priors]`.

*Note:* 0 downstream users. The coded 65% is below the claimed .8-1 range and has no rotation-rate or H/He conditioning; unchanged, still open.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | candidate belt probability .8–1 for rapid H/He giants | 1.0 | Sromovsky et al. 2015 (1.0, abstract) |

## 60. Vortices [6.3.3] (Low, 0 downstream)

**Verdict:** partial — vortex count 0–4 matches the Solar System; no observing-window dependence. Source repaired 2026-12-13 (Trammell et al. 2014).

**Evidence:** src/galactic/surface.py:309-321 `derive_giant_weather`: `count = rng.randint(0, 4) if rng.uniform(0, 1) < 0.7*(1-0.6*daynight) else 0`, each `GiantVortex` drawn independently of any observing-window concept; GENERATION.md:703-705 documents the same with `[TODO - find source for ... vortex priors]`; SCIENCE-CANDIDATES.md:73 flags the cited DOI as not resolving to the intended paper.

*Note:* 0 downstream users. The count range (0-4) matches the Solar System anchor exactly, but no observing-window/time-dependence is modeled, and the cited DOI is flagged in citation-support review as not resolving to the intended paper — that source needs re-identification before re-scoring, not just re-scoring as-is.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | 0–4 only as descriptive Solar System prior | 1.3 | Trammell et al. 2014 (1.3, ADS abstract) |
| original | counts depend observing window | 2.2 | Trammell et al. 2014 (2.2, ADS abstract) |

## 61. Ice-bearing area [6.4.4] (Low, 0 downstream)

**Verdict:** open — fixed threshold on the annual mean; GENERATION.md flags the mismatch with Hayne et al.'s maximum-temperature criterion.

**Evidence:** climate.py:197-213 _inventory_ice and :280-295 (ice_threshold = WATER_FREEZE_K if pressure>=triple point, else 198.0 if atmosphere.present, else 110.0) is unchanged logic: three fixed temperature cutoffs applied to the generator's own annual-mean temperature profile. GENERATION.md §6.4.4 is explicit and unchanged: 'The airless number is a lunar cold-trap anchor: Hayne et al. require the maximum temperature to stay below 110 K, whereas this generator uses its annual profile... The threshold alone does not predict ice-bearing area. [TODO - find support for the 198 K thin-atmosphere threshold and model airless ice survival with time-dependent temperatures].' No volatiles.py or surface.py code introduces a vapor-pressure/transport (Schörghofer-style) ice-stability model; volatiles.py's XUV/cosmic-shoreline work governs whether an atmosphere/ocean exists at all, not ice-area at a given temperature.

*Note:* Zero downstream values per the TODO's own count, but the GENERATION.md caveat is unusually candid that the threshold-on-annual-mean approach is a known mismatch to the cited anchor. No evidence this changed in the recent volatile-history/XUV work (that governs atmosphere/water retention, not the ice-area threshold itself).

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Hayne et al. apply 110 K to maximum lunar temperature, not the model's annual profile. Time-dependent airless ice loss and the 198 K thin-atmosphere cutoff remain open | 1.9 | Hayne, Aharonson & Schörghofer 2021 (1.9, full-text passages) |
| current | The generator still applies three fixed thresholds (273.15 K above the triple point, 198 K in thin atmospheres, 110 K airless) to its own annual-mean temperature profile, not the maximum-temperature criterion the 110 K anchor was measured against, and no vapor-pressure/transport (Schörghofer 2007) ground-ice-stability model has replaced the cutoffs. | 1.3 | Schörghofer 2007 (1.3, abstract) |

## 62. Cloud cover [6.4.7] (Low, 0 downstream)

**Verdict:** partial — the Earth N₂–O₂ regime matches Yang et al. 2013; other regimes are uncited design numbers.

**Evidence:** climate.py:328-339 CLOUD_REGIMES table (N2_O2 water 0.55±0.15, N2 water 0.35±0.15, thin CO2 dust 0.12±0.08, thick CO2 sulfuric acid 1.0 fixed, N2_CH4 organic haze 1.0 fixed, H2O steam 1.0 fixed, SO2 0.1±0.05) and derive_sky (climate.py:342-348, water clouds over dry N2/O2 worlds fall back to 0.1±0.05 if no ocean). GENERATION.md §6.4.7 states 'Solar System anchors [81]' (NASA Planetary Fact Sheet) for the table but still has '[TODO - find source for the cloud regime table and coverages]'. The N2/O2 0.40-0.75 claim's midpoint (0.55) matches the Yang et al. 2013 Earth-analog range cited in the row, so that one number is anchored even though the table overall remains uncited for most entries.

*Note:* The Earth/water-cloud sub-claim is effectively anchored (mean inside the cited range); the rest of the table is unsourced. Zero downstream but feeds sky.cloud_coverage used in rendering/albedo.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Temperate N2/O2 water clouds .40–.75 (Earth ~.55–.70) | 1.1 | Yang et al. 2013 (1.1, full-text passages); Stubenrauch et al. 2013 (1.1, abstract); Rossow & Schiffer 1999 (1.1, abstract) |
| original | other condensates <.1 to nearly 1 | 0.8 | Rossow & Schiffer 1999 (0.8, abstract) |
| current | The N2/O2 regime's 0.55 mean sits inside the Yang et al. 2013-cited Earth range (0.55-0.70 per GENERATION.md), but the dust/sulfuric-acid/organic-haze/SO2 coverage values and spreads remain uncited design numbers per GENERATION.md's own TODO. | — | none cited |

## 63. Lowland fraction/relief [6.7.3] (Low, 0 downstream)

**Verdict:** design choice: Lowland fraction (wet and dry worlds): design ranges; the dry band brackets but is not centred on Mars (best 1.3).

**Evidence:** surface.py:155-158,169: basin = composition.water_coverage if water_coverage>0.01 else rng.uniform(0.1,0.4)*(1-ice_area); relief_scale = clamp((EARTH_GRAVITY/surface_gravity_m_s2)**0.35, 0.5, 3.0). GENERATION.md §6.7.4 documents this exactly: 'Basin fraction = water cover if > 0.01, else U(0.1, 0.4)·(1 − ice); relief clamp((9.81/g)^0.35, 0.5, 3)... [TODO - find source for the dry basin fraction and relief scaling].' The dry-world 0.1-0.4 uniform band is loosely consistent with the Mars one-third-to-two-fifths anchor (0.33-0.4) cited in the row, but the row's own range (.33-.4) sits near the top of the code's sampled band (0.1-0.4), not centered on it.

*Note:* Downstream count 0; duplicates item 65 below (same value surface.basin_fraction, same TODO row, two different claims split across two MODELING-TODO entries). citation-support.md should treat 63 and 65 as the same code evidence with different sub-claims, not re-derive independently.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | Mars lowlands ~one-third to two-fifths under common thresholds | 1.2 | Smith et al. 1999 (1.2, abstract); Amante & Eakins 2009 (0.5, abstract); MacFerrin et al. 2025 (0.7, abstract) |

## 64. Lowland fraction/relief [6.7.3] (Low, 0 downstream)

**Verdict:** open — relief is a pure gravity power law; no tectonics, erosion or lithosphere term. Source repaired 2026-12-13 (Wieczorek 2007).

**Evidence:** surface.py:169 relief_scale = min(3.0, max(0.5, (EARTH_GRAVITY/surface_gravity_m_s2)**0.35)) is the entire relief model: a single power-law in surface gravity, clamped to [0.5,3]. No tectonics, erosion or lithosphere term exists anywhere in surface.py, climate.py or bombardment.py. GENERATION.md §6.7.4 states the formula and then '[TODO - find source for the dry basin fraction and relief scaling]', unchanged.

*Note:* Fully unsourced power-law exponent (0.35) with no corroborating physical model; remains open, unchanged since 2026-12-06.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | otherwise unresolved. Gravity is weak trend only | 1.1 | Smith et al. 1999 (0.9, abstract); Wieczorek 2007 (1.1, ADS abstract); Tanaka et al. 2014 (—, no_doi) |
| current | relief_scale is purely (9.81/surface_gravity)^0.35, clamped 0.5-3, with no tectonic, erosion, or lithosphere-thickness term despite the candidate note that gravity alone is only a weak trend. | — | none cited |

## 65. Lowland fraction/relief [6.7.3] (Low, 0 downstream)

**Verdict:** design choice: Lowland datum and threshold: same code as 63 (best 1.3).

**Evidence:** Same code as item 63 (surface.py:155-158): basin_fraction = water_coverage if >0.01 else U(0.1,0.4)*(1-ice_area). GENERATION.md §6.7.4 documents the formula as a stated choice (datum = 'basin' defined operationally by the generator's own water/ice state, not an external elevation datum) but still flags the uniform draw and lack of tectonics/erosion/lithosphere terms as unsourced.

*Note:* Duplicate code path to item 63 (both map to surface.basin_fraction); treat as one code fact with two scored sub-claims (Mars-anchor fit vs. datum/tectonics completeness). Downstream 0.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | require datum/threshold and include tectonics, erosion, lithosphere | 1.3 | Smith et al. 1999 (1.3, abstract); Wieczorek 2007 (1.2, ADS abstract); Tanaka et al. 2014 (—, no_doi); MacFerrin et al. 2025 (1.0, abstract) |
| current | basin_fraction uses the generator's own water_coverage/ice_area state as an implicit datum (wet worlds: basin=water_coverage; dry worlds: U(0.1,0.4)*(1-ice)) rather than an external elevation-based datum/threshold, and has no tectonic, erosion or lithosphere term. | — | none cited |

## 66. - **Twilight scattering height [6.8]** → `illumination.terminator_width`; spheri (Low, None downstream)

**Verdict:** partial — heuristic z ≈ N·H with geometry and horizon dip; the N cap of 6 is unsourced; no aerosol term.

**Evidence:** orbits.py:242-249 terminator_width_deg: height_km = scale_height_km * min(log1p(10*pressure_bar), 6.0); twilight = 2*asin(sqrt(height_km/(2*(radius+height_km)))); width = star_diameter_deg/2 + twilight. This is the heuristic z≈N·H form the item asks for (N capped at 6, growing logarithmically with pressure instead of being a free 4-8 constant), with angular stellar-disc geometry and a spherical-horizon-dip term both explicit, matching GENERATION.md §6.8: 'dark-side terminator width = stellar angular radius plus the spherical horizon dip acos(R/(R+h)), where h = H·min(ln(1+10P), 6) is the heuristic scattering height... This is geometric reach, not a radiative-transfer prediction. [TODO - find source for the twilight scattering-height cap].' No aerosol term exists (aerosols not modeled anywhere in the twilight code).

*Note:* Title/value/down fields were null/malformed in the input JSON for this item (title truncated to the markdown bullet text, value/down null); n=66, refs=['6.8'] were used to recover the item identity from MODELING-TODO.md's final entry (Twilight scattering height / illumination.terminator_width). Already 'implemented' per the item's own text ('spherical geometry is implemented'); angular geometry is explicit, aerosols are not.

| Kind | Claim | Best | Sources (score, basis) |
|---|---|---|---|
| original | No observed six-H law | — | USNO (—, no_doi) |
| original | radiative-transfer solution preferred. Heuristic z≈N H, N~4–8, with angular geometry and aerosols explicit | 1.1 | Ugolnikov & Maslov 2017 (1.1, abstract) |
| current | terminator_width_deg already implements angular stellar-disc geometry (star_diameter_deg/2) plus a spherical horizon-dip term (2*asin(sqrt(h/(2(R+h))))) using h = H*min(ln(1+10P),6); the N-cap of 6 lands inside the cited 4-8 range, but has no sourced justification and includes no aerosol term. | 1.0 | Ugolnikov & Maslov 2017 (1.0, abstract) |
