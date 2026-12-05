"""Bombardment: vagrants of every size hitting a body for its system's whole age.

Leftover bodies follow a size law, the flux follows the lunar chronology, and every impact's
crater follows crater scaling. The largest crater a body can keep is about one hemisphere across
(≈ πR of surface arc; Mars's Borealis basin is that size): a bigger impactor resurfaces the whole
body instead, and the same law's large end supplies the giant impacts of the planet-forming era.

* Flux: Neukum, Ivanov & Hartmann (2001) lunar chronology, N(≥1 km) per km² on a surface of age T:
  5.44e-14·(e^(6.93T) − 1) + 8.38e-4·T. Seen from formation, that is an early term decaying with an
  e-folding of 144 Myr (leftover planetesimals) plus a constant tail.
* Calibration: the Moon carries ~43 basins ≥300 km (Fassett et al. 2012); basin-scale craters follow
  N(>D) ∝ D^-2, so impactors follow N(>L) ∝ L^-1.76 through crater scaling (D ∝ L^0.88).
* Crater scaling: Collins, Melosh & Marcus (2005), gravity regime, with the complex-crater collapse.
* Position: inner-system crater production per area runs ~1.5–2× the Moon's at Mercury (Le Feuvre &
  Wieczorek 2011): a gentle d^-0.5 falloff on the insolation-equivalent distance. The late tail's comet
  share is stirred by passing stars, so it scales with the local star density.
* Survival: a crater bigger than a hemisphere, or an impact energetic enough to shatter the body
  (Benz & Asphaug 1999), resets the surface. Warm early ice flows big basins flat (palimpsests).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .model import Basin, BasinFill, Climate, Composition
from .procgen import SeededRandom

G = 6.674e-11
M_EARTH = 5.972e24
MOON_RADIUS_KM, MOON_MASS_KG, MOON_DENSITY = 1737.4, 7.342e22, 3344.0
EARTH_ORBITAL_SPEED_KM_S = 29.78
EARTH_ESCAPE_AT_MOON_KM_S = 1.44  # Earth's escape speed at the Moon's distance

CHRONO_DECAY_GYR = 1 / 6.93
CHRONO_EARLY_TOTAL = 5.44e-14 * (math.exp(6.93 * 4.5) - 1)  # ≈ 1.90 over the Moon's 4.5 Gyr
CHRONO_TAIL_PER_GYR = 8.38e-4
LUNAR_TOTAL = CHRONO_EARLY_TOTAL + CHRONO_TAIL_PER_GYR * 4.5
LUNAR_BASINS_GE_300KM = 43
CRATER_SLOPE = 2.0
IMPACTOR_SLOPE = CRATER_SLOPE * 0.78 * 1.13  # ≈ 1.76

ASTEROID_VINF_FRACTION = 0.45  # encounter speed / orbital speed for disk vagrants (Moon: ≈13 km/s)
COMET_VINF_FRACTION = 1.2  # comets arrive on near-parabolic orbits
COMET_SHARE_OF_TAIL = 0.3  # at the solar neighbourhood
LEFTOVER_MAX_IMPACTOR_KM = 1000.0  # the size law's top end: Ceres-sized (lunar basins need ≲ 300 km)
SNOW_LINE_EQUIVALENT_AU = 3.0
MIN_BASIN_FRACTION = 0.08  # basins below 8% of the body's diameter are left to crater_density
MAX_SAMPLED_IMPACTS = 300
RESURFACING_TIMESCALE_MYR = 300.0  # at resurfacing 1 (Earth's ocean floors recycle in ~200 Myr)
LUNAR_VOLCANISM_GYR = 1.5  # the Moon flooded its basins with mare basalt for ~1.5 Gyr
VOLCANIC_MIN_RADIUS_KM = 400.0  # smaller rock never melted enough to flood basins
MARE_FLOOD_SHARE = 0.5  # the Moon's far side, under thicker crust, stayed mostly dry
ICE_WARM_GYR = 1.0  # Ganymede-sized ice shells stay soft enough to relax basins for ~1 Gyr (∝ R²)
GANYMEDE_RADIUS_KM = 2634.0
ICE_TIDAL_WARM_IO = 0.01  # tidal heating (Io = 1) that keeps an ice shell soft for good (Europa ≈ 0.014)
DISK_FLUX_EXPONENT = -0.5
# Benz & Asphaug (1999) catastrophic disruption, 3 km/s: Q*_D = Q0·(R/cm)^a + B·ρ·(R/cm)^b, erg/g.
DISRUPTION = {"rock": (3.5e7, -0.38, 0.3, 1.36), "ice": (1.6e7, -0.39, 1.2, 1.26)}


@dataclass(frozen=True, slots=True)
class Impact:
    time_myr: float  # after the system formed
    impactor_mass_kg: float
    crater_km: float  # 0 for giants (no surface to crater)
    source: str  # native, reservoir, comet
    variety: str  # R rocky, I icy
    specific_energy_j_kg: float  # impactor kinetic energy per unit target mass


ROCK_STRENGTH_PA, ICE_STRENGTH_PA = 1e7, 1e6  # fractured rock, fractured ice


def _final_crater_km(impactor_m: float, impactor_density: float, target_density: float, speed_m_s: float,
                     gravity: float, strength_pa: float = ROCK_STRENGTH_PA) -> float:
    gravity_transient = (1.161 * (impactor_density / target_density) ** (1 / 3) * impactor_m**0.78
                         * speed_m_s**0.44 * gravity**-0.22 * math.sin(math.radians(45)) ** (1 / 3))
    # Strength regime (Holsapple 1993, μ = 0.55): on small bodies the rock's strength, not gravity, stops
    # the excavation, so the smaller of the two limits wins.
    strength_transient = (impactor_m * (impactor_density / target_density) ** (1 / 3)
                          * (target_density * speed_m_s**2 / strength_pa) ** 0.275)
    transient = min(gravity_transient, strength_transient)
    simple_to_complex = 3200 * 9.8 / gravity
    final = 1.17 * transient**1.13 / simple_to_complex**0.13 if transient > simple_to_complex else 1.25 * transient
    return final / 1000


def _impactor_for_crater_m(crater_km: float, impactor_density: float, target_density: float, speed_m_s: float,
                           gravity: float, strength_pa: float = ROCK_STRENGTH_PA) -> float:
    low, high = 1.0, 3e7
    for _ in range(80):
        mid = math.sqrt(low * high)
        crater = _final_crater_km(mid, impactor_density, target_density, speed_m_s, gravity, strength_pa)
        low, high = (mid, high) if crater < crater_km else (low, mid)
    return math.sqrt(low * high)


def _diameter_m(mass_kg: float, density: float) -> float:
    return (6 * mass_kg / (math.pi * density)) ** (1 / 3)


def _moon_reference() -> tuple[float, float]:
    """Impactor diameter that digs a 300 km lunar basin, and the Moon's gravitational focusing."""
    v_inf = ASTEROID_VINF_FRACTION * EARTH_ORBITAL_SPEED_KM_S
    v_esc = math.sqrt(2 * G * MOON_MASS_KG / (MOON_RADIUS_KM * 1000)) / 1000
    speed = math.sqrt(v_inf**2 + v_esc**2 + EARTH_ESCAPE_AT_MOON_KM_S**2) * 1000
    gravity = G * MOON_MASS_KG / (MOON_RADIUS_KM * 1000) ** 2
    focusing = 1 + (v_esc**2 + EARTH_ESCAPE_AT_MOON_KM_S**2) / v_inf**2
    return _impactor_for_crater_m(300.0, 2700.0, MOON_DENSITY, speed, gravity), focusing


