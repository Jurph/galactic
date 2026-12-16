# Whole-body satellite capture audit

**Hold the atlas rebuild.** Keep the satellite inventory uncapped. The tail is not supported by the capture evidence, and the documented Neptune anchor does not reproduce a Triton-mass event rate near one. Correct the capture model; do not restore the count cap, widen the modeled small-body population, or change the dominant-ring policy to compensate.

## What the code predicts

[`history.roll_events`](../../src/galactic/history.py) turns Hill-sphere passes into captures using `1.86e-9 · (2.4 km/s / v∞)²`, independent of binary fraction, binary separation, mass ratio, or encounter periapsis. The whole-capture mass range starts at `6e19 kg` and ends at `3e22 kg` for giants. [`bombardment.sources` and `_passes`](../../src/galactic/bombardment.py) supply a lunar-crater-normalized flux for this calculation. The source called `native` is **early circumstellar planetesimals**, not the planet's regular moons or its present-day belts. [`generate.vagrant_target`](../../src/galactic/generate.py) turns off disk-born flux at `50 · (M★/M☉)^0.7 AU`.

In the native stream, holding planet mass, eccentricity, and host fixed gives approximately `a^2.5` inside the disk: Hill cross section contributes `a²`, the velocity weighting contributes `a`, and the flux profile contributes `a^−0.5`. Focusing at the Hill radius is approximately constant in that comparison. For a Jupiter-mass planet around Sol, changing only orbital distance from 5.2 to 30 AU boosts the predicted mean from 0.057 to 4.59. Moving it from 49 to 51 AU drops the mean from 15.66 to 0.009 at the prescribed disk edge. The cliff and steep interior slope are model consequences, not measured satellite statistics.

| Solar benchmark | All accepted captures | Radius ≥200 km (proxy) | At least Triton's mass |
|---|---:|---:|---:|
| Jupiter | 0.057 | 0.053 | 0.00013 |
| Saturn | 0.108 | 0.100 | 0.00025 |
| Uranus | 0.172 | 0.159 | 0.00040 |
| Neptune | 0.635 | 0.585 | 0.00147 |

These are expected **capture events before satellite evolution**, not surviving moon counts. The baseline at Neptune does not have a mean of one at Triton's mass (`2.14e22 kg`). Retuning the same coefficient to that target would scale all rates by roughly 680; it would also multiply the already-large tail. One known Triton is evidence for a viable channel, not a measurement of its mean rate across Neptune analogues.

## Atlas-template stress check

| Sample | Gas giants | Expected ≥10 captures | Largest expected count |
|---|---:|---:|---:|
| 768 randomly selected saved systems | 41 | 3 | 69.84 |
| 61 systems selected for previously capped parents or a stale saved model | 73 | 36 | 161.81 |

The stress sample overlaps the random sample and is not a prevalence estimate. Both use the old atlas's saved architecture, not newly generated planet systems. The top parent was `GX 824-2+0-107 e`: 161.81 expected events, of which 157.98 come from early disk planetesimals, 2.96 from the local belt, and 0.88 from comets. Among the 36 stress parents above 10, the median early-disk share was 99.98%. The most extreme parent still yields 149.24 events at the 200 km radius proxy and 31.43 at 500 km. In 512 actual `roll_events` trials, that parent averaged 162.57 captures (131–204); Neptune averaged 0.643. The analytic integration and event sampler agree.

Replacing `v∞^-2` with `v∞^-1` while re-normalizing the same all-mass Neptune mean lowers the stress maximum to 131.07; no velocity weighting still gives 107.60. These are sensitivity probes, not proposed capture laws. Removing the early disk would kill most of the tail but would also eliminate the source for nearly all the current Neptune rate. Tightening a size cutoff or changing the late belt supply is not a repair.

## What the primary evidence supports

