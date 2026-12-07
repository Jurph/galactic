# Sampleable adjacent-planet spacing models

## Adopted (2026-12-06)

`generate.py` uses **Mulders et al. 2018 (EPOS), Table 2 best fit**: `log₁₀ D = −0.39 (+0.07/−0.05)`,
`σ = 0.18 (+0.05/−0.04)`, multi-planet mode. Base 10 is confirmed by the paper's stated peak period ratio
of ~1.8 (`D = 0.41 → 𝒫 = 1.86`; natural log would give 2.9). The Fang & Margot recommendation below was
implemented first and rejected: with the outer mass unknown at placement, a Hill-spacing draw for a
~10 M_J inner giant (k ≈ 0.2) puts nearly all the Rayleigh beyond the finite-orbit limit, so the next
planet lands ~100× farther out (seed 201: planets at 380–3000 AU, which stalled the capture history).
EPOS's spacing is mass-independent and fitted, not an example value: the "typical" D ≈ −0.4, σ ≈ 0.2
quoted below are the paper's example model; Table 2 holds the fit.

For the first orbit of calibrated F/G/K multis, use the same paper's Table 2 break at 12 d,
with indices +1.6 and −0.9 in `d ln P` (Eq. 3). Restrict to the 2–400 d observational comparison
and the radius grid. The subsequent whole-chain acceptance condition can shift the first-period
distribution; this is not a fit to M dwarfs, true singletons, or dust-rim radii.

## Recommendation (original)

Use Fang & Margot (2013) as the default adjacent-spacing draw for the Kepler-like regime: draw mutual-Hill separation \(\Delta\) from the shifted-Rayleigh PDF in Eq. (7), \(f(\Delta)=(\Delta-3.5)\sigma^{-2}\exp[-(\Delta-3.5)^2/(2\sigma^2)]\), with \(\sigma=14.5\), then solve the mutual-Hill equation for the next semimajor axis. The paper's best fit is explicitly a sampleable distribution (Eq. 7; §II.2), not a histogram. Couple spacing to masses through \(R_H=[(M_1+M_2)/(3M_*)]^{1/3}(a_1+a_2)/2\) (Eq. 6); draw/assign masses first, then solve \(\Delta=(a_2-a_1)/R_H\). This is validated only for \(P\le200\) d and \(1.5\le R/R_\oplus\le30\); for giant-planet/outer-system generation, no cited observation-based sampleable model was found.

A practical alternative is Pu & Wu (2015): draw \(K\) from a normal distribution and apply a stability-survival cut, but it is a stability experiment rather than a fitted intrinsic population model. He, Ford & Ragozzine (2019) is a richer forward model, but its clustered lognormal periods plus heuristic rejection are calibrated to Kepler FGK stars and require several additional fitted parameters.

## Sources table