REFERENCE_IMPACTOR_M, MOON_FOCUSING = _moon_reference()


def chronology(age_myr: float) -> tuple[float, float]:
    """Early and tail shares of the Moon's whole-history impact count, for a body of this age."""
    gyr = age_myr / 1000
    early = CHRONO_EARLY_TOTAL * (1 - math.exp(-gyr / CHRONO_DECAY_GYR)) / LUNAR_TOTAL
    return early, CHRONO_TAIL_PER_GYR * gyr / LUNAR_TOTAL


@dataclass(frozen=True, slots=True)
class Target:
    """What the vagrants see: a body, its gravity well, and where it sits."""

    mass_kg: float
    radius_km: float
    density_kg_m3: float
    orbital_speed_km_s: float  # around the star (a moon uses its parent's)
    insolation_equivalent_au: float
    age_years: float
    stellar_density: float
    parent_escape_km_s: float = 0.0  # a moon's parent's escape speed at the moon's orbit (focusing)
    icy: bool = False  # ice crust: weaker against cratering and disruption
    # Planet-forming embryos are a separate population (runaway growth, not the collisional size law):
    # their giant impacts come from history.roll_events and enter the crater record via embryo_impact.

    @property
    def strength_pa(self) -> float:
        return ICE_STRENGTH_PA if self.icy else ROCK_STRENGTH_PA

    @property
    def gravity(self) -> float:
        return G * self.mass_kg / (self.radius_km * 1000) ** 2

    @property
    def escape_km_s(self) -> float:
        return math.sqrt(2 * G * self.mass_kg / (self.radius_km * 1000)) / 1000

    def speed_m_s(self, v_inf_km_s: float) -> float:
        return math.sqrt(v_inf_km_s**2 + self.escape_km_s**2 + self.parent_escape_km_s**2) * 1000

    def focusing(self, v_inf_km_s: float) -> float:
        return 1 + (self.escape_km_s**2 + self.parent_escape_km_s**2) / v_inf_km_s**2


