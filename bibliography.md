# Bibliography

Every source the code or docs cite, numbered once for the whole project: `README.md`,
`GENERATION.md` and code comments cite these as `[n]`. Rule: a citation added to code gets an entry
here in the same change, with the next free number (numbers are never reused or reordered). Seeded
from solar's `docs/CITATION_INVENTORY.md` (the citations `procgen.py` inherited), then extended with
galactic's own. "Used in" names the module or doc; volume and page are given where confirmed,
otherwise title and venue.

## Stars and the galaxy

- **[1] Baraffe, I., Homeier, D., Allard, F. & Chabrier, G. (2015).** New evolutionary models for pre-main
  sequence and main sequence low-mass stars down to the hydrogen-burning limit. *A&A* 577, A42.
  [DOI](https://doi.org/10.1051/0004-6361/201425481). Used in: `procgen.py` (stellar mass ranges by class),
  `stellar_history.py` (solar-metallicity tracks, 0.07–1.4 M☉, as `stellar_tracks/bhac15.csv`).
- **[2] Bland-Hawthorn, J. & Gerhard, O. (2016).** The Galaxy in Context: Structural, Kinematic, and
  Integrated Properties. *ARA&A* 54, 529. Used in: `galaxy.py` (disk scale length and height).
- **[3] Adams, F. C. (2010).** The Birth Environment of the Solar System. *ARA&A* 48, 47. Used in:
  `TODO.md` (birth-cluster densities).
- **[4] Holman, M. J. & Wiegert, P. A. (1999).** Long-Term Stability of Planets in Binary Systems. *AJ* 117,
  621. Used in: `TODO.md` (binary-star stability limits).
- **[5] Andrews, S. M. (2020).** Observations of Protoplanetary Disk Structures. *ARA&A* 58, 483. Used in:
  `bombardment.py`, `generate.py` (disk size scaling with stellar mass).
- **[6] Kroupa, P. (2001).** On the variation of the initial mass function. *MNRAS* 322, 231. Used in:
  `stars.py` (star masses).
- **[7] Duric, N. (2004).** *Advanced Astrophysics.* Cambridge University Press. Used in: `stars.py`
  (piecewise main-sequence mass–luminosity relation; lifetime ≈ 10 Gyr·M/L).
- **[8] Demircan, O. & Kahraman, G. (1991).** Stellar mass-luminosity and mass-radius relations.
  *Astrophysics and Space Science* 181, 313. Used in: `stars.py` (main-sequence radius from mass).
- **[9] Henry, T. J., Jao, W.-C., Winters, J. G., et al. (2018).** The Solar Neighborhood XLIV: RECONS
  Discoveries within 10 parsecs. *AJ* 155, 265. Used in: `galaxy.py` (local star density).
- **[10] Luck, R. E. & Lambert, D. L. (2011).** The Distribution of the Elements in the Galactic Disk. III. A
  Reconsideration of Cepheids from l = 30° to 250°. *AJ* 142, 136. Used in: `galaxy.py` (metallicity
  gradient).
- **[11] Nordström, B., Mayor, M., Andersen, J., et al. (2004).** The Geneva-Copenhagen survey of the Solar
  neighbourhood. *A&A* 418, 989. Used in: `galaxy.py` (metallicity scatter, weak age–metallicity
  relation).
- **[12] Kennicutt, R. C. (1998).** The Global Schmidt Law in Star-forming Galaxies. *ApJ* 498, 541. Used in:
  `galaxy.py` (star formation ∝ gas^1.4 for emission nebulae).
- **[13] Fischer, D. A. & Valenti, J. (2005).** The Planet-Metallicity Correlation. *ApJ* 622, 1102. Used in:
  `procgen.py` (giant planet occurrence ∝ 10^(2·[Fe/H])).

## Planet populations and structure

- **[14] Cumming, A., Butler, R. P., Marcy, G. W., et al. (2008).** The Keck Planet Search: Detectability and
  the Minimum Mass and Orbital Period Distribution of Extrasolar Planets. *PASP* 120, 531. Used in:
  `procgen.py` (giant planet frequency); `population.py` (Doppler minimum-mass distribution).
- **[15] Howard, A. W., Marcy, G. W., Bryson, S. T., et al. (2012).** Planet Occurrence within 0.25 AU of
  Solar-type Stars from Kepler. *ApJS* 201, 15. Used in: `procgen.py`; `population.py` (giant size class).
- **[16] Fressin, F., Torres, G., Charbonneau, D., et al. (2013).** The False Positive Rate of Kepler and the
  Occurrence of Planets. *ApJ* 766, 81. Used in: `procgen.py` (super-Earths most common).
- **[17] Petigura, E. A., Howard, A. W. & Marcy, G. W. (2013).** Prevalence of Earth-size planets orbiting
  Sun-like stars. *PNAS* 110, 19273. Used in: `procgen.py`.
- **[18] Petigura, E. A., et al. (2022).** The California-Kepler Survey. X. The Radius Gap as a Function of
  Stellar Mass, Metallicity, and Age. *AJ* 163, 179. Used in: `procgen.py`.
- **[19] Dressing, C. D. & Charbonneau, D. (2015).** The Occurrence of Potentially Habitable Planets Orbiting
  M Dwarfs Estimated from the Full Kepler Dataset and an Empirical Measurement of the Detection
  Sensitivity. *ApJ* 807, 45. Used in: `procgen.py`.
- **[20] Fulton, B. J., Petigura, E. A., Howard, A. W., et al. (2017).** The California-Kepler Survey. III. A
  Gap in the Radius Distribution of Small Planets. *AJ* 154, 109. Used in: `procgen.py`.
- **[21] Johnson, J. A., Aller, K. M., Howard, A. W. & Crepp, J. R. (2010).** Giant Planet Occurrence in the
  Stellar Mass-Metallicity Plane. *PASP* 122, 905. Used in: `procgen.py`.
- **[22] Laughlin, G., Bodenheimer, P. & Adams, F. C. (2004).** The Core Accretion Model Predicts Few
  Jovian-Mass Planets Orbiting Red Dwarfs. *ApJ* 612, L73. Used in: `procgen.py`.
- **[23] Batygin, K., Bodenheimer, P. H. & Laughlin, G. P. (2016).** In Situ Formation and Dynamical
  Evolution of Hot Jupiter Systems. *ApJ* 829, 114. Used in: `procgen.py` (cthonian planets).
- **[24] Seager, S., Kuchner, M., Hier-Majumder, C. A. & Militzer, B. (2007).** Mass-Radius Relationships for
  Solid Exoplanets. *ApJ* 669, 1279. Used in: `procgen.py`.
- **[25] Zeng, L., Sasselov, D. D. & Jacobsen, S. B. (2016).** Mass-Radius Relation for Rocky Planets Based on
  PREM. *ApJ* 819, 127. Used in: `generate.py` (rocky radius from mass and core fraction).
- **[26] Otegi, J. F., Bouchy, F. & Helled, R. (2020).** Revisited mass-radius relations for exoplanets below
  120 M⊕. *A&A* 634, A43. Used in: `procgen.py`, `generate.py`.
- **[27] Van Eylen, V., Albrecht, S., Huang, X., et al. (2019).** The Orbital Eccentricity of Small Planet
  Systems. *AJ* 157, 61. Used in: `generate.py` (eccentricity distribution).
- **[28] Fabrycky, D. C., Lissauer, J. J., Ragozzine, D., et al. (2014).** Architecture of Kepler's
  Multi-transiting Systems. II. New Investigations with Twice as Many Candidates. *ApJ* 790, 146. Used
  in: `generate.py` (mutual inclinations).
- **[29] Valencia, D., O'Connell, R. J. & Sasselov, D. D. (2007).** Inevitability of Plate Tectonics on
  Super-Earths. *ApJ* 670, L45. Used in: `TODO.md` (interior assessment).
- **[30] O'Neill, C. & Lenardic, A. (2007).** Geological consequences of super-sized Earths. *GRL* 34,
  L19204. Used in: `TODO.md` (interior assessment).

## Atmospheres, climate and habitability

- **[31] Walker, J. C. G. (1977).** *Evolution of the Atmosphere.* Macmillan. Used in: `procgen.py` (Jeans
  retention rule of thumb).
- **[32] Kasting, J. F., Whitmire, D. P. & Reynolds, R. T. (1993).** Habitable Zones around Main Sequence
  Stars. *Icarus* 101, 108. Used in: `procgen.py`.
- **[33] Seager, S. & Deming, D. (2010).** Exoplanet Atmospheres. *ARA&A* 48, 631. Used in: `procgen.py`.
- **[34] Kopparapu, R. K., Ramirez, R., Kasting, J. F., et al. (2013).** Habitable Zones around Main-sequence
  Stars: New Estimates. *ApJ* 765, 131; erratum *ApJ* 770, 82. Used in: `atmospheres.py` (runaway
  greenhouse limit, erratum Table 3).
- **[35] Lopez, E. D. & Fortney, J. J. (2014).** Understanding the Mass-Radius Relation for Sub-Neptunes:
  Radius as a Proxy for Composition. *ApJ* 792, 1. Used in: `procgen.py`.
- **[36] Owen, J. E. & Wu, Y. (2017).** The Evaporation Valley in the Kepler Planets. *ApJ* 847, 29. Used in:
  `procgen.py`.
- **[37] Zahnle, K. J. & Catling, D. C. (2017).** The Cosmic Shoreline: The Evidence that Escape Determines
  which Planets Have Atmospheres, and what this May Mean for Proxima Centauri b. *ApJ* 843, 122. Used in:
  `atmospheres.py`, `procgen.py`.
- **[38] Luger, R. & Barnes, R. (2015).** Extreme Water Loss and Abiotic O2 Buildup on Planets Throughout the
  Habitable Zones of M Dwarfs. *Astrobiology* 15, 119. [DOI](https://doi.org/10.1089/ast.2014.1231).
  Used in: `stellar_history.py` (XUV saturation fraction and decay, eq. 1 and §3), `volatiles.py`
  (energy-limited and diffusion-limited hydrogen escape with oxygen drag, eqs. 5, 10–13, A6–A9), `procgen.py`.
- **[39] Lyons, T. W., Reinhard, C. T. & Planavsky, N. J. (2014).** The rise of oxygen in Earth's early ocean
  and atmosphere. *Nature* 506, 307. Used in: `atmospheres.py` (oxygenation delay).
- **[40] Sudarsky, D., Burrows, A. & Pinto, P. (2000).** Albedo and Reflection Spectra of Extrasolar Giant
  Planets. *ApJ* 538, 885. Used in: `surface.py` (giant-planet classes).
- **[41] Mellon, M. T. & Jakosky, B. M. (1993).** Geographic variations in the thermal and water budgets of
  Martian permafrost. *Journal of Geophysical Research* 98, 3345. Used in: `climate.py` (Mars-like
  water frost stability).
- **[42] Schorghofer, N. & Aharonson, O. (2005).** Stability and exchange of subsurface ice on Mars. *Journal
  of Geophysical Research* 110, E05003. Used in: `climate.py` (Mars-like water frost stability).
- **[43] Watson, K., Murray, B. C. & Brown, H. (1961).** The behavior of volatiles on the lunar surface.
  *Journal of Geophysical Research* 66, 3033. Used in: `climate.py` (airless cold traps).
- **[44] Plaut, J. J., et al. (2007).** Subsurface radar sounding of the South Polar Layered Deposits of Mars.
  *Science* 316, 92. Used in: `catalog.py` (Mars water inventory).
- **[45] Phillips, R. J., et al. (2008).** Mars north polar deposits: stratigraphy, age, and geodynamical
  evolution. *Science* 320, 1182. Used in: `catalog.py` (Mars water inventory).
- **[46] Grima, C., et al. (2009).** North polar deposits of Mars: high-resolution radar mapping. *Geophysical
  Research Letters* 36, L03203. Used in: `catalog.py` (Mars water inventory).

## Giant-atmosphere weather morphology

- **[47] Rhines, P. B. (1975).** Waves and turbulence on a beta-plane. *Journal of Fluid Mechanics*
  69, 417–443. https://doi.org/10.1017/S0022112075001504. Used in: `surface.py` (band scale
  `L_R ≈ sqrt(U/β)`, with a sampled wind speed).
- **[48] Showman, A. P., Tan, X. & Parmentier, V. (2020).** Atmospheric Dynamics of Hot Giant
  Planets and Brown Dwarfs. *Space Science Reviews* 216, 139.
  https://doi.org/10.1007/s11214-020-00758-8. Used in: `surface.py` (rotation and forcing regimes;
  km/s winds and broad flow scales on hot tidally locked giants).