- [Agnor & Hamilton 2006](https://doi.org/10.1038/nature04792) show that a binary exchange can capture Triton. [Vokrouhlický, Nesvorný & Levison 2008](https://doi.org/10.1088/0004-6256/136/4/1463) find that a dynamically cold early disk can help Triton exchange, that outcomes depend on the actual binary and encounter, and that their post-instability exchange simulations do not reproduce the small irregular population. Neither supplies a universal probability per Hill-sphere passage.
- [Nesvorný, Vokrouhlický & Deienno 2014](https://arxiv.org/html/1401.0253v1) capture irregular moons during close planet–planet encounters. Their Jupiter efficiency, `1.3–3.6e-8`, is **per particle in the original transplanetary disk** for their instability histories, not per pass through a Hill sphere. They predict roughly one captured irregular above 40 km radius at Jupiter, and document loss of some early captures in subsequent encounters.
- [JPL's satellite physical parameters](https://ssd.jpl.nasa.gov/sats/phys_par/sep.html) list mean radii of roughly 85 km for Himalia, 107 km for Phoebe, 170 km for Nereid, and 1,353 km for Triton. [Sheppard et al. 2024](https://arxiv.org/html/2410.00108v1) report near-completeness around Uranus and Neptune down to roughly 8 and 14 km **diameter**, respectively, subject to their assumed albedo. Their orbital families support breakup of some larger parents into several small bodies. Counting every known irregular as a separate large capture is the wrong target. These observations calibrate Solar analogues, not a hard upper limit for all exoplanets.
- [Shen & Tremaine 2008](https://doi.org/10.1088/0004-6256/136/6/2453) find stability depends on inclination, eccentricity, and planetary architecture. The implementation draws non-disruptive captures inside `0.4 r_H` and discards only those at or outside the same boundary at the end, so its final cutoff does not normally thin that population. This is separate from loss during recorded events.

## Before rebuilding

1. Split large binary-exchange events from capture during planetary encounters. Make each channel conditional on a compatible formation history and reservoir. Use probabilities with explicit denominators (eligible binary, original disk body, or specified encounter), not a shared multiplier inferred from Triton.
2. Calibrate with size-binned surviving populations and upper limits at multiple Solar hosts. Keep captures distinct from fragments; the current run need not materialize small fragments. Treat the abundance of exoplanetary massive captures as uncertain rather than fitting the model to make Sol typical.
3. Check survival separately, then rerun the same large-giant / disk-edge stress cases and test newly drawn systems before the rebuild. Report the count and size tail and maximum event workload before materializing moons. Do not hide an inflated event rate with a numerical count cap.

### Reproducing the rate calculation

Use the atlas read-only, with cached model version `88b88cbde9cf69e3`. The random sample uses `Random(718501).sample(sorted(cached_codes), 768)`; stress selection includes any saved parent with at least 10 moons and both saved systems with stale model metadata. Reconstruct each giant's target from its saved star, body mass, radius, semimajor axis, eccentricity, system age and density, with `BeltSupply.of` over the saved belt bodies. For each `bombardment.sources(target)` stream, sum `_passes` weighted by the stream's composition fractions and capture efficiency. For each composition, convert both physical mass limits to diameter using that composition's reservoir density; for a radius threshold, raise the lower mass to the greater of `6e19 kg` and the mass at that radius. Thus the radius column is an input-density proxy, not measured or rendered radius. Changing the velocity exponent reanchors the coefficient to the fiducial Neptune's all-mass mean. Monte Carlo checks used `SeededRandom(87, 'capture integration')` with 512 successive histories per target.

The audit did not change any capture parameter, regenerate planets, or write to the atlas. The rocky partial-capture branch was not audited quantitatively.

## Follow-up: binary-exchange eligibility

The follow-up changes the whole-body channel, not the count cap or the rocky partial-capture
channel. It samples a non-colliding binary breakup annulus, draws a flux-weighted approach
speed, and checks the periapsis and apoapsis after exchanging energy with the binary companion.
The old opportunity scale is still an uncalibrated prior; this is not a fit to Solar capture rates.

On the same saved templates, the new sampler produced 2 captures in 10,496 histories for 41 random
gas giants, and 27 in 22,528 histories for 73 stress-sample gas giants. No history produced more than
one capture. The former worst parent, `GX 824-2+0-107 e`, produced 17 captures in 4,096 histories
(0.00415 per history, versus 161.81 expected before the change). All sampled captures cleared the
planet and fit inside the adopted outer stability radius. None of the four Solar controls captured
in 4,096 histories each. **The runaway is gone from this sample, but the Solar controls show why
this is not yet a calibrated population model.** The atlas remains unchanged.

## Solar calibration check: reject a single rate multiplier

At the `6e19 kg` modeled capture floor, the [JPL mass measurements](https://ssd.jpl.nasa.gov/sats/phys_par/sep.html)
give one secure captured moon among the four Solar giants: Triton (`2.14e22 kg`). The known
irregular populations are not all above that floor: Himalia and Phoebe are about `2.3e18 kg` and
`8.3e18 kg`; [Sycorax's measured diameter is about 165 km](https://doi.org/10.3847/1538-3881/aa8365).
Nereid's mass is not determined by the JPL table, and its origin is also uncertain
([alternative in-situ origin](https://doi.org/10.1126/sciadv.aeb1429)). Treat these as observed
floors, not evidence that the true count equals the floor. Keep the native/regular benchmarks
separate: Jupiter has four securely above the mass floor, Saturn six (excluding Mimas), and
Uranus five. Do not fit their counts by creating captures.

We estimated rare-event means by fixing the **number of draws used to estimate acceptance** at
4,096 per source and composition, using the production geometry, speed, and impulse sampler
and weighting each acceptance fraction by its original Poisson mean. We also separately sampled
the `2.14e22–3e22 kg` bin to resolve the Triton-sized tail. Values below count events before
subsequent losses and apply the same fiducial Solar inputs used above.

| Control | Baseline mean, ≥`6e19 kg` | Baseline mean, ≥Triton's mass |
|---|---:|---:|
| Jupiter | `5.72e-7` | `5.80e-8` |
| Saturn | `1.35e-6` | `3.06e-8` |
| Uranus | `4.68e-7` | `4.23e-9` |
| Neptune | `1.27e-6` | `8.81e-9` |
| Former worst wide giant (`GX 824-2+0-107 e`) | `5.07e-3` | `4.95e-5` |

Two point fits expose the problem; they are not defensible production settings:

1. Set the sum of the four Solar means to one capture at any modeled mass. This needs a
   multiplier of about `2.73e5` and predicts **1,385** captures for the wide stress giant.
   Its direct production-sampler check averaged **1,382** across 24 histories (range 1,322–1,481).
   The fit still predicts only `0.0024` Triton-mass captures at Neptune.
2. Set Neptune's Triton-mass mean to one. This needs about `1.13e8` times the current scale
   and predicts **575,000** captures for the same stress giant. The Neptune-bin check averaged
   **0.980** over 1,024 histories. Extrapolating the fitted wide-giant mean does not require
   materializing those moons: normalization increases candidate counts linearly without
   changing acceptance. The wide-giant number is a model rejection diagnostic, not a forecast.

Under the shared-rate Poisson model, even conditional on exactly one Solar capture above the
floor, only about 0.24% fall in Neptune's Triton-sized bin. The problem is the relative
host/size rates, not merely the normalization. One Triton does not establish that every
Neptune analogue should have one. Keep the conservative rate unchanged pending a distinct
early cold-binary channel and a separate irregular-capture population.

### Extrasolar lower bounds

- The bundled catalog includes Kepler-1625 b and Kepler-1708 b. Their proposed moons remain
  disputed ([Heller & Hippke](https://doi.org/10.1038/s41550-023-02148-w);
  [Kipping et al. reply](https://doi.org/10.1038/s41550-025-02547-1)). Do not enforce either as a
  catalog floor.
- The catalog also includes Kepler-167 e. Its [JWST search](https://arxiv.org/html/2511.15317)
  found no robust moon detection and reported strongly orbit- and size-dependent sensitivity:
  83% for the tested Ganymede analogues and 53% for Callisto analogues, with no sensitivity
  to Io or Europa analogues. This is not a zero-moon measurement.
- The [recent JWST STORM 58 report](https://doi.org/10.3847/2041-8213/aec1da) describes three
  candidates, with dust clumps still possible and the very young giant not necessarily
  bound to a star. It is neither a confirmed catalog floor nor a measurement of captures.

No nonzero confirmed extrasolar moon count was established by these sources. Preserve a
verified catalog minimum when one exists; for population validation, compare what a survey
would detect after applying its sensitivity rather than interpreting unobserved moons as absent.
The calibration probe changed no production parameter and did not rebuild the atlas.

## Follow-up: separate primordial exchanges from ordinary irregulars

The ordinary channel retains its conservative encounter model below `10²² kg`. The massive
channel is a cold primordial binary episode for ice giants beyond the snow line and within the
modeled disk. Its prior is one entry to the breakup annulus on average over the first 100 Myr,
not one capture. It is independent of the background Hill-pass flux. It uses the same physical
orbit acceptance calculation with a colder speed distribution. The ice-giant restriction,
exposure and speed parameters are modeling assumptions, not empirical fits; the model does not
reconstruct giant-planet migration or distinguish Uranus's and Neptune's early disk access.
Massive disruption can remove native moons but does not automatically erase prior irregulars.

In 4,096 complete `roll_events` → `plan_satellites` histories per Solar template:

| Template | Ordinary captures | Histories with a surviving ≥10²² kg capture | Histories with a surviving ≥Triton-mass capture |
|---|---:|---:|---:|
| Jupiter | 0 | 0 | 0 |
| Saturn | 0 | 0 | 0 |
| Uranus | 0 | 1,493 (36.5%) | 96 (2.34%) |
| Neptune | 0 | 1,548 (37.8%) | 92 (2.25%) |

For the former worst gas giant (`GX 824-2+0-107 e`), 4,096 histories produced 18 ordinary captures
and no massive ones, with at most one in a history. The same random 768-system sample yielded 132
histories with surviving massive captures in 34,416 draws of saved ice-giant templates; no
history in that sample had more than two whole captures. The oversampled former stress parent
should not be used to estimate the occurrence rate across all gas giants.

This makes a surviving Triton possible without turning up the gas-giant tail. It is not a fit to
the Solar census: Uranus and Neptune still have nearly identical Triton-mass chances, and the
ordinary channel produced no captures for the four Solar controls in these trials. Keep the
size floor, moon-count policy, and dominant-ring policy unchanged. No atlas rebuild was run.

## Supply and speed sensitivity: a common supply does not fit Sol

Calibration target: exactly one surviving capture at or above `2.14e22 kg` at Neptune and no
additional surviving captures at or above `10²² kg` at Uranus or Neptune. This is a comparison
to the secure massive inventory, not a claim that the census is complete or that a real
Neptune analogue must have one. The two gas giants do not use this channel. For a threshold
sensitivity check, also count a Neptune survivor at `0.8 ×` Triton's mass.

For each shared speed fraction `0.01, 0.025, 0.05, 0.075, 0.10, 0.15, 0.20, 0.30, 0.45`,
force 32,768 binary approaches per Solar ice giant through the production exchange sampler
(`SeededRandom(91821, 'sensitivity/acceptance')` for Uranus, `91823` for Neptune). This estimates
acceptance per attempt, without spending trials on zero-attempt histories. For shared mean
supply `s`, Poisson thinning gives the pre-evolution exact-match probability
`s × p_N(Triton) × exp(−s × [p_N(massive) + p_U(massive)])`. Its maximum occurs at the
reciprocal of the combined massive acceptance. Verify representative settings through full
`roll_events` and `plan_satellites`, with independent named streams seeded at `3894`.

| Full-history setting | Mean close approaches per ice giant | Histories | Neptune has ≥1 surviving Triton-mass capture | Solar pattern |
|---|---:|---:|---:|---:|
| Existing cold reference (`0.05 v_orb`) | 1.00 | 4,096 | 89 (2.17%) | 32 (0.78%) |
| Best point in the full speed sweep (`0.45 v_orb`) | 2.54 | 8,192 | 281 (3.43%) | 111 (1.35%) |
| Fit one expected Triton-mass capture across both ice giants (`0.05 v_orb`) | 21.62 | 2,048 | 802 (39.2%) | 0 |
| Target a 90% Neptune chance (`0.05 v_orb`) | 94.43 | 512 | 466 (91.0%) | 0 |

At the cold reference speed approximately 47% of approaches produce a Neptune massive capture,
but only 2.44% produce a Triton-mass one. The 90% setting leaves about **44 massive survivors per
ice giant**, not one Triton and an otherwise sparse inventory. The best exact-pattern setting
uses a speed characteristic of the warm background model, not the proposed cold disk. Within
`0.01–0.10 v_orb`, the best pre-evolution exact-match probability stays below 1%. Relaxing the
mass threshold to 80% of Triton gives 267/8,192 exact-pattern histories (3.26%) at the best
full-sweep setting. Even completely removing Uranus's supply, the best pre-evolution
Neptune-only exact pattern would be about 2.3%; the accepted mass distribution itself is a
problem, not just the shared supply.

Jupiter, Saturn, and the former wide stress giant produced identical seeded capture histories
under the reference settings and the `100`-approach, `0.45 v_orb` stress setting. Reaching
Solar-like inventories more often would require better constraints on the **mass distribution
of eligible binaries** and changes in **Uranus and Neptune's access to that population** during
formation. No production setting changed and no atlas rebuild ran.

## Kuiper Belt fraction and a migration-derived encounter prior

The cold-binary channel no longer starts with one breakup-annulus approach per ice giant.
The HST [Solar System Origins Legacy Survey](https://doi.org/10.3847/PSJ/ad3f19) found
**42 binary systems among 198 targets**. Use that detected system fraction as a proxy, not as
a measured binary fraction for primordial dwarf-planet-mass systems. Normalize the supply with
[Vokrouhlický et al. 2008](https://doi.org/10.1088/0004-6256/136/4/1463), Table 1 and §2.3.
Their run 1 begins its 100 Myr post-crossing window with 3,583 simulated disk objects and logs
615,985 Neptune Hill-sphere entries. These are **172 repeatable passes per starting object**,
not 172 unique objects, close exchanges, or an observed cold-phase rate.

The study's 12.4 Earth-mass reference disk, 50 km break and diameter slopes of 4.5 and 2.8
put about **16.4 systems** in the `4e22–1.2e23 kg` total-system mass band, before applying the
binary fraction. The simulated exchanges use a 3:1 companion, so counting only one member's
mass in the inventory would overestimate the supply. Applying the binary fraction gives
**3.49 binary systems** on average. About **600 Hill entries** follow from the simulated entry
rate; roughly **372** remain after the code's composition-dependent diameter limits.

The cold Neptune control gets **0.219 expected non-colliding breakup-annulus passes per episode**
after applying the velocity-weighted cross-section ratio. Substituting the lowest and highest
Table 1 entry rates at fixed disk mass gives **0.189–0.277**. Substituting the larger low-inclination
Hubble fraction of [17/58](https://arxiv.org/abs/0711.1545v2) gives **0.303**. Using the modeled
post-crossing speed scale instead of the cold speed gives **0.0087**, with all other parameters
unchanged. Neither range is a confidence interval or a census of early Solar System encounters.

| Solar control | Expected breakup-annulus passes | Massive captures in 4,096 histories | Histories with a surviving Triton-mass moon |
|---|---:|---:|---:|
| Jupiter | — | 0 | 0 |
| Saturn | — | 0 | 0 |
| Uranus | 0.347 | 610 | 33 |
| Neptune | 0.219 | 423 | 33 |

The current shared reference does **not** model the individual giants' migration or predict
that Neptune had more cold-disk exposure than Uranus. Its fixed Hill-entry normalization can
also imply many close passes around a tight-Hill-sphere planet (`GX 829-1+4-67 g` reached a
mean of 26 in the template scan). Geometry and the energy/retention filter still limited
the random sample to at most four captures in a history. The former outlier gas giant
`GX 824-2+0-107 e` retained the same 18 ordinary captures in 4,096 histories (maximum one).
The replacement improves the accounting, not the observational calibration. No atlas rebuild.