def max_basin_km(radius_km: float) -> float:
    return math.pi * radius_km


def _impactor_counts(target: Target, diameter_m: float) -> tuple[float, float]:
    """Expected early and tail impacts by vagrants at least this large."""
    v_inf = ASTEROID_VINF_FRACTION * target.orbital_speed_km_s
    exposure = ((target.radius_km / MOON_RADIUS_KM) ** 2 * target.focusing(v_inf) / MOON_FOCUSING
                * LUNAR_BASINS_GE_300KM * (diameter_m / REFERENCE_IMPACTOR_M) ** -IMPACTOR_SLOPE)
    early, tail = chronology(target.age_years / 1e6)
    disk = max(target.insolation_equivalent_au, 0.05) ** DISK_FLUX_EXPONENT
    tail_mix = (1 - COMET_SHARE_OF_TAIL) * disk + COMET_SHARE_OF_TAIL * target.stellar_density
    return exposure * early * disk, exposure * tail * tail_mix


def _truncated_power_law(rng: SeededRandom, low: float, high: float) -> float:
    if high <= low:
        return low
    span = 1 - (high / low) ** -IMPACTOR_SLOPE
    return low * (1 - rng.uniform(0, 1) * span) ** (-1 / IMPACTOR_SLOPE)


def _poisson(rng: SeededRandom, mean: float) -> int:
    if mean <= 0:
        return 0
    if mean > 30:  # normal approximation keeps big means cheap
        return max(0, round(rng.gauss(mean, math.sqrt(mean))))
    limit, count, product = math.exp(-mean), 0, rng.uniform(0, 1)
    while product > limit:
        count += 1
        product *= rng.uniform(0, 1)
    return count