- **[49] Irwin, P. G. J., et al. (2024).** Modelling the seasonal cycle of Uranus's colour and
  magnitude, and comparison with Neptune. *MNRAS* 527, 11521–11538.
  https://academic.oup.com/mnras/article/527/4/11521/7511973. Used in: `surface.py`,
  `render-core.js` (pale methane-world colours).

## Giant interiors and structure

- **[50] Guillot, T. (2005).** The interiors of giant planets: models and outstanding questions. *Annual Review
  of Earth and Planetary Sciences* 33, 493–530. https://doi.org/10.1146/annurev.earth.33.092203.
  Used in: `surface.py` (`derive_giant_structure`): hydrogen-helium interiors and metallic-hydrogen
  pressure scales.
- **[51] Helled, R., Nettelmann, N. & Guillot, T. (2020).** Uranus and Neptune: Origin, Evolution and
  Internal Structure. *Space Science Reviews* 216, 38. https://doi.org/10.1007/s11214-020-00663-0.
  Used in: `surface.py` (`derive_giant_structure`): ionic water-ammonia envelopes and envelope-base
  radius prior for ice giants.
- **[52] Nettelmann, N., Becker, A., Holst, B. & Redmer, R. (2012).** Jupiter models with improved hydrogen
  equation of state. *The Astrophysical Journal* 750, 52. https://doi.org/10.1088/0004-637X/750/1/52.
  Used in: `surface.py` (`derive_giant_structure`): giant-planet interior pressure and core priors.

## Orbits, tides and moons

- **[53] Murray, C. D. & Dermott, S. F. (1999).** *Solar System Dynamics.* Cambridge University Press. Used in:
  `orbits.py` (circular-orbit tidal torque budget).
- **[54] Domingos, R. C., Winter, O. C. & Yokoyama, T. (2006).** Stable satellites around extrasolar giant
  planets. *MNRAS* 373, 1227. Used in: `procgen.py` (stable fraction of the Hill radius).
