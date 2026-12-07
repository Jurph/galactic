# Probabilistic mass–radius sources and composition classification

## Recommendation

- **Default radius → mass draw:** use the 2024 PlanetS relations of Parc et al. for the observed small/intermediate/giant regimes, sampling coefficient uncertainty and an empirical residual distribution; they update the catalog and explicitly separate rocky, volatile-rich, and giant populations.
- **Rocky/volatile boundary:** use the temperature-dependent 20%-water composition line (650 K reference) rather than a hard radius-only cutoff; for generator classes, retain a probabilistic boundary band.
- **M dwarfs:** use MRExo's M-dwarf conditional distribution when host `T_eff < 4000 K`, but widen uncertainty because the 2019 calibration had only 24 planets and seven were TRAPPIST-1 planets.
- **Fallback outside PlanetS coverage:** Forecaster for broad mass range (dwarf planets through late-type stars); use its posterior draw, not its class labels as physical composition labels.
- **Do not use one global power law:** Wolfgang's 2016 fit is useful as a historical sub-Neptune baseline, while Ning's nonparametric model is preferable when a sufficiently large, regime-matched training set is available.
- **Classification:** classify from the joint draw `(R,M,host T_eff, incident flux)`: SI/TE = rocky; SE = volatile-rich sub-Neptune/gas-dwarf ambiguity; IG = intermediate/ice-giant-like; GG = H/He giant. Keep composition probabilities, not deterministic labels.
- **Intrinsic rocky scatter:** no cited observation identifies a universal fixed-CMF radius scatter. Treat CMF, water fraction, atmosphere and temperature as latent variables; do not hard-code the prior 2–5% as measured.

## Sources