def sample_impacts(rng: SeededRandom, target: Target) -> tuple[Impact, ...]:
    """Every basin-scale impact by the size-law vagrants over the body's life."""
    age_myr = target.age_years / 1e6
    native_density = _native_density(target)
    v_inf = ASTEROID_VINF_FRACTION * target.orbital_speed_km_s
    smallest = _impactor_for_crater_m(MIN_BASIN_FRACTION * 2 * target.radius_km, native_density,
                                      target.density_kg_m3, target.speed_m_s(v_inf), target.gravity,
                                      target.strength_pa)
    early_n, tail_n = _impactor_counts(target, smallest)
    while early_n + tail_n > MAX_SAMPLED_IMPACTS:  # keep only the largest few hundred
        smallest *= 1.5
        early_n, tail_n = _impactor_counts(target, smallest)
    cap = LEFTOVER_MAX_IMPACTOR_KM * 1000
    if smallest >= cap:
        return ()
    comet_share = (COMET_SHARE_OF_TAIL * target.stellar_density
                   / ((1 - COMET_SHARE_OF_TAIL) + COMET_SHARE_OF_TAIL * target.stellar_density))
    impacts: list[Impact] = []
    decay_myr = CHRONO_DECAY_GYR * 1000
    for era, mean in (("early", early_n), ("tail", tail_n)):
        for _ in range(_poisson(rng, mean)):
            if era == "early":
                span = 1 - math.exp(-age_myr / decay_myr)
                time = -decay_myr * math.log(1 - rng.uniform(0, 1) * span)
                source, density, speed_inf = "native", native_density, v_inf
            else:
                time = rng.uniform(0, age_myr)
                comet = rng.uniform(0, 1) < comet_share
                source = "comet" if comet else "reservoir"
                density = 1000.0 if comet else native_density
                speed_inf = (COMET_VINF_FRACTION if comet else ASTEROID_VINF_FRACTION) * target.orbital_speed_km_s
            diameter = _truncated_power_law(rng, smallest, cap)
            mass = math.pi / 6 * density * diameter**3
            speed = target.speed_m_s(speed_inf)
            crater = _final_crater_km(diameter, density, target.density_kg_m3, speed, target.gravity,
                                      target.strength_pa)
            impacts.append(Impact(time, mass, crater, source, "I" if density < 2000 else "R",
                                  0.5 * mass * speed**2 / target.mass_kg))
    return tuple(sorted(impacts, key=lambda i: i.time_myr))


def _native_density(target: Target) -> float:
    return 2700.0 if target.insolation_equivalent_au < SNOW_LINE_EQUIVALENT_AU else 1200.0


def embryo_impact(target: Target, mass_kg: float, time_myr: float) -> Impact:
    """A giant impact (history.py) as a crater: most reset the surface, the smaller ones leave a Borealis."""
    density = _native_density(target)
    speed = target.speed_m_s(ASTEROID_VINF_FRACTION * target.orbital_speed_km_s)
    crater = _final_crater_km(_diameter_m(mass_kg, density), density, target.density_kg_m3, speed, target.gravity,
                              target.strength_pa)
    return Impact(time_myr, mass_kg, crater, "native", "R", 0.5 * mass_kg * speed**2 / target.mass_kg)


def disruption_energy_j_kg(target: Target) -> float:
    q0, a, b_coef, b = DISRUPTION["ice" if target.icy else "rock"]
    radius_cm = target.radius_km * 1e5
    return (q0 * radius_cm**a + b_coef * target.density_kg_m3 / 1000 * radius_cm**b) * 1e-4


def is_global_reset(impact: Impact, target: Target) -> bool:
    """A crater past a hemisphere, or a shattering blow (small bodies reach that first)."""
    return (impact.crater_km >= max_basin_km(target.radius_km)
            or impact.specific_energy_j_kg >= disruption_energy_j_kg(target))


def volcanic_lifetime_myr(radius_km: float, tidal_heating_io: float, icy: bool) -> float:
    """How long a body keeps flooding basins with magma: scales with size (the Moon: ~1.5 Gyr)."""
    if icy or radius_km < VOLCANIC_MIN_RADIUS_KM:
        return 0.0
    if tidal_heating_io >= 0.3:
        return math.inf
    return LUNAR_VOLCANISM_GYR * 1000 * radius_km / MOON_RADIUS_KM


def _latitude_temperature(climate: Climate, latitude_deg: float) -> float:
    if climate.profile_axis != "latitude":
        return climate.surface_temperature_k
    angles, temps = climate.profile_deg, climate.profile_k
    lat = abs(latitude_deg)
    for i in range(len(angles) - 1):
        if angles[i] <= lat <= angles[i + 1]:
            t = (lat - angles[i]) / (angles[i + 1] - angles[i])
            return temps[i] + t * (temps[i + 1] - temps[i])
    return temps[-1]