- **[55] Standish, E. M. (JPL Solar System Dynamics).** Keplerian Elements for Approximate Positions of the
  Major Planets. JPL web document. Used in: `catalog.py` (Sol's J2000 elements).
- **[56] Canup, R. M. & Ward, W. R. (2002).** Formation of the Galilean Satellites: Conditions of Accretion.
  *AJ* 124, 3404. Used in: `catalog.py`.
- **[57] Canup, R. M. & Ward, W. R. (2006).** A common mass scaling for satellite systems of gaseous planets.
  *Nature* 441, 834. Used in: `history.py` (satellite mass budget).
- **[58] Canup, R. M. (2004).** Simulations of a late lunar-forming impact. *Icarus* 168, 433. Used in:
  `catalog.py` (Theia).
- **[59] Canup, R. M. (2005).** A Giant Impact Origin of Pluto-Charon. *Science* 307, 546. Used in:
  `catalog.py` (Charon).
- **[60] Canup, R. M. (2010).** Origin of Saturn's rings and inner moons by mass removal from a lost
  Titan-sized satellite. *Nature* 468, 943. Used in: `catalog.py`, `history.py`.
- **[61] Sasaki, T., Stewart, G. R. & Ida, S. (2010).** Origin of the Different Architectures of the Jovian
  and Saturnian Satellite Systems. *ApJ* 714, 1052. Used in: `catalog.py`, `history.py`.
- **[62] Ida, S., Ueta, S., Sasaki, T. & Ishizawa, Y. (2020).** Uranian satellite formation from a
  circumplanetary disk generated by impacts. *Nature Astronomy* 4, 880. Used in: `catalog.py`,
  `history.py`.
- **[63] Agnor, C. B. & Hamilton, D. P. (2006).** Neptune's capture of its moon Triton in a binary–planet
  gravitational encounter. *Nature* 441, 192. Used in: `catalog.py`, `history.py`.
- **[64] Nesvorný, D., Vokrouhlický, D. & Morbidelli, A. (2007).** Capture of Irregular Satellites during
  Planetary Encounters. *AJ* 133, 1962. Used in: `catalog.py`.
- **[65] Nesvorný, D. & Vokrouhlický, D. (2016).** Neptune's Orbital Migration Was Grainy, Not Smooth. *ApJ*
  825, 94. Used in: `TODO.md` (primordial Pluto-class population).
- **[66] Kegerreis, J. A., Teodoro, L. F. A., Eke, V. R., et al. (2018).** Consequences of Giant Impacts on
  Early Uranus for Rotation, Internal Structure, Debris, and Atmospheric Erosion. *ApJ* 861, 52. Used in:
  `catalog.py` (Uranus's tipping impact).
- **[67] Kegerreis, J. A., et al. (2025).** Origin of Mars's moons by disruptive partial capture of an
  asteroid. *Icarus*. Used in: `history.py`, `model.py` (partial captures).
- **[68] Iess, L., Militzer, B., Kaspi, Y., et al. (2019).** Measurement and implications of Saturn's gravity
  field and ring mass. *Science* 364, eaat2965. Used in: `catalog.py` (Saturn's ring mass).
- **[69] Ross, M. N. & Schubert, G. (1990).** The coupled orbital and thermal evolution of Triton. *GRL* 17,
  1749. Used in: `history.py` (capture tidal melt).
- **[70] Correia, A. C. M. (2009).** Secular Evolution of a Satellite by Tidal Effect: Application to Triton.
  *ApJ* 704, L1. Used in: `history.py` (circularization timescale).
- **[71] Schenk, P. M. & Zahnle, K. (2007).** On the negligible surface age of Triton. *Icarus* 192, 135.
  Used in: `catalog.py` (Triton's young surface).
- **[72] Stern, S. A., Bagenal, F., Ennico, K., et al. (2015).** The Pluto system: Initial results from its
  exploration by New Horizons. *Science* 350, aad1815. Used in: `catalog.py` (Charon).

## Impacts and the vagrant reservoir

- **[73] Neukum, G., Ivanov, B. A. & Hartmann, W. K. (2001).** Cratering Records in the Inner Solar System in
  Relation to the Lunar Reference System. *Space Science Reviews* 96, 55. Used in: `bombardment.py`
  (lunar chronology).
- **[74] Fassett, C. I., Head, J. W., Kadish, S. J., et al. (2012).** Lunar impact basins: Stratigraphy,
  sequence and ages from superposed impact crater populations measured from Lunar Orbiter Laser
  Altimeter (LOLA) data. *JGR Planets* 117, E00H06. Used in: `bombardment.py` (basin counts).
- **[75] Collins, G. S., Melosh, H. J. & Marcus, R. A. (2005).** Earth Impact Effects Program: A Web-based
  computer program for calculating the regional environmental consequences of a meteoroid impact on
  Earth. *Meteoritics & Planetary Science* 40, 817. Used in: `bombardment.py` (crater scaling).
- **[76] Holsapple, K. A. (1993).** The Scaling of Impact Processes in Planetary Sciences. *Annual Review of
  Earth and Planetary Sciences* 21, 333. Used in: `bombardment.py` (strength regime).
- **[77] Benz, W. & Asphaug, E. (1999).** Catastrophic Disruptions Revisited. *Icarus* 142, 5. Used in:
  `bombardment.py` (disruption threshold).
- **[78] Le Feuvre, M. & Wieczorek, M. A. (2011).** Nonuniform cratering of the Moon and a revised crater
  chronology of the inner Solar System. *Icarus* 214, 1. Used in: `bombardment.py` (flux vs distance).
- **[79] Do, A., Tucker, M. A. & Tonry, J. (2018).** Interstellar Interlopers: Number Density and Origin of
  ʻOumuamua-like Objects. *ApJL* 855, L10. Used in: `bombardment.py`, `history.py`.
- **[80] Sumi, T., Koshimoto, N., Bennett, D. P., et al. (2023).** Free-floating Planet Mass Function from
  MOA-II 9 yr Survey toward the Galactic Bulge. *AJ* 166, 108. Used in: `bombardment.py` (rogue
  planets per star).

## Data sources and tools

- **[81] Williams, D. R. (NASA Goddard / NSSDCA).** Planetary Fact Sheet. NASA web document. Used in:
  `exam.py` (textbook mean surface temperatures, moon system masses).
- **[82] NASA Exoplanet Archive** (NASA Exoplanet Science Institute, Caltech/IPAC). Used in: `procgen.py`
  (occurrence notes inherited from solar); `REAL-STARS.md` (`PSCompPars` host stars and planets).
- **[83] Helland, T. (2012).** How to Convert Temperature (K) to RGB: Algorithm and Sample Code. Blog post.
  Used in: `stars.py`, `render-core.js` (blackbody colour fit for stars and hot giants).
- **[84] gifenc 1.0.3** (DesLauriers, M.; MIT licence, vendored with its licence in `prototypes/vendor/`).
  Used in: `planet-sandbox-v2.html` (GIF export).

## Added for GENERATION.md

- **[85] Chen, J. & Kipping, D. (2017).** Probabilistic Forecasting of the Masses and Radii of Other Worlds.
  *ApJ* 834, 17. Used in: `GENERATION.md` (the 2 M⊕ terrestrial/super-Earth boundary in
  `generate.classified_planet_type`); `population.py` (intrinsic dispersion and cold M-dwarf radius forecasts).
- **[86] Wisdom, J., Dbouk, R., Militzer, B., et al. (2022).** Loss of a satellite could explain Saturn's
  obliquity and young rings. *Science* 377, 1285. Used in: `GENERATION.md` (moon destabilization events
  in `history.py`).
- **[87] Pierrehumbert, R. T. (2010).** *Principles of Planetary Climate.* Cambridge University Press.
  Used in: `GENERATION.md` (equilibrium temperature, grey Eddington greenhouse, Clausius–Clapeyron
  boiling and frost points, daily-mean insolation, scale height, Lambert planetshine).

## Added for REAL-STARS.md

- **[88] Golovin, A., Reffert, S., Just, A., et al. (2023).** The Fifth Catalogue of Nearby Stars (CNS5).
  *A&A* 670, A19. Used in: `REAL-STARS.md` (the 25 pc census; 0.080 stars pc⁻³).
- **[89] GRAVITY Collaboration, Abuter, R., et al. (2021).** Improved GRAVITY astrometric accuracy from
  modeling optical aberrations. *A&A* 647, A59. Used in: `REAL-STARS.md` (R0 = 8.275 kpc).
- **[90] Bennett, M. & Bovy, J. (2019).** Vertical waves in the solar neighbourhood in Gaia DR2.
  *MNRAS* 482, 1417. Used in: `REAL-STARS.md` (the Sun's height above the midplane, 20.8 pc).
- **[91] Gaia Collaboration, Vallenari, A., et al. (2023).** Gaia Data Release 3: Summary of the content
  and survey properties. *A&A* 674, A1. Used in: `REAL-STARS.md` (astrometry and stellar parameters).
- **[92] van Leeuwen, F. (2007).** Validation of the new Hipparcos reduction. *A&A* 474, 653. Used in:
  `REAL-STARS.md` (astrometry of stars too bright for Gaia).
- **[93] IAU Working Group on Star Names.** IAU Catalog of Star Names (IAU-CSN). Web document. Used in:
  `REAL-STARS.md` (proper names and their HIP / HD designations).
- **[94] Ballesteros, F. J. (2012).** New insights into black bodies. *EPL* 97, 34008. Used in:
  `realstars.py` (B−V colour to effective temperature, for cross-checking catalogue values).

## Added for the Critical science fixes

- **[95] Brands, S. A., de Koter, A., Bestenlehner, J. M., et al. (2022).** The R136 star cluster dissected
  with Hubble Space Telescope/STIS. III. The most massive stars and their clumped winds. *A&A* 663, A36.
  Used in: `stars.py` (initial mass ≥250 M☉ for R136a1; IMF upper limit).
- **[96] Shenar, T., Sana, H., Crowther, P. A., et al. (2023).** Constraints on the multiplicity of the
  most massive stars known: R136 a1, a2, a3, and c. *A&A* 679, A36. Used in: `stars.py` (initial masses up
  to ≈300 M☉; IMF upper limit).
- **[97] Mulders, G. D., Pascucci, I., Apai, D. & Ciesla, F. J. (2018).** The Exoplanet Population
  Observation Simulator. I. The Inner Edges of Planetary Systems. *AJ* 156, 24. Used in: `generate.py`
  (adjacent-planet spacing: log₁₀ D ~ N(−0.39, 0.18), Table 2).
- **[98] McMillan, P. J. (2017).** The mass distribution and gravitational potential of the Milky Way.
  *MNRAS* 465, 76. Used in: `galaxy.py` (bulge and disc stellar masses, best-fitting model).
- **[99] Chrobáková, Ž., Nagy, R. & López-Corredoira, M. (2020).** Structure of the outer Galactic disc
  with Gaia DR2. *A&A* 637, A96. Used in: `galaxy.py` (exponential disc to 20 kpc with no cut-off).
- **[100] López-Corredoira, M., Allende Prieto, C., Garzón, F., et al. (2018).** Disk stars in the Milky
  Way detected beyond 25 kpc from its center. *A&A* 612, L8. Used in: `galaxy.py` (disk stars beyond
  26 kpc at 99.7% and 31 kpc at 95.4% confidence; generation extent).
- **[101] Hsu, D. C., Ford, E. B. & Terrien, R. C. (2020).** Occurrence Rates of Planets Orbiting M Stars.
  *MNRAS* 498, 2249. [DOI](https://doi.org/10.1093/mnras/staa2391). Used in: `population.py` (Table 2).
- **[102] Kunimoto, M. & Matthews, J. M. (2020).** Searching the Entirety of Kepler Data. II. Occurrence
  Rate Estimates for FGK Stars. *AJ* 159, 248. [DOI](https://doi.org/10.3847/1538-3881/ab88b0).
  Used in: `population.py` (Table 8).
- **[103] Parc, L., Bouchy, F., Venturini, J., et al. (2024).** From Super-Earths to Sub-Neptunes:
  Observational constraints and connections to theoretical models. *A&A* 688, A59.
  [DOI](https://doi.org/10.1051/0004-6361/202449911). Used in: `population.py` (rocky and volatile-rich fits).
- **[104] Berger, T. A., Huber, D., Gaidos, E., et al. (2020).** The Gaia-Kepler Stellar Properties
  Catalog. II. Planet Radius Demographics as a Function of Stellar Mass and Age. *AJ* 160, 108.
  [DOI](https://doi.org/10.3847/1538-3881/aba18a). Used in: `population.py` (instellation-dependent valley).
- **[105] Yang, J.-Y., Xie, J.-W. & Zhou, J.-L. (2020).** Occurrence and Architecture of Kepler Planetary
  Systems as Functions of Stellar Mass and Effective Temperature. *AJ* 159, 164.
  [DOI](https://doi.org/10.3847/1538-3881/ab7373). Used in: `population.py` (host incidence and multiplicity).
- **[106] Fulton, B. J., Rosenthal, L. J., Hirsch, L. A., et al. (2021).** California Legacy Survey.
  II. Occurrence of Giant Planets beyond the Ice Line. *ApJS* 255, 14.
  [DOI](https://doi.org/10.3847/1538-4365/abfcc1). Used in: `population.py` (cold giant occurrence).
- **[107] Mignon, L., Delfosse, X., Meunier, N., et al. (2025).** Radial velocity homogeneous analysis of
  M dwarfs observed with HARPS. II. Detection limits and planetary occurrence statistics. *A&A* 700,
  A146. [DOI](https://doi.org/10.1051/0004-6361/202451142). Used in: `population.py` (Table 3).
- **[108] Wisdom, J. (2008).** Tidal dissipation at arbitrary eccentricity and obliquity.
  *Icarus* 193, 637–640. [DOI](https://doi.org/10.1016/j.icarus.2007.09.002). Used in:
  `GENERATION.md` (Eq. 1: synchronous, low-eccentricity satellite heating).
- **[109] Marasco, A., Fraternali, F., van der Hulst, J. M. & Oosterloo, T. (2017).** Distribution and
  kinematics of atomic and molecular gas inside the solar circle. *A&A* 607, A106.
  [DOI](https://doi.org/10.1051/0004-6361/201731054). Used in: `GENERATION.md` (CO-traced H₂ peaks).
- **[110] Hayne, P. O., Aharonson, O. & Schörghofer, N. (2021).** Micro cold traps on the Moon.
  *Nature Astronomy* 5, 169–175. [DOI](https://doi.org/10.1038/s41550-020-1198-9). Used in:
  `GENERATION.md` (110 K lunar maximum-temperature criterion).
- **[111] Katz, R. F., Spiegelman, M. & Langmuir, C. H. (2003).** A new parameterization of hydrous
  mantle melting. *Geochemistry, Geophysics, Geosystems* 4.
  [DOI](https://doi.org/10.1029/2002GC000433). Used in: `GENERATION.md` (limitations of a fixed solidus).
- **[112] Naef, D., Latham, D. W., Mayor, M., et al. (2001).** HD 80606 b, a planet on an extremely
  elongated orbit. *A&A* 375, L27–L30. [DOI](https://doi.org/10.1051/0004-6361:20010853). Used in:
  `GENERATION.md` (observed eccentricity above the procedural cap).
- **[113] Gilbert, G. J., Petigura, E. A. & Entrican, P. M. (2025).** Planets larger than Neptune have
  elevated eccentricities. *PNAS* 122, e2405295122. [DOI](https://doi.org/10.1073/pnas.2405295122).
  Used in: `population.py` (Table 3 size-conditioned Beta fits).
- **[114] Stevenson, A. T., Haswell, C. A., Faria, J. P., et al. (2025).** RV-exoplanet eccentricities:
  Good, Beta, and Best. *MNRAS* 539, 727–754. [DOI](https://doi.org/10.1093/mnras/staf502).
  Used in: `population.py` (Eq. 18 and Table 2 detected-RV mixture).
- **[115] Reid, M. J., Menten, K. M., Brunthaler, A., et al. (2019).** Trigonometric Parallaxes of
  High-mass Star-forming Regions: Our View of the Milky Way. *ApJ* 885, 131.
  [DOI](https://doi.org/10.3847/1538-4357/ab4a11). Used in: `galaxy.py` (Table 2 spiral-arm fits).
- **[116] Li, L., Jiang, X., West, R. A., et al. (2018).** Less absorbed solar energy and more
  internal heat for Jupiter. *Nature Communications* 9, 3709.
  [DOI](https://doi.org/10.1038/s41467-018-06107-2). Used in: Sol exam (Table 1 intrinsic flux).
- **[117] Wang, X., Li, L., Jiang, X., et al. (2024).** Cassini spacecraft reveals global energy
  imbalance of Saturn. *Nature Communications* 15, 5045.
  [DOI](https://doi.org/10.1038/s41467-024-48969-9). Used in: Sol exam (orbit-averaged intrinsic flux).
- **[118] Wang, X., Li, L., Roman, M., et al. (2025).** Internal Heat Flux and Energy Imbalance
  of Uranus. *Geophysical Research Letters* 52, e2025GL115660.
  [DOI](https://doi.org/10.1029/2025GL115660). Used in: Sol exam (global intrinsic flux).
- **[119] Pearl, J. C. & Conrath, B. J. (1991).** The albedo, effective temperature, and energy
  balance of Neptune, as determined from Voyager data. *JGR* 96, 18921–18930.
  [DOI](https://doi.org/10.1029/91JA01087). Used in: Sol exam (Voyager energy budget).
- **[120] Li, L., Baines, K. H., Smith, M. A., et al. (2012).** Emitted power of Jupiter based on
  Cassini CIRS and VIMS observations. *JGR Planets* 117, E11002.
  [DOI](https://doi.org/10.1029/2012JE004191). Used in: Sol exam (emitted effective temperature).
- **[121] Li, L., Conrath, B. J., Gierasch, P. J., et al. (2010).** Saturn’s emitted power.
  *JGR Planets* 115, E11002. [DOI](https://doi.org/10.1029/2010JE003631).
  Used in: Sol exam (emitted effective temperature).
- **[122] Pearl, J. C., Conrath, B. J., Hanel, R. A., et al. (1990).** The albedo, effective
  temperature, and energy balance of Uranus, as determined from Voyager IRIS data. *Icarus* 84, 12–28.
  [DOI](https://doi.org/10.1016/0019-1035(90)90155-3). Used in: Sol exam (emitted effective temperature).
- **[123] Leconte, J., Chabrier, G., Baraffe, I. & Levrard, B. (2010).** Is tidal heating sufficient
  to explain bloated exoplanets? *A&A* 516, A64. [DOI](https://doi.org/10.1051/0004-6361/201014337).
  Used in: orbit-averaged gravitational torque eccentricity functions.
- **[124] Tyler, R. H. (2021).** On the Tidal History and Future of the Earth–Moon Orbital System.
  *PSJ* 2, 70. [DOI](https://doi.org/10.3847/PSJ/abe53f).
  Used in: Earth-order ocean dissipation anchor, not the coverage scaling.
- **[125] Leconte, J., Wu, H., Menou, K. & Murray, N. (2015).** Asynchronous rotation of Earth-mass
  planets in the habitable zone of lower-mass stars. *Science* 347, 632–635.
  [DOI](https://doi.org/10.1126/science.1258686). Used in: atmospheric thermal torque and fitted responses.
- **[126] Goldreich, P. & Peale, S. (1966).** Spin-orbit coupling in the solar system.
  *AJ* 71, 425. [DOI](https://doi.org/10.1086/109947). Used in: spin–orbit capture probability
  from energy balance at the separatrix.

## Planetesimal belts

- **[127] Sibthorpe, B., Kennedy, G. M., Wyatt, M. C., et al. (2018).** Analysis of the Herschel DEBRIS
  Sun-like star sample. *MNRAS* 475, 3046–3064. [DOI](https://doi.org/10.1093/mnras/stx3188). Used in:
  `belts.py` (every star born with a belt, Kuiper belt near the median, `Δr/r = 0.5`, 17.1% detected).
- **[128] Matrà, L., Marino, S., Kennedy, G. M., et al. (2018).** An Empirical Planetesimal Belt
  Radius–Stellar Luminosity Relation. *ApJ* 859, 72. [DOI](https://doi.org/10.3847/1538-4357/aabcc4).
  Used in: `belts.py` (73 AU at 1 L☉, `L^0.19`, 17% intrinsic scatter).
- **[129] Pitjeva, E. V. & Pitjev, N. P. (2018).** Masses of the Main Asteroid Belt and the Kuiper Belt
  from the Motions of Planets and Spacecraft. *Astronomy Letters* 44, 554–566.
  [DOI](https://doi.org/10.1134/S1063773718090050). Used in: `belts.py` (main belt 4.008×10⁻⁴ M⊕,
  Kuiper belt 1.97×10⁻² M⊕).
- **[130] Vitense, Ch., Krivov, A. V., Kobayashi, H. & Löhne, T. (2012).** An improved model of the
  Edgeworth-Kuiper debris disk. *A&A* 540, A30. [DOI](https://doi.org/10.1051/0004-6361/201118551).
  Used in: `belts.py` (Kuiper-belt dust fractional luminosity ~10⁻⁷).
- **[131] Martin, R. G. & Livio, M. (2013).** On the formation and evolution of asteroid belts and their
  potential significance for life. *MNRAS* 428, L11–L15. [DOI](https://doi.org/10.1093/mnrasl/sls003).
  Used in: `belts.py` (asteroid belts just inside a giant beyond the snow line).
- **[132] Jackson, A. P. & Wyatt, M. C. (2012).** Debris from terrestrial planet formation: the
  Moon-forming collision. *MNRAS* 425, 657–679. [DOI](https://doi.org/10.1111/j.1365-2966.2012.21546.x).
  Used in: `belts.py` (impact debris detectable for ~25 Myr).
- **[133] Genda, H., Kobayashi, H. & Kokubo, E. (2015).** Warm debris disks produced by giant impacts
  during terrestrial planet formation. *ApJ* 810, 136. [DOI](https://doi.org/10.1088/0004-637X/810/2/136).
  Used in: `belts.py` (~0.4 M⊕ ejected over the giant-impact stage).
- **[134] Lestrade, J.-F., Matthews, B. C., Kennedy, G. M., et al. (2025).** Debris disks around M
  dwarfs: The Herschel DEBRIS survey. *A&A* 694, A123. [DOI](https://doi.org/10.1051/0004-6361/202451673).
  Used in: `belts.py` (no K-to-M drop in incidence at matched depth).
- **[135] Thureau, N. D., Greaves, J. S., Matthews, B. C., et al. (2014).** An unbiased study of debris
  discs around A-type stars with Herschel. *MNRAS* 445, 2558–2573.
  [DOI](https://doi.org/10.1093/mnras/stu1864). Used in: `belts.py` (A-star detection rate like F–K).
- **[136] Andrews, S. M. & Williams, J. P. (2005).** Circumstellar Dust Disks in Taurus-Auriga: The
  Submillimeter Perspective. *ApJ* 631, 1134–1160. [DOI](https://doi.org/10.1086/432712). Used in:
  `belts.py` (1.14 dex birth-mass spread adopted by the DEBRIS model).

## Real-star ages and stellar classes

- **[137] David, T. J. & Hillenbrand, L. A. (2015).** The Ages of Early-type Stars: Strömgren Photometric
  Methods Calibrated, Validated, Tested, and Applied to Hosts and Prospective Hosts of Directly Imaged
  Exoplanets. *ApJ* 804, 146. [DOI](https://doi.org/10.1088/0004-637X/804/2/146). Used in:
  `realstars.py` (ages and masses of B–F stars, VizieR J/ApJ/804/146).
- **[138] Casagrande, L., Schönrich, R., Asplund, M., et al. (2011).** New constraints on the chemical
  evolution of the solar neighbourhood and Galactic disc(s). *A&A* 530, A138.
  [DOI](https://doi.org/10.1051/0004-6361/201016276). Used in: `realstars.py` (Geneva–Copenhagen ages
  of F/G dwarfs, VizieR J/A+A/530/A138).
- **[139] Gentile Fusillo, N. P., Tremblay, P.-E., Cukanovaite, E., et al. (2021).** A catalogue of white
  dwarfs in Gaia EDR3. *MNRAS* 508, 3877–3896. [DOI](https://doi.org/10.1093/mnras/stab2672). Used in:
  `realstars.py` (white-dwarf identification, temperature, mass and radius).
- **[140] Kirkpatrick, J. D., Gelino, C. R., Faherty, J. K., et al. (2021).** The Field Substellar Mass
  Function Based on the Full-sky 20 pc Census of 525 L, T, and Y Dwarfs. *ApJS* 253, 7.
  [DOI](https://doi.org/10.3847/1538-4365/abd107). Used in: `realstars.py` (brown-dwarf types,
  temperatures and masses).
- **[141] Pecaut, M. J. & Mamajek, E. E. (2013).** Intrinsic Colors, Temperatures, and Bolometric
  Corrections of Pre-main-sequence Stars. *ApJS* 208, 9. [DOI](https://doi.org/10.1088/0067-0049/208/1/9).
  Used in: `realstars.py` (the mean dwarf sequence, Table 5 as updated online, version 2022.04.16).
- **[142] Cummings, J. D., Kalirai, J. S., Tremblay, P.-E., Ramirez-Ruiz, E. & Choi, J. (2018).** The
  White Dwarf Initial–Final Mass Relation for Progenitor Stars from 0.85 to 7.5 M☉. *ApJ* 866, 21.
  [DOI](https://doi.org/10.3847/1538-4357/aadfd6). Used in: `stars.py` (MIST-based relation, eqs. 4–6,
  and its 0.06 M☉ scatter: the white-dwarf age floor).
- **[143] Bond, H. E., Schaefer, G. H., Gilliland, R. L., et al. (2017).** The Sirius System and Its
  Astrophysical Puzzles: Hubble Space Telescope and Ground-based Astrometry. *ApJ* 840, 70.
  [DOI](https://doi.org/10.3847/1538-4357/aa6af8). Used in: `data/real-star-ages.csv` (Sirius).
- **[144] Bond, H. E., Gilliland, R. L., Schaefer, G. H., et al. (2015).** Hubble Space Telescope
  Astrometry of the Procyon System. *ApJ* 813, 106. [DOI](https://doi.org/10.1088/0004-637X/813/2/106).
  Used in: `data/real-star-ages.csv` (Procyon).
- **[145] Rieutord, M., Reese, D. R., Mombarg, J. S. G. & Charpinet, S. (2024).** An improved
  asteroseismic age of the rapid rotator Altair from TESS data. *A&A* 687, A259.
  [DOI](https://doi.org/10.1051/0004-6361/202449833). Used in: `data/real-star-ages.csv` (Altair).
- **[146] Monnier, J. D., Che, X., Zhao, M., et al. (2012).** Resolving Vega and the Inclination
  Controversy with CHARA/MIRC. *ApJL* 761, L3. [DOI](https://doi.org/10.1088/2041-8205/761/1/L3).
  Used in: `data/real-star-ages.csv` (Vega).
- **[147] Mamajek, E. E. (2012).** On the Age and Binarity of Fomalhaut. *ApJL* 754, L20.
  [DOI](https://doi.org/10.1088/2041-8205/754/2/L20). Used in: `data/real-star-ages.csv` (Fomalhaut).
- **[148] Joyce, M. & Chaboyer, B. (2018).** Classically and Asteroseismically Constrained 1D Stellar
  Evolution Models of α Centauri A and B Using Empirical Mixing Length Calibrations. *ApJ* 864, 99.
  [DOI](https://doi.org/10.3847/1538-4357/aad464). Used in: `data/real-star-ages.csv` (α Centauri).
- **[149] Ramírez, I. & Allende Prieto, C. (2011).** Fundamental Parameters and Chemical Composition of
  Arcturus. *ApJ* 743, 135. [DOI](https://doi.org/10.1088/0004-637X/743/2/135). Used in:
  `data/real-star-ages.csv` (Arcturus).
- **[150] Torres, G., Claret, A., Pavlovski, K. & Dotter, A. (2015).** Capella (α Aurigae) Revisited: New
  Binary Orbit, Physical Properties, and Evolutionary State. *ApJ* 807, 26.
  [DOI](https://doi.org/10.1088/0004-637X/807/1/26). Used in: `data/real-star-ages.csv` (Capella).
- **[151] Torres, G., Schaefer, G. H., Monnier, J. D., et al. (2022).** The Orbits and Dynamical Masses
  of the Castor System. *ApJ* 941, 8. [DOI](https://doi.org/10.3847/1538-4357/ac9d8d). Used in:
  `data/real-star-ages.csv` (Castor).
- **[152] Jones, J., White, R. J., Boyajian, T., et al. (2015).** The Ages of A-Stars. I. Interferometric
  Observations and Age Estimates for Stars in the Ursa Major Moving Group. *ApJ* 813, 58.
  [DOI](https://doi.org/10.1088/0004-637X/813/1/58). Used in: `data/real-star-ages.csv` (Mizar).

## Temperate planet occurrence

- **[153] Bryson, S., Kunimoto, M., Kopparapu, R. K., et al. (2021).** The Occurrence of Rocky
  Habitable-zone Planets around Solar-like Stars from Kepler Data. *AJ* 161, 36.
  [DOI](https://doi.org/10.3847/1538-3881/abc418). Used in: `population.py` (conservative-HZ small-planet
  rate, Model 1 with the lower occurrence estimate).
- **[154] Kopparapu, R. K., Ramirez, R. M., SchottelKotte, J., et al. (2014).** Habitable Zones around
  Main-sequence Stars: Dependence on Planetary Mass. *ApJL* 787, L29.
  [DOI](https://doi.org/10.1088/2041-8205/787/2/L29). Used in: `population.py` (Earth-mass runaway and
  maximum greenhouse flux limits, Table 1).

## Volatile history and climate

- **[155] Haqq-Misra, J. & Hayworth, B. P. C. (2022).** An Energy Balance Model for Rapidly and
  Synchronously Rotating Terrestrial Planets. *PSJ* 3, 32. [DOI](https://doi.org/10.3847/PSJ/ac49eb).
  Software: HEXTOR 4.3.0, [DOI](https://doi.org/10.5281/zenodo.20074008), MIT licence, commit
  45da4556. Used in: `radiation.py` (OLR and albedo lookup tables), `reflectance.py` (ocean Fresnel
  table), `energy_balance.py` (ice ramp, belt albedo rule, star-locked diffusion coefficient).
- **[156] Haqq-Misra, J., Kopparapu, R. K., Batalha, N. E., Harman, C. E. & Kasting, J. F. (2016).**
  Limit Cycles Can Reduce the Width of the Habitable Zone. *ApJ* 827, 120.
  [DOI](https://doi.org/10.3847/0004-637X/827/2/120). Used in: `volatiles.py` (weathering law eq. 3,
  Earth outgassing 7.5 Tmol yr⁻¹, limit cycles).
- **[157] Marty, B. (2012).** The origins and concentrations of water, carbon, nitrogen and noble gases on
  Earth. *EPSL* 313–314, 56–66. [DOI](https://doi.org/10.1016/j.epsl.2011.10.040). Used in:
  `volatiles.py` (surface and bulk-mantle carbon and nitrogen, Table 1).
- **[158] Lodders, K. (2003).** Solar System Abundances and Condensation Temperatures of the Elements.
  *ApJ* 591, 1220–1247. [DOI](https://doi.org/10.1086/375492). Used in: `volatiles.py` (CI chondrite H,
  C, N, Table 3).
- **[159] Shields, A. L., Meadows, V. S., Bitz, C. M., et al. (2013).** The Effect of Host Star Spectral
  Energy Distribution and Ice-Albedo Feedback on the Climate of Extrasolar Planets. *Astrobiology* 13,
  715–739. [DOI](https://doi.org/10.1089/ast.2012.0961). Used in: `reflectance.py` (snow and blue-ice
  broadband albedo by host spectrum, Table 2).
- **[160] Wyatt, M. C., Kral, Q. & Sinclair, C. A. (2020).** Susceptibility of planetary atmospheres to
  mass loss and growth by planetesimal impacts: the impact shoreline. *MNRAS* 491, 782.
  [DOI](https://doi.org/10.1093/mnras/stz3052). Used in: `volatiles.py` (Shuvalov 2009 erosion and
  retention fits, eqs. 5–8; cometary volatile fraction).
- **[161] Schlichting, H. E., Sari, R. & Yalinewich, A. (2015).** Atmospheric mass loss during planet
  formation: The importance of planetesimal impacts. *Icarus* 247, 81–94.
  [DOI](https://doi.org/10.1016/j.icarus.2014.09.053). Used in: `volatiles.py` (giant-impact global loss).
- **[162] Williams, D. M. & Kasting, J. F. (1997).** Habitable Planets with High Obliquities. *Icarus*
  129, 254–267. [DOI](https://doi.org/10.1006/icar.1997.5759). Used in: `energy_balance.py` (diffusion
  coefficient and its scaling, cloud albedo), `reflectance.py` (ground albedo).
- **[163] Menou, K. (2013).** Water-trapped Worlds. *ApJ* 774, 51.
  [DOI](https://doi.org/10.1088/0004-637X/774/1/51). Used in: `volatiles.py` (night-side ice-sheet
  thickness under geothermal heat, eq. 5).
- **[164] Sleep, N. H. & Zahnle, K. (2001).** Carbon dioxide cycling and implications for climate on
  ancient Earth. *JGR Planets* 106, 1373–1399. [DOI](https://doi.org/10.1029/2000JE001247). Used in:
  `volatiles.py` (early CO₂ buried as seafloor carbonate).
- **[165] North, G. R. (1975).** Theory of Energy-Balance Climate Models. *J. Atmos. Sci.* 32, 2033–2043.
  [DOI](https://doi.org/10.1175/1520-0469(1975)032<2033:TOEBCM>2.0.CO;2). Used in: `energy_balance.py`
  (diffusive latitudinal energy balance).
- **[166] Robinson, T. D. & Catling, D. C. (2012).** An Analytic Radiative-Convective Model for Planetary
  Atmospheres. *ApJ* 757, 104. [DOI](https://doi.org/10.1088/0004-637X/757/1/104). Used in: `radiation.py`
  (air deeper than the tables on an adiabat: eqs. 6, 9–11, 27–28; α = 0.8 from the Venus fit, §4.1).
- **[167] Sneep, M. & Ubachs, W. (2005).** Direct measurement of the Rayleigh scattering cross section in
  various gases. *JQSRT* 92, 293–310. [DOI](https://doi.org/10.1016/j.jqsrt.2004.07.025). Used in:
  `radiation.py` (N₂, CO₂ cross sections at 532.2 nm, Table 2; O₂, §6).
- **[168] Meador, W. E. & Weaver, W. R. (1980).** Two-Stream Approximations to Radiative Transfer in
  Planetary Atmospheres: A Unified Description of Existing Methods and a New Improvement. *J. Atmos. Sci.*
  37, 630–643. [DOI](https://doi.org/10.1175/1520-0469(1980)037<0630:TSATRT>2.0.CO;2). Used in:
  `radiation.py` (Eddington reflectance of a conservatively scattering layer).

## Surfaces

- **[169] Hu, R., Ehlmann, B. L. & Seager, S. (2012).** Theoretical Spectra of Terrestrial Exoplanet
  Surfaces. *ApJ* 752, 7. [DOI](https://doi.org/10.1088/0004-637X/752/1/7). Used in: `reflectance.py` (the
  eight surface types and their mineral mixing ratios, Table 2; intimate mixing by single-scattering albedo,
  §III), `surface.py` (what forms each crust, §V.4).
- **[170] Kokaly, R. F., Clark, R. N., Swayze, G. A., et al. (2017).** USGS Spectral Library Version 7 Data.
  U.S. Geological Survey data release. [DOI](https://doi.org/10.5066/F7RR1WDJ); Data Series 1035,
  [DOI](https://doi.org/10.3133/ds1035). Used in: `spectra/usgs-splib07a.csv`, `tools/convert_usgs_spectra.py`
  (mineral and rock reflectance spectra).
- **[171] Hapke, B. (1981).** Bidirectional reflectance spectroscopy: 1. Theory. *JGR* 86, 3039–3054.
  [DOI](https://doi.org/10.1029/JB086iB04p03039). Used in: `reflectance.py` (diffusive reflectance and
  single-scattering albedo of isotropic scatterers).
- **[172] Mustard, J. F. & Pieters, C. M. (1989).** Photometric phase functions of common geologic minerals
  and applications to quantitative analysis of mineral mixture reflectance spectra. *JGR* 94, 13619–13634.
  [DOI](https://doi.org/10.1029/JB094iB10p13619). Used in: `reflectance.py` (mixing by single-scattering
  albedo, via Hu et al. 2012).
- **[173] Wyman, C., Sloan, P.-P. & Shirley, P. (2013).** Simple Analytic Approximations to the CIE XYZ Color
  Matching Functions. *Journal of Computer Graphics Techniques* 2(2), 1–11.
  [URL](https://jcgt.org/published/0002/02/01/). Used in: `reflectance.py` (CIE 1931 2° observer, multi-lobe
  fit, eq. 4 and Table 1).
- **[174] IEC 61966-2-1:1999.** Multimedia systems and equipment — Colour measurement and management —
  Part 2-1: Default RGB colour space — sRGB. Used in: `reflectance.py` (XYZ to sRGB matrix and transfer
  function).
- **[175] Wilde, S. A., Valley, J. W., Peck, W. H. & Graham, C. M. (2001).** Evidence from detrital zircons
  for the existence of continental crust and oceans on the Earth 4.4 Gyr ago. *Nature* 409, 175–178.
  [DOI](https://doi.org/10.1038/35051550). Used in: `volatiles.py` (Earth's 4.4 Gyr of liquid water, which
  builds its land for the cloud fit).
- **[176] Mansfield, M., Kite, E. S., Hu, R., et al. (2019).** Identifying Atmospheres on Rocky Exoplanets
  through Inferred High Albedo. *ApJ* 886, 141. [DOI](https://doi.org/10.3847/1538-4357/ab4c90). Used in:
  `surface.py` (basaltic crust from ~10% melt, ultramafic from >30%, §4.1.2).
- **[177] Gellert, R., Rieder, R., Brückner, J., et al. (2006).** Alpha Particle X-Ray Spectrometer (APXS):
  Results from Gusev crater and calibration report. *JGR Planets* 111, E02S05.
  [DOI](https://doi.org/10.1029/2005JE002555). Used in: `surface.py` (Gusev soil SO₃ 6.61 ± 0.08 wt%,
  Table 2: surface sulfur per unit bulk sulfur).
- **[178] Nittler, L. R., Starr, R. D., Weider, S. Z., et al. (2011).** The Major-Element Composition of
  Mercury's Surface from MESSENGER X-ray Spectrometry. *Science* 333, 1847–1850.
  [DOI](https://doi.org/10.1126/science.1211567). Used in: `surface.py` (Mercury surface sulfur 1.5–4 wt%,
  the check on the sulfur scale).
- **[179] Bond, J. C., O'Brien, D. P. & Lauretta, D. S. (2010).** The Compositional Diversity of
  Extrasolar Terrestrial Planets. I. In Situ Simulations. *ApJ* 715, 1050–1070.
  [DOI](https://doi.org/10.1088/0004-637X/715/2/1050). Used in: `surface.py` (graphite-rich surfaces on
  carbon-rich planets, §4).
- **[180] Peplowski, P. N., Klima, R. L., Lawrence, D. J., et al. (2016).** Remote sensing evidence for an
  ancient carbon-bearing crust on Mercury. *Nature Geoscience* 9, 273–276.
  [DOI](https://doi.org/10.1038/ngeo2669). Used in: `surface.py` (1–3 wt% more carbon in Mercury's
  low-reflectance material, as graphite).
- **[181] Lopes, R. M. C., et al. (2020).** A global geomorphologic map of
  Saturn's moon Titan. *Nature Astronomy* 4, 228–233. [DOI](https://doi.org/10.1038/s41550-019-0917-6).
  Used in: `surface.py` (organic plains 65% and dunes 17% of Titan: the tholin scale).
- **[182] King, O., Fletcher, L. N. & Ligier, N. (2022).** Compositional Mapping of Europa Using MCMC
  Modeling of Near-IR VLT/SPHERE and Galileo/NIMS Observations. *Planetary Science Journal*.
  [DOI](https://doi.org/10.3847/PSJ/ac596d). Used in: `surface.py` (hydrated salts up to 10% of Europa's
  surface: the water-ice scale).
- **[183] Weider, S. Z., et al. (2014).** Variations in the abundance of iron
  on Mercury's surface from MESSENGER X-Ray Spectrometer observations. *Icarus*.
  [DOI](https://doi.org/10.1016/j.icarus.2014.03.002). Used in: `surface.py` (1–2 wt% surface iron despite
  the largest core: bulk iron does not reach the surface).
- **[184] Douté, S., et al. (2001).** Mapping SO2 frost on Io by the modeling
  of NIMS hyperspectral images. *Planetary and Space Science* 49, 1135–1154.
  [DOI](https://doi.org/10.1016/S0032-0633(00)00133-4). Used in: `surface.py` (sulfur and SO₂ frost on Io's
  surface).

## Stellar remnants

- **[185] Mustill & Villaver (2012).** Foretellings of Ragnarök. *ApJ* 761, 121.
  [DOI](https://doi.org/10.1088/0004-637X/761/2/121). §VI and eq. 9: engulfment and expansion.
- **[186] Heger et al. (2003).** How Massive Single Stars End Their Life. *ApJ* 591, 288.
  [DOI](https://doi.org/10.1086/375341). Fig. 1 and §§II.1, III and IV.1: remnant regimes.
- **[187] Bédard et al. (2020).** On the Spectral Evolution of Hot White Dwarf Stars. I. *ApJ* 901, 93.
  [DOI](https://doi.org/10.3847/1538-4357/abafbe).
  [Montréal evolutionary sequences](https://www.astro.umontreal.ca/~bergeron/CoolingModels/).
- **[188] Kerr et al. (2015).** Limits on Planet Formation around Young Pulsars and Implications
  for Supernova Fallback Disks. *ApJL* 809, L11. [DOI](https://doi.org/10.1088/2041-8205/809/1/L11). §3.
- **[189] Koester, Gänsicke & Farihi (2014).** The frequency of planetary debris around young
  white dwarfs. *A&A* 566, A34. [DOI](https://doi.org/10.1051/0004-6361/201423691). Abstract, Conclusions.
- **[190] Blackman et al. (2021).** A Jovian analogue orbiting a white dwarf star. *Nature* 598, 272–275.
  [DOI](https://doi.org/10.1038/s41586-021-03869-6).
- **[191] Vanderburg et al. (2020).** A giant planet candidate transiting a white dwarf. *Nature* 585, 363–367.
  [DOI](https://doi.org/10.1038/s41586-020-2713-y).
- **[192] Özel & Freire (2016).** Masses, Radii, and the Equation of State of Neutron Stars.
  *ARA&A* 54, 401–440. [DOI](https://doi.org/10.1146/annurev-astro-081915-023322).
- **[193] Özel et al. (2010).** The Black Hole Mass Distribution in the Galaxy. *ApJ* 725, 1918.
  [DOI](https://doi.org/10.1088/0004-637X/725/2/1918). §IV: 7.8 M☉ fit to transient low-mass X-ray binaries.

## Planet occurrence outside the transit grids

- **[194] Nielsen et al. (2019).** The Gemini Planet Imager Exoplanet Survey: Giant Planet and Brown
  Dwarf Demographics from 10 to 100 au. *AJ* 158, 13. [DOI](https://doi.org/10.3847/1538-3881/ab16e9).
  §V.4, Table 3 and Fig. 9: companion mass, semimajor axis, host mass, and occurrence normalization.
- **[195] Giacalone & Dressing (2025).** Small and Close-in Planets are Uncommon Around A-type Stars.
  *AJ* 169, 45. [DOI](https://doi.org/10.3847/1538-3881/ad9587). Abstract and §2: TESS upper
  limits over the sub-10-day domain and survey host selection.
