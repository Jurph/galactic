"""Which solid planets keep an atmosphere, and what kind.

Rocky (TE, SE) planets take their air from a volatile history (volatiles.py); these rules serve the other
solid bodies. Two literature gates run before solar's Sol-calibrated rules (procgen.determine_atmosphere_type):

1. Cosmic shoreline (Zahnle & Catling 2017): bodies keep atmospheres when the cumulative XUV they
   received is below a line I_xuv ∝ v_esc⁴. The line is drawn by eye through the Solar System;
   Mars sits on it, Ganymede and Callisto just outside, Titan and Triton inside. I_xuv scales with
   the host as I · (L/L☉)^-0.6 (their eq. 27): M dwarfs' long active youth erodes more.
2. Runaway greenhouse (Kopparapu et al. 2013, erratum Table 3): a planet that keeps an atmosphere
   above the runaway limit loses its water and ends up Venus-like (thick CO2).

The biosphere layer (generate._volatile_history) draws oxygenic life here: an ocean world whose life
evolves oxygenic photosynthesis once its water has been liquid long enough. How often life gets there is
unconstrained by any data, so it is a design knob, and the layer is off unless the viewer turns it on.
Earth took ~2 Gyr from its first oceans to oxygenate (Great Oxidation Event 2.33 Ga, near-modern levels
~0.6 Ga; Lyons, Reinhard & Planavsky 2014).
"""

from __future__ import annotations

from . import procgen as pg
from .procgen import SeededRandom

SHORELINE_V0_KM_S = 6.2  # I_xuv = (v_esc / v0)^4 on the shoreline, Earth units
SHORELINE_SHARPNESS = 2.0  # P(retain) = 1 / (1 + (I_xuv / I_shore)^k): 50% on the line, ~10% at 3×

# Kopparapu et al. (2013, ApJ 770:82 erratum), Table 3: S_eff = S☉ + a·T + b·T² + c·T³ + d·T⁴, T = Teff − 5780 K.
RUNAWAY_GREENHOUSE = (1.0385, 1.2456e-4, 1.4612e-8, -7.6345e-12, -1.7511e-15)
MAXIMUM_GREENHOUSE = (0.3507, 5.9578e-5, 1.6707e-9, -3.0058e-12, -5.1925e-16)

# The biosphere layer's design knobs (not measured): chance that a world with lasting liquid water evolves
# oxygenic photosynthesis, and the log-uniform delay from lasting liquid water to an oxygenated air.
OXYGENIC_LIFE_CHANCE = 0.5
OXYGENATION_DELAY_GYR = (1.5, 4.0)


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
    insolation_equivalent_au: float, star_class: str,
) -> str:
    if rng.uniform(0, 1) >= retention_probability(insolation_earth, escape_velocity_km_s, luminosity_solar):
        return "NONE"
    if equilibrium_temperature_k <= 1000 and insolation_earth > habitable_flux(star_temperature_k, RUNAWAY_GREENHOUSE):
        return "CO2_THICK"  # water lost to the runaway greenhouse; outgassed CO2 accumulates
    return pg.determine_atmosphere_type(rng, planet_type, insolation_equivalent_au, escape_velocity_km_s,
                                        equilibrium_temperature_k, star_class)