def _fill(rng: SeededRandom, *, latitude_deg: float, formed_myr: float, climate: Climate, composition: Composition,
          volcanic_myr: float, freeze_k: float) -> BasinFill:
    if climate.melt_fraction > 0:
        return "lava"
    temperature = _latitude_temperature(climate, latitude_deg)
    if climate.ocean_fraction > 0.01:  # basins are the lowest ground: seas form there first
        return "ice" if temperature < freeze_k else "water"
    if climate.ice_cover_fraction > 0.01 or composition.ice >= 0.3:
        return "ice"
    if formed_myr < volcanic_myr and rng.uniform(0, 1) < MARE_FLOOD_SHARE * (1 - formed_myr / volcanic_myr):
        return "magma"
    return "none"


@dataclass(frozen=True, slots=True)
class CraterRecord:
    basins: tuple[Basin, ...]
    crater_density: float
    last_global_reset_myr: float | None


def crater_record(
    rng: SeededRandom, target: Target, impacts: tuple[Impact, ...], *, climate: Climate, composition: Composition,
    resurfacing: float, tidal_heating_io: float, surface_pressure_bar: float, freeze_k: float,
    reset_myr: float | None = None,
) -> CraterRecord:
    """What survives today: basins after the last global reset (an impact, or `reset_myr` from outside,
    e.g. a captured moon's tidal melt), thinned by resurfacing, then filled."""
    age_myr = target.age_years / 1e6
    resets = [i.time_myr for i in impacts if is_global_reset(i, target)] + ([reset_myr] if reset_myr is not None else [])
    clock_start = max(resets, default=0.0)
    resurfacing_myr = RESURFACING_TIMESCALE_MYR / resurfacing if resurfacing > 1e-3 else math.inf
    icy = composition.ice >= 0.3
    volcanic = volcanic_lifetime_myr(target.radius_km, tidal_heating_io, icy)
    ice_warm_myr = (0.0 if not icy else math.inf if tidal_heating_io >= ICE_TIDAL_WARM_IO
                    else ICE_WARM_GYR * 1000 * (target.radius_km / GANYMEDE_RADIUS_KM) ** 2)
    basins: list[Basin] = []
    for impact in impacts:
        if impact.time_myr < clock_start or is_global_reset(impact, target):
            continue
        age = age_myr - impact.time_myr
        if rng.uniform(0, 1) > math.exp(-age / resurfacing_myr):
            continue
        latitude = math.degrees(math.asin(rng.uniform(-1, 1)))
        rings = 1 if impact.crater_km < 300 else min(4, 1 + int(math.log2(impact.crater_km / 300)))
        basins.append(Basin(latitude, rng.uniform(0, 360), impact.crater_km, age,
                            _fill(rng, latitude_deg=latitude, formed_myr=impact.time_myr, climate=climate,
                                  composition=composition, volcanic_myr=volcanic, freeze_k=freeze_k), rings,
                            relaxed=impact.time_myr < ice_warm_myr))
    basins.sort(key=lambda b: -b.diameter_km)
    return CraterRecord(tuple(basins[:8]), _crater_density(target, clock_start, resurfacing_myr, surface_pressure_bar),
                        age_myr - clock_start if resets else None)


def _crater_density(target: Target, clock_start_myr: float, resurfacing_myr: float, pressure_bar: float) -> float:
    """Retained craters relative to the Moon's whole-history count (the Moon itself → ~0.86, near
    saturation), from the same exposure law as basins; thick air screens and erodes small craters."""
    age_myr = target.age_years / 1e6
    steps, retained = 60, 0.0
    for k in range(steps):
        t0, t1 = age_myr * k / steps, age_myr * (k + 1) / steps
        if t1 <= clock_start_myr:
            continue
        e0, l0 = chronology(t0)
        e1, l1 = chronology(t1)
        survival = math.exp(-(age_myr - 0.5 * (t0 + t1)) / resurfacing_myr)
        retained += ((e1 - e0) + (l1 - l0)) * survival
    v_inf = ASTEROID_VINF_FRACTION * target.orbital_speed_km_s
    exposure = (target.focusing(v_inf) / MOON_FOCUSING
                * max(target.insolation_equivalent_au, 0.05) ** DISK_FLUX_EXPONENT)
    return (1 - math.exp(-2.0 * retained * exposure)) * math.exp(-3 * pressure_bar)