| Citation | DOI (Crossref verified) | Coverage | Sampleable form | Caveats |
|---|---|---|---|---|
| Fang & Margot 2013, *ApJ* 767, 115 | [10.1088/0004-637X/767/2/115](https://api.crossref.org/works/10.1088/0004-637X/767/2/115) | Kepler candidates with \(P\le200\) d, \(1.5\le R/R_\oplus\le30\) | Shifted Rayleigh in mutual-Hill separation, Eq. (7), best-fit \(\sigma=14.5\) | Intrinsic fit depends on mass–radius relation; smaller planets may make true spacing smaller. Does not establish outer/giant-planet regime. |
| Pu & Wu 2015, *ApJ* 807, 44 | [10.1088/0004-637X/807/1/44](https://api.crossref.org/works/10.1088/0004-637X/807/1/44) | High-multiplicity Kepler systems; compact super-Earth/sub-Neptune systems | Normal \(K\) (mutual-Hill spacing) with \(K_{\rm mean},\sigma_K\), followed by N-body survival; Eq. (9) | Parameters are explored simulation inputs, not an inferred population fit; stability depends on multiplicity, masses, eccentricity, and integration time. |
| He, Ford & Ragozzine 2019, *MNRAS* 490, 4575 | [10.1093/mnras/stz2869](https://api.crossref.org/works/10.1093/mnras/stz2869) | Kepler DR25 FGK stars, periods 3–300 d, radii 0.5–10 \(R_\oplus\) | Cluster period scale \(P_c\propto P_c^{\alpha_P}\); planet periods \(P_i=P_cP'_i\), \(P'_i\sim\mathrm{Lognormal}(0,N_p\sigma_P)\), with instability rejection; Eq. (4–5), §2.1.2 | Requires cluster counts, \(\alpha_P,\sigma_P\), radius/mass model, and rejection algorithm; not a single adjacent-ratio law. |
| Mulders et al. 2018, *AJ* 156, 24 | [10.3847/1538-3881/aac5ea](https://api.crossref.org/works/10.3847/1538-3881/aac5ea) | Kepler DR25 multi-planet architectures; simulated periods 0.5–730 d | Dimensionless spacing \(D=2(\mathcal P^{2/3}-1)/(\mathcal P^{2/3}+1)\) lognormal, Eq. (11), with typical \(D\approx-0.4,\sigma\approx0.2\) | Parameters are described as typical/example values and not a final fitted posterior; radius and period occurrence model is separate. |
| Weiss et al. 2018, *AJ* 155, 48 | [10.3847/1538-3881/aa9ff6](https://api.crossref.org/works/10.3847/1538-3881/aa9ff6) | CKS Kepler multis, compact systems (period-ratio analysis limited to \(<4\)) | Empirical correlations: period ratios correlate within a system; no complete fitted conditional PDF supplied | Supports coupling spacing to planet size, but does not by itself provide a full sampler. |
| Steffen & Hwang 2015, *MNRAS* 448, 1956 | [10.1093/mnras/stv104](https://api.crossref.org/works/10.1093/mnras/stv104) | Debiased Kepler candidate pairs; inner planetary systems | Tail only: PDF \(\propto\mathcal P^{-1.26\pm0.05}\) beyond \(\mathcal P\sim2.5\), Eq. (3) | The paper itself does not provide a complete parametric law for the peak, resonance structure, and transition; cannot define the draw alone. |

## Evidence quotes

Quotes are verbatim from the linked arXiv HTML or Crossref record; locations identify the equation/section or Crossref metadata.

- Fang & Margot, abstract: “We found that, on average, neighboring planets are spaced 21.7 mutual Hill radii apart with a standard deviation of 9.5.” ([arXiv:1302.7190, Abstract](https://arxiv.org/html/1302.7190))
- Fang & Margot, §II.1 Eq. (7): “We used a shifted Rayleigh distribution, which is the same as a regular Rayleigh distribution except shifted to the right by 3.5” ([arXiv:1302.7190, §II.1](https://arxiv.org/html/1302.7190))
- Fang & Margot, §II.2: “our best-fit model for the intrinsic Δ distribution is a shifted Rayleigh distribution (see Equation (7)) with σ=14.5.” ([arXiv:1302.7190, §II.2](https://arxiv.org/html/1302.7190))
- Fang & Margot, §II.1 Eq. (6): “R_H1,2=((M_1+M_2)/(3M_*))^(1/3)(a_1+a_2)/2.” ([arXiv:1302.7190, §II.1](https://arxiv.org/html/1302.7190))
- Fang & Margot, §V: “Our results are valid for the range of stellar and planetary parameters given in Equations (1) and (2), most notably a minimum planet radius of 1.5 R⊕ and a maximum orbital period of 200 days.” ([arXiv:1302.7190, §V](https://arxiv.org/html/1302.7190))
- Fang & Margot, §V: “This best-fit distribution of dynamical spacing is consistent with the dynamical spacing of neighboring planets in the Solar System, with a K-S p-value of 66.2%.” ([arXiv:1302.7190, §V](https://arxiv.org/html/1302.7190))
- Pu & Wu, abstract: “the observed spacings are tightly clustered around 12 mutual Hill radii” ([arXiv:1502.05449, Abstract](https://arxiv.org/html/1502.05449v2))
- Pu & Wu, §II.2.1 Eq. (9): “we determine the spacing, in unit of mutual Hill sphere, for an adjacent pair of planets by drawing from a normal distribution with mean K_mean and variance σ_K” ([arXiv:1502.05449, §II.2.1](https://arxiv.org/html/1502.05449v2))
- Pu & Wu, §II.2.2: “K_eff≡K_mean−0.5σ_K.” ([arXiv:1502.05449, §II.2.2](https://arxiv.org/html/1502.05449v2))
- He et al., abstract: “a clustered point process model for exoplanet periods and sizes provides a significantly better description of the Kepler population” ([arXiv:1907.07773, Abstract](https://arxiv.org/html/1907.07773v2))
- He et al., §2.1.2 Eq. (4): “P′_i ∼ Lognormal(0,N_pσ_P)” ([arXiv:1907.07773, §2.1.2](https://arxiv.org/html/1907.07773v2))
- He et al., §2.1.2 Eq. (5): “P_i=P_cP′_i” ([arXiv:1907.07773, §2.1.2](https://arxiv.org/html/1907.07773v2))
- Mulders et al., §II.1.2 Eq. (11): “D and σ are free parameters that characterize the median and width of the distribution, with typical values of D≈−0.4 and σ≈0.2.” ([arXiv:1805.08211, §II.1.2](https://arxiv.org/html/1805.08211))
- Mulders et al., §II.1.2: “We assume that the planets are regularly spaced in the logarithm of the orbital period” ([arXiv:1805.08211, §II.1.2](https://arxiv.org/html/1805.08211))
- Weiss et al., abstract: “the orbital period ratios of adjacent pairs of planets are correlated.” ([arXiv:1706.06204, Abstract](https://arxiv.org/html/1706.06204))
- Weiss et al., abstract: “the orbital period ratios are smaller in systems with smaller planets” ([arXiv:1706.06204, Abstract](https://arxiv.org/html/1706.06204))
- Weiss et al., abstract: “93% of the planet pairs are at least 10 mutual Hill radii apart, and that a spacing of ∼20 mutual Hill radii is most common.” ([arXiv:1706.06204, Abstract](https://arxiv.org/html/1706.06204))
- Steffen & Hwang, abstract: “beyond period ratios of ∼2.5, the distribution of all period ratios follows a power-law with an exponent −1.26±0.05.” ([arXiv:1409.3320, Abstract](https://arxiv.org/html/1409.3320v2))
- Steffen & Hwang, §4.1 Eq. (3): “PDF_(𝒫→∞)∝𝒫^(−1.26±0.05)” ([arXiv:1409.3320, §4.1](https://arxiv.org/html/1409.3320v2))
- Crossref Mulders record: “The Exoplanet Population Observation Simulator. I. The Inner Edges of Planetary Systems” ([Crossref 10.3847/1538-3881/aac5ea](https://api.crossref.org/works/10.3847/1538-3881/aac5ea))
- Crossref He record: “Architectures of exoplanetary systems – I. A clustered forward model for exoplanetary systems around Kepler’s FGK stars” ([Crossref 10.1093/mnras/stz2869](https://api.crossref.org/works/10.1093/mnras/stz2869))
- Crossref Weiss record: “The California-Kepler Survey. V. Peas in a Pod: Planets in a Kepler Multi-planet System Are Similar in Size and Regularly Spaced” ([Crossref 10.3847/1538-3881/aa9ff6](https://api.crossref.org/works/10.3847/1538-3881/aa9ff6))

## Gaps

- No source located here supplies a debiased, observation-calibrated, sampleable adjacent-spacing law for giant planets or semimajor axes beyond the Kepler compact-planet regime. Steffen & Hwang's power law is only a tail and explicitly cannot define the peak/transition by itself.
- The Fang–Margot model is the cleanest implementation target, but its validity bounds and mass–radius dependence must be made explicit in code. Extrapolating it to gas giants or the outer Solar System would be an unverified modeling choice.
- Weiss et al. establish size–spacing and within-system correlations, but provide no complete conditional distribution suitable for direct sampling.
- The Solar System comparison is distribution-level: Fang & Margot report consistency, not a separate giant-planet spacing fit. Any Solar-System-specific outer-spacing treatment should therefore be labeled a scenario, not an empirical posterior.
- Pu & Wu's stability threshold is useful as a rejection/sanity check, not as a substitute for an empirically fitted architecture distribution.
