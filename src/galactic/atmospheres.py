"""Which solid planets keep an atmosphere, and what kind.

Two literature gates run before solar's Sol-calibrated rules (procgen.determine_atmosphere_type):

1. Cosmic shoreline (Zahnle & Catling 2017): bodies keep atmospheres when the cumulative XUV they
   received is below a line I_xuv ∝ v_esc⁴. The line is drawn by eye through the Solar System;
   Mars sits on it, Ganymede and Callisto just outside, Titan and Triton inside. I_xuv scales with
   the host as I · (L/L☉)^-0.6 (their eq. 27): M dwarfs' long active youth erodes more.
2. Runaway greenhouse (Kopparapu et al. 2013, erratum Table 3): a planet that keeps an atmosphere
   above the runaway limit loses its water and ends up Venus-like (thick CO2).
3. Oxygen, for rocky planets in the habitable zone:
   * abiotic (Luger & Barnes 2015): around M dwarfs, the star's long, bright pre-main-sequence phase
     boils off oceans; hydrogen escapes and tens to hundreds of bars of O2 stay behind, on a dry world;
   * biotic: an ocean world whose life evolves oxygenic photosynthesis, once it is old enough. How
     often life gets there is unconstrained by any data (Kepler gives only η⊕), so it is a design
     knob. Earth took ~2.2 Gyr after forming to oxygenate (Great Oxidation Event 2.33 Ga, near-modern
     levels ~0.6 Ga; Lyons, Reinhard & Planavsky 2014).
"""

from __future__ import annotations

import math

from . import procgen as pg
from .procgen import SeededRandom

SHORELINE_V0_KM_S = 6.2  # I_xuv = (v_esc / v0)^4 on the shoreline, Earth units
SHORELINE_SHARPNESS = 2.0  # P(retain) = 1 / (1 + (I_xuv / I_shore)^k): 50% on the line, ~10% at 3×

# Kopparapu et al. (2013, ApJ 770:82 erratum), Table 3: S_eff = S☉ + a·T + b·T² + c·T³ + d·T⁴, T = Teff − 5780 K.
RUNAWAY_GREENHOUSE = (1.0385, 1.2456e-4, 1.4612e-8, -7.6345e-12, -1.7511e-15)
MAXIMUM_GREENHOUSE = (0.3507, 5.9578e-5, 1.6707e-9, -3.0058e-12, -5.1925e-16)

OXYGENIC_LIFE_CHANCE = 0.5  # design knob: a habitable-zone ocean world's chance of oxygenic life
OXYGENATION_DELAY_GYR = (1.5, 4.0)  # log-uniform delay from formation to an oxygenated atmosphere (Earth 2.2)
ABIOTIC_O2_CHANCE = 0.3  # M-dwarf habitable-zone planets that lost enough water to keep an O2 atmosphere
M_DWARF_MAX_TEFF_K = 3900.0
OXYGEN_PLANET_TYPES = frozenset({"TE", "SE"})


def habitable_flux(star_temperature_k: float, coefficients: tuple[float, ...]) -> float:
    """Stellar flux (Earth = 1) at an HZ limit; the fit is valid for 2600–7200 K, so clamp to it."""
    t = min(7200.0, max(2600.0, star_temperature_k)) - 5780.0
    s, a, b, c, d = coefficients
    return s + a * t + b * t**2 + c * t**3 + d * t**4


def retention_probability(insolation_earth: float, escape_velocity_km_s: float, luminosity_solar: float) -> float:
    cumulative_xuv = insolation_earth * luminosity_solar**-0.6
    shoreline = (escape_velocity_km_s / SHORELINE_V0_KM_S) ** 4
    return 1 / (1 + (cumulative_xuv / shoreline) ** SHORELINE_SHARPNESS)


def solid_atmosphere_type(
    rng: SeededRandom, *, planet_type: str, insolation_earth: float, star_temperature_k: float,
    luminosity_solar: float, escape_velocity_km_s: float, equilibrium_temperature_k: float,
    insolation_equivalent_au: float, star_class: str, water_coverage: float, age_years: float,
) -> str:
    if rng.uniform(0, 1) >= retention_probability(insolation_earth, escape_velocity_km_s, luminosity_solar):
        return "NONE"
    if equilibrium_temperature_k <= 1000 and insolation_earth > habitable_flux(star_temperature_k, RUNAWAY_GREENHOUSE):
        return "CO2_THICK"  # water lost to the runaway greenhouse; outgassed CO2 accumulates
    oxygen = oxygen_atmosphere(rng, planet_type=planet_type, insolation_earth=insolation_earth,
                               star_temperature_k=star_temperature_k, water_coverage=water_coverage, age_years=age_years)
    if oxygen:
        return oxygen
    return pg.determine_atmosphere_type(rng, planet_type, insolation_equivalent_au, escape_velocity_km_s,
                                        equilibrium_temperature_k, star_class)


def oxygen_atmosphere(rng: SeededRandom, *, planet_type: str, insolation_earth: float, star_temperature_k: float,
                      water_coverage: float, age_years: float) -> str | None:
    """O2 (abiotic, dry) or N2_O2 (biotic, ocean world), or None to fall through to the other rules."""
    if planet_type not in OXYGEN_PLANET_TYPES or not in_habitable_zone(insolation_earth, star_temperature_k):
        return None
    if star_temperature_k < M_DWARF_MAX_TEFF_K and rng.uniform(0, 1) < ABIOTIC_O2_CHANCE:
        return "O2"
    if water_coverage <= 0.01 or rng.uniform(0, 1) >= OXYGENIC_LIFE_CHANCE:
        return None
    low, high = OXYGENATION_DELAY_GYR
    delay = math.exp(rng.uniform(math.log(low), math.log(high)))
    return "N2_O2" if age_years / 1e9 > delay else None


def in_habitable_zone(insolation_earth: float, star_temperature_k: float) -> bool:
    return (habitable_flux(star_temperature_k, MAXIMUM_GREENHOUSE) <= insolation_earth
            <= habitable_flux(star_temperature_k, RUNAWAY_GREENHOUSE))