| Citation | DOI | Year | Sample & coverage | What it gives the generator | Machine-readable data / code | Supersedes / tensions |
|---|---|---:|---|---|---|---|
| Chen & Kipping, “Probabilistic Forecasting of the Masses and Radii of Other Worlds” | [10.3847/1538-4357/834/1/17](https://doi.org/10.3847/1538-4357/834/1/17) | 2017 | 316 well-constrained objects, dwarf planets through late-type stars; nine orders of magnitude in mass. | Hierarchical probabilistic broken power law; intrinsic dispersion and hyperparameter uncertainty; posterior class probabilities (Terran/Neptunian/Jovian/star). | [Forecaster](https://github.com/chenjj2/forecaster) | Best broad fallback; class transitions are empirical and not a compositional ontology.
| Wolfgang, Rogers & Ford, “Probabilistic Mass–Radius Relationship for Sub-Neptune-Sized Planets” | [10.3847/0004-637X/825/1/19](https://doi.org/10.3847/0004-637X/825/1/19) | 2016 | RV-measured transiting sub-Neptunes, `R_p < 4 R_⊕`; also tests `R<1.6` and `R<8`; baseline is the pre-2015 Kepler follow-up sample. | Radius-conditioned probabilistic mass draw with physically plausible-density truncation; baseline `M=2.7R^1.3`, intrinsic mass scatter `1.9 M_⊕`. | [Machine-readable Table 2](https://content.cld.iop.org/journals/0004-637X/825/1/19/revision1/apjaa2492t2_mrt.txt); [Table 1](https://iopscience.iop.org/0004-637X/825/1/19/suppdata/apjaa2492t1_ascii.txt) | Historical baseline; selection-biased and narrower than current PlanetS/TESS samples.
| Otegi, Bouchy & Helled, “Revisited mass-radius relations for exoplanets below 120 Earth masses” | [10.1051/0004-6361/201936482](https://doi.org/10.1051/0004-6361/201936482) | 2020 | Robust transiting planets up to `120 M_⊕`; rocky and volatile-rich populations overlap in mass/radius; transition region `5–25 M_⊕`, `2–3 R_⊕`. | Two empirical relations separated by a pure-water composition line: rocky `M=(0.9±0.06)R^(3.45±0.12)`; volatile-rich `M=(1.74±0.38)R^(1.58±0.10)`. | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/) (catalog basis); [arXiv record/data](https://arxiv.org/abs/1911.04745) | Superseded in catalog scope by Parc 2024; pure-water line is a practical separator, not a physically self-sufficient planet population.
| Ning, Wolfgang & Ghosh, “Predicting Exoplanet Masses and Radii: A Nonparametric Approach” | [10.3847/1538-4357/aaeb31](https://doi.org/10.3847/1538-4357/aaeb31) | 2018 | All Kepler observations in the NASA Exoplanet Archive; designed for future TESS/PLATO samples of hundreds. | Joint nonparametric `f(M,R)` using Bernstein polynomials; derive either `f(M|R)` or `f(R|M)`, include heteroskedastic errors, avoid imposed power-law breaks. | [arXiv HTML](https://arxiv.org/html/1811.02324); linked R code in paper | Preferred method when retraining on a large, homogeneous sample; sparse regimes revert toward the global mean.
| Kanodia et al., “Mass–Radius Relationship for M Dwarf Exoplanets: Comparing Nonparametric and Parametric Methods” (MRExo) | [10.3847/1538-4357/ab334c](https://doi.org/10.3847/1538-4357/ab334c) | 2019 | 24 M-dwarf planets; `T_eff < 4000 K`, `M_p < 10 M_J`; periods about 1.5–33 d; comparison Kepler sample has 127 measurements. | M-dwarf-specific nonparametric joint distribution and posterior mass-from-radius; also parametric lognormal alternative. | [MRExo Python](https://github.com/shbhuk/mrexo) | Better host-regime match than FGK-dominated relations, but small sample and TRAPPIST-1 leverage limit extrapolation.
| Müller et al., “The mass-radius relation of exoplanets revisited” | [10.1051/0004-6361/202348690](https://doi.org/10.1051/0004-6361/202348690) | 2024 | PlanetS catalog; 688 planets in July 2023. | Piecewise statistical fit: `R=(1.02±0.03)M^(0.27±0.04)` below `4.37±0.72 M_⊕`; `(0.56±0.03)M^(0.67±0.05)` to `127±7 M_⊕`; `(18.6±6.7)M^(-0.06±0.07)` above. | [PlanetS/DACE catalog](https://dace.unige.ch/exoplanets/); [arXiv HTML](https://arxiv.org/html/2311.12593) | Recent global update; primarily a mean relation and ODR fit, not a full per-regime posterior scatter model.

## Evidence

### Chen & Kipping (2017)

- Abstract: “We present an unbiased forecasting model built upon a probabilistic mass–radius relation conditioned on a sample of 316 well-constrained objects.”
- Abstract: “Forecaster accounts for observational errors, hyper-parameter uncertainties, and the intrinsic dispersions observed in the calibration sample.”
- Abstract: “Forecaster can predict the mass (or radius) from the radius (or mass) for objects covering nine orders of magnitude in mass.”
- Abstract: “Classification is naturally performed by our model, which uses four classes we label as Terran worlds, Neptunian worlds, Jovian worlds, and stars.”
- Abstract: “We detect a transition in the mass-radius relation at 2.0 M_⊕ … which we associate with the divide between solid, Terran worlds and Neptunian worlds.”

### Wolfgang et al. (2016)

- Abstract: “We analyze how the results depend on the radius range of the sample, and on how the masses were measured.”
- Abstract: “Assuming that the M–R relation can be described as a power law with a dispersion that is constant and normally distributed, we find that M/M_⊕ = 2.7(R/R_⊕)^1.3, a scatter in mass of 1.9 M_⊕ … is the ‘best-fit’ probabilistic M–R relation for the sample of RV-measured transiting sub-Neptunes (R_pl < 4 R_⊕).”
- Section 4: the hierarchical model “allows us to directly model and fit the astrophysical dispersion in the population as an explicit parameter.”
- Section 4: masses are restricted to “physically allowed parameter space (such as M > 0 or ρ < ρ_iron(M)).”

### Otegi et al. (2020)

- Crossref abstract: “We present an updated exoplanet catalogue based on reliable, robust, and, as much as possible accurate mass and radius measurements of transiting planets up to 120 M_⊕.”
- Crossref abstract: “The resulting mass-radius (M-R) diagram shows two distinct populations, corresponding to rocky and volatile-rich exoplanets which overlap in both mass and radius.”
- Crossref abstract: “The rocky exoplanet population shows a relatively small density variability and ends at mass of ~25 M_⊕.”
- Crossref abstract: “We use the composition line of pure water to separate the two populations.”
- Crossref abstract: “The new M-R relations better match the population in the transition region from rocky to volatile-rich exoplanets, which correspond to a mass range of 5–25 M_⊕, and a radius range of 2–3 R_⊕.”

### Ning et al. (2018)

- Abstract: “A nonparametric approach is developed using a sequence of Bernstein polynomials.”
- Abstract: “A power law can only reasonably describe the M–R relation of the smallest planets and … the intrinsic scatter can change non-monotonically with different values of a radius.”
- Abstract: “Our nonparametric approach provides a tool to estimate the M–R relation by incorporating heteroskedastic measurement errors into the model.”
- Section I.2: “They can model the joint distribution of mass and radius, and thus provide a self-consistent way to predict both mass from radius and radius from mass over the entire exoplanet mass and radius range.”
- Section II: the paper defines `g(m|r)` as “the conditional probability distribution of mass given radius.”

### Kanodia et al. (2019; MRExo)

- Abstract: “we analyze the mass–radius (M-R) relationship of planets around M dwarfs using M-R measurements for 24 exoplanets.”
- Section 2: “the orbital periods for these planets range from about 1.5 to 33 days.”
- Section 2: “we restrict our host star sample to T_eff < 4000 K” and “restrict ourselves to planetary masses (M_p < 10 M_J).”
- Abstract: “We release a publicly available Python code called MRExo … that uses the nonparametric algorithm introduced by Ning et al.”
- Abstract: “MRExo offers a tool to predict mass from radius posteriors, and vice versa.”
- Section 5.4: “if used for a nontransiting planet like Proxima-b to predict its radius from its mass, the prediction would be erroneous” when applying the Kepler relation; this supports host-regime-specific draws.

### Müller et al. (2024)

- Abstract: “We find that ‘small planets’ correspond to planets with masses of up to ~4.4 M_⊕ (within 17%) where R ∝ M^0.27.”
- Abstract: “Planets with masses between ~4.4 and 127 M_⊕ (within 5%) can be viewed as ‘intermediate-mass’ planets, where R ∝ M^0.67.”
- Abstract: “Massive planets, or gas giant planets, are found to have masses beyond 127 M_⊕ and an M-R relation of R ∝ M^−0.06.”
- Abstract: “the transition from ‘small’ to ‘intermediate’ planets occurs at a planetary radius of ~1.6 R_⊕ (within 3%).”
- Methods: “the data we used was downloaded in July 2023 and contains the mass and radius measurements of 688 exoplanets.”
- Results: “the scatter around this relation in the actual data comes from the differentiated structures of planets and the diversity in their bulk densities, i.e., rocks-to-metals ratios and the possible existence of lighter elements such as water.”

### Parc et al. (2024)

DOI [10.1051/0004-6361/202449911](https://doi.org/10.1051/0004-6361/202449911) (*A&A*; arXiv:2406.04311), added after Crossref check.

- Abstract: “we propose new M-R relationships to separate exoplanets into three populations: rocky planets, volatile-rich planets, and giant planets.”
- Abstract: “there is no clear gap in either composition or radius between super-Earths and sub-Neptunes” around M dwarfs.
- Abstract: “The maximum mass of super-Earths seems to be close to 10 M_⊕ for all spectral types, but the minimum mass of sub-Neptunes increases with the star’s mass, and is around 1.9 M_⊕, 3.4 M_⊕, and 4.3 M_⊕, for M-dwarfs, K-dwarfs, and FG-dwarfs, respectively.”
- Section 2.1: “the PlanetS catalog contains 715 transiting exoplanets” in December 2023.
- Section 3.1: “We obtain 46 planets with precise mass and radius measurements orbiting stars with an effective temperature ranging from 2566 to 3997 K corresponding to stellar masses from 0.09 … to 0.63 M_⊙.”
- Section 2.2: “we decide to use the 20% water line at 650 K … to distinguish between rocky planets and those with higher volatility.”
- Section 2.2: “we find the transition at 138^(+21)_(-42) M_⊕.”
- Section 2.2 recommendation: “for R = 1.75 R_⊕, the mass varies from 3.45 to 7.85 M_⊕ and for R = 2.1 R_⊕, it varies from 4.49 to 14.31 M_⊕.”
- Section 3.2: “some planets populate intermediate compositions in a continuous way between rocky and volatile-rich.”

## Gaps

- **Intrinsic rocky-radius scatter at fixed mass/CMF:** no source here measures a universal percentage. Composition, iron fraction, water fraction, atmosphere, irradiation and age are confounded. Use a composition/interior model to generate scatter, and calibrate its envelope against the observed PlanetS residuals; label any 2–5% prior as a model assumption, not a measurement.
- **Cold/long-period and non-transiting planets:** the cited empirical relations are dominated by transiting systems and short periods. Extrapolation to outer planets should be explicitly flagged; use Forecaster or a formation/interior prior, not the small-planet fits.
- **M dwarfs beyond the compact transiting sample:** MRExo covers only `T_eff<4000 K`, 24 planets and roughly 1.5–33 d; Parc improves this to 46 M-dwarf planets but still warns the sample is limited. No robust host-conditioned relation exists for all M-dwarf periods and compositions.
- **Water-world versus gas-dwarf identity:** `(M,R)` is degenerate. Parc says M-dwarf water worlds cannot be a distinct observed population; therefore SE should carry a mixture probability between water-rich and H/He-envelope interpretations.
- **Host stars above FGK / very hot stars:** no cited relation establishes a calibrated composition boundary for hosts above the FGK sample. Use the closest PlanetS relation with widened uncertainty.
- **Planetary remnants:** these mass–radius studies do not calibrate planets surviving around white dwarfs or other remnants. Do not apply their class probabilities unchanged to remnant systems.
