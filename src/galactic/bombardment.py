"""The vagrant reservoir: every wanderer that passes a body over its system's whole age, and what it does.

One flux, four sources: native leftovers early, then the local belt, comets and interstellar bodies in
the tail. Each outcome is a pass inside some radius, times an efficiency: inside the body's radius it
hits (craters, resets), inside the Hill sphere a slow one can be caught (captures), inside the Roche
limit it can be shredded and its debris kept (partial captures). Moons are stripped only by massive
wanderers (passing stars, rogue planets), which are counted from their space density.

* Flux: Neukum, Ivanov & Hartmann (2001) lunar chronology, N(≥1 km) per km² on a surface of age T:
  5.44e-14·(e^(6.93T) − 1) + 8.38e-4·T. Seen from formation, that is an early term decaying with an
  e-folding of 144 Myr (leftover planetesimals) plus a constant tail.
* Calibration: the Moon carries ~43 basins ≥300 km (Fassett et al. 2012); basin-scale craters follow
  N(>D) ∝ D^-2, so vagrants follow N(>L) ∝ L^-1.76 through crater scaling (D ∝ L^0.88). The top end is
  Ceres-sized inside the snow line and Pluto-sized beyond it.
* Crater scaling: Collins, Melosh & Marcus (2005) gravity regime and Holsapple (1993) strength regime.
* Position: inner-system crater production per area runs ~1.5–2× the Moon's at Mercury (Le Feuvre &
  Wieczorek 2011): a gentle d^-0.5 falloff on the insolation-equivalent distance. Comets and
  interstellar bodies are stirred in by passing stars, so they scale with the local star density.
* Survival: a crater bigger than a hemisphere, or an impact energetic enough to shatter the body
  (Benz & Asphaug 1999), resets the surface. Warm early ice flows big basins flat (palimpsests).
"""

from __future__ import annotations

import heapq
import math
from collections.abc import Callable, Iterator
from dataclasses import dataclass

from .model import Basin, BasinFill, CaptureOrbit, Climate, Composition
from .orbits import SATELLITE_HILL_FRACTION, roche_limit_planet_radii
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
INTERSTELLAR_VINF_KM_S = 26.0  # 'Oumuamua arrived at 26 km/s, Borisov at 32
COMET_SHARE_OF_TAIL = 0.3  # at the solar neighbourhood
INTERSTELLAR_SHARE_OF_TAIL = 0.01  # ≈0.1 au⁻³ 'Oumuamua-class bodies (Do, Tucker & Tonry 2018), all small
INNER_MAX_VAGRANT_KM = 1000.0  # Ceres
OUTER_MAX_VAGRANT_KM = 3000.0  # Pluto, Eris, Triton: the primordial Kuiper belt held thousands
INTERSTELLAR_MAX_VAGRANT_KM = 10.0
SNOW_LINE_EQUIVALENT_AU = 3.0
# Composition (moon variety) by reservoir: R rocky, M metallic, O carbonaceous/organic, I icy.
RESERVOIR_VARIETIES = {
    "inner": {"R": 0.6, "M": 0.15, "O": 0.25},  # asteroid-belt-like: S, M and C types
    "outer": {"I": 0.65, "O": 0.25, "R": 0.1},  # Kuiper-belt and scattered-disk bodies
    "interstellar": {"I": 0.4, "R": 0.3, "O": 0.2, "M": 0.1},
}
CROSS_SNOW_LINE_SHARE = 0.15  # local reservoirs carry some bodies scattered from the other side
VARIETY_DENSITY = {"R": 2700.0, "M": 5300.0, "O": 1700.0, "I": 1000.0}
# The old rare-encounter normalization is an uncalibrated prior, not a measured binary fraction.
# Apply it to the non-colliding encounter annulus; speed suitability is computed separately.
BINARY_EXCHANGE_SCALE = 1.86e-9
BINARY_COMPANION_MASS_RATIO = 3.0  # representative Triton exchange case, not a population fit
BINARY_SEPARATION_DIAMETERS = 5.0
MASSIVE_CAPTURE_MIN_KG = 1e22  # separate the large-binary population from ordinary irregulars
_MASSIVE_CAPTURE_MAX_KG = 3e22
_COLD_BINARY_EPOCH_MYR = 100.0
_KUIPER_BINARY_FRACTION = 42 / 198  # HST SSOLS (2024), doi:10.3847/PSJ/ad3f19, systems not components
# Vokrouhlický et al. (2008), Table 1 run 1 and §2.3. Post-crossing Solar disk used as a proxy
# for cold-disk exposure; Hill entries include repeat passes and are not an observed cold-phase rate.
_NEPTUNE_HILL_ENTRIES_PER_SYSTEM = 615_985 / 3_583
_REFERENCE_DISK_MASS_KG = 12.4 * M_EARTH
_DISK_BREAK_MASS_KG = math.pi / 6 * 2_000 * 50_000**3
_DISK_LARGE_DIAMETER_SLOPE, _DISK_SMALL_DIAMETER_SLOPE = 4.5, 2.8
_COLD_BINARY_SPEED_FRACTION = 0.05  # dynamically cold disk prior, not a measured velocity dispersion
# Massive wanderers that can strip moons: field stars (0.1 pc⁻³ near the Sun) and free-floating
# planets (~20 Earth-mass rogues per star; Sumi et al. 2023), passing at ~40 km/s.
STARS_PER_CUBIC_PC = 0.1
ROGUE_PLANETS_PER_STAR = 20.0
FLYBY_SPEED_KM_S = 40.0
PC_KM = 3.086e13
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
    source: str  # native, reservoir, comet, interstellar
    variety: str  # R rocky, M metallic, O carbonaceous, I icy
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
    # Disk-born vagrants per unit area at a given insolation-equivalent distance follow the disk's surface
    # density Σ ∝ M_disk/(R_disk·d). With M_disk ∝ M★ and disk radii growing sublinearly, R_disk ∝ M★^0.7
    # (Andrews 2020; both exponents uncertain), at d ∝ √L that is M★^0.3/√L (Sol = 1). The pass rate goes
    # as ΣΩ but clearing takes ∝ 1/Ω, so the lifetime count follows Σ alone. Comet clouds scale the same.
    reservoir_scale: float = 1.0
    inside_disk: bool = True  # beyond the disk edge only comets and interstellar bodies pass
    # The local belt and the comet-feeding outer belt, each relative to Sol's (belts.BeltSupply): a system
    # without an asteroid-type belt sends its inner bodies no local-belt vagrants after the early era.
    local_supply: float = 1.0
    comet_supply: float = 1.0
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


@dataclass(frozen=True, slots=True)
class Source:
    """One stream of wanderers past a body."""

    name: str  # native, reservoir, comet, interstellar
    early: bool  # leftover planetesimals decay with the chronology; the tail is steady
    share: float  # of the Moon-calibrated flux, at this body
    v_inf_km_s: float
    largest_m: float
    varieties: dict[str, float]


def _local_varieties(local: str) -> dict[str, float]:
    other = "inner" if local == "outer" else "outer"
    mix: dict[str, float] = {}
    for reservoir, weight in ((local, 1 - CROSS_SNOW_LINE_SHARE), (other, CROSS_SNOW_LINE_SHARE)):
        for variety, share in RESERVOIR_VARIETIES[reservoir].items():
            mix[variety] = mix.get(variety, 0.0) + weight * share
    return mix


def sources(target: Target) -> tuple[Source, ...]:
    early, tail = chronology(target.age_years / 1e6)
    disk = max(target.insolation_equivalent_au, 0.05) ** DISK_FLUX_EXPONENT
    local = "outer" if target.insolation_equivalent_au >= SNOW_LINE_EQUIVALENT_AU else "inner"
    local_cap = (OUTER_MAX_VAGRANT_KM if local == "outer" else INNER_MAX_VAGRANT_KM) * 1000
    disk_speed = ASTEROID_VINF_FRACTION * target.orbital_speed_km_s
    stirred = target.stellar_density
    star = target.reservoir_scale
    disk_born = disk * star if target.inside_disk else 0.0
    return (
        Source("native", True, early * disk_born, disk_speed, local_cap, _local_varieties(local)),
        Source("reservoir", False, tail * (1 - COMET_SHARE_OF_TAIL - INTERSTELLAR_SHARE_OF_TAIL) * disk_born
               * target.local_supply, disk_speed, local_cap, _local_varieties(local)),
        Source("comet", False, tail * COMET_SHARE_OF_TAIL * stirred * star * target.comet_supply,
               COMET_VINF_FRACTION * target.orbital_speed_km_s, OUTER_MAX_VAGRANT_KM * 1000, RESERVOIR_VARIETIES["outer"]),
        Source("interstellar", False, tail * INTERSTELLAR_SHARE_OF_TAIL * stirred, INTERSTELLAR_VINF_KM_S,
               INTERSTELLAR_MAX_VAGRANT_KM * 1000, RESERVOIR_VARIETIES["interstellar"]),
    )


def _passes(target: Target, source: Source, pass_radius_km: float, smallest_m: float, largest_m: float) -> float:
    """Expected passes inside this radius by vagrants between these sizes, from one source."""
    cap = min(largest_m, source.largest_m)
    if smallest_m >= cap:
        return 0.0
    escape_sq = 2 * G * target.mass_kg / (pass_radius_km * 1000) / 1e6 + target.parent_escape_km_s**2
    focusing = 1 + escape_sq / source.v_inf_km_s**2
    sizes = (smallest_m / REFERENCE_IMPACTOR_M) ** -IMPACTOR_SLOPE - (cap / REFERENCE_IMPACTOR_M) ** -IMPACTOR_SLOPE
    return ((pass_radius_km / MOON_RADIUS_KM) ** 2 * focusing / MOON_FOCUSING * LUNAR_BASINS_GE_300KM
            * sizes * source.share)


@dataclass(frozen=True, slots=True)
class Encounter:
    time_myr: float  # after the system formed
    diameter_m: float
    mass_kg: float
    source: str
    variety: str
    v_inf_km_s: float


def expected_passes(target: Target, *, pass_radius_km: float, smallest_m: float, largest_m: float = math.inf,
                    efficiency: Callable[[float], float] = lambda v_inf: 1.0) -> float:
    return sum(_passes(target, s, pass_radius_km, smallest_m, largest_m) * efficiency(s.v_inf_km_s)
               for s in sources(target))


def sample_encounters(
    rng: SeededRandom, target: Target, *, pass_radius_km: float, smallest_m: float, largest_m: float = math.inf,
    efficiency: Callable[[float], float] = lambda v_inf: 1.0,
) -> tuple[Encounter, ...]:
    """Draw the vagrants that pass inside `pass_radius_km` and, with `efficiency(v∞)`, do something there."""
    age_myr = target.age_years / 1e6
    decay_myr = CHRONO_DECAY_GYR * 1000
    encounters: list[Encounter] = []
    for source in sources(target):
        mean = _passes(target, source, pass_radius_km, smallest_m, largest_m) * efficiency(source.v_inf_km_s)
        for _ in range(_poisson(rng, mean)):
            time = _encounter_time(rng, source, age_myr)
            diameter = _truncated_power_law(rng, smallest_m, min(largest_m, source.largest_m))
            variety = weighted_choice(rng, source.varieties)
            encounters.append(Encounter(time, diameter, math.pi / 6 * VARIETY_DENSITY[variety] * diameter**3,
                                        source.name, variety, source.v_inf_km_s))
    return tuple(sorted(encounters, key=lambda e: e.time_myr))


def _binary_capture_orbit(
    mu: float, approach_km: float, v_inf: float, kick: tuple[float, float, float],
    inner_km: float, outer_km: float,
) -> CaptureOrbit | None:
    """Impulse at the incoming periapsis; kick components are radial, tangential, and normal."""
    if not inner_km < approach_km < outer_km:
        return None
    radial, tangential, normal = kick
    transverse_sq = (math.sqrt(v_inf**2 + 2 * mu / approach_km) + tangential)**2 + normal**2
    inverse_axis = 2 / approach_km - (radial**2 + transverse_sq) / mu
    if inverse_axis <= 0:
        return None
    semilatus_rectum = approach_km**2 * transverse_sq / mu
    eccentricity = math.sqrt(max(0.0, 1 - semilatus_rectum * inverse_axis))
    if semilatus_rectum / (1 + eccentricity) <= inner_km or (1 + eccentricity) >= outer_km * inverse_axis:
        return None
    return CaptureOrbit(1 / inverse_axis, eccentricity)


@dataclass(frozen=True, slots=True)
class _ExchangeWindow:
    target: Target
    outer: float
    lo: float
    hi: float
    roche: float
    mean_speed: float

    @property
    def mu(self) -> float:
        return G * self.target.mass_kg / 1e9

    def cross_sections(self) -> tuple[float, float]:
        width = self.hi - self.lo
        return width * (self.hi + self.lo), width * 2 * self.mu / self.mean_speed**2

    def attempt(self, rng: SeededRandom, diameter: float, mass: float,
                geometric: float, weighted: float) -> tuple[float, CaptureOrbit | None]:
        energy = -math.log1p(-rng.uniform(0, 1))
        if rng.uniform(0, weighted) < geometric:
            energy -= math.log1p(-rng.uniform(0, 1))
            approach = math.sqrt(rng.uniform(self.lo**2, self.hi**2))
        else:
            approach = rng.uniform(self.lo, self.hi)
        v_inf = self.mean_speed * math.sqrt(math.pi * energy / 4)
        ratio = BINARY_COMPANION_MASS_RATIO
        separation = BINARY_SEPARATION_DIAMETERS * diameter / 1000
        recoil = ratio / (1 + ratio) * math.sqrt(G * (1 + ratio) * mass / (1e9 * separation))
        along = rng.uniform(-1, 1)
        azimuth = rng.uniform(0, math.tau)
        across = recoil * math.sqrt(1 - along**2)
        kick = (across * math.cos(azimuth), recoil * along, across * math.sin(azimuth))
        inner = max(self.roche, self.target.radius_km + diameter / 2000)
        return v_inf, _binary_capture_orbit(self.mu, approach, v_inf, kick, inner, self.outer)


def _exchange_window(target: Target, outer: float, density: float, min_diameter: float,
                     mean_speed: float) -> _ExchangeWindow | None:
    # Fixed relative separation and companion mass make the breakup distance independent of
    # the incoming component's mass at a given density.
    breakup = (BINARY_SEPARATION_DIAMETERS / 1000
               * (6 * target.mass_kg / (math.pi * density * (1 + BINARY_COMPANION_MASS_RATIO)))**(1 / 3))
    hi = min(breakup, outer)
    roche = roche_limit_planet_radii(target.density_kg_m3, density) * target.radius_km
    lo = max(roche, target.radius_km + min_diameter / 2000)
    return _ExchangeWindow(target, outer, lo, hi, roche, mean_speed) if hi > lo else None


def _diameter_for_mass(mass: float, density: float) -> float:
    return (6 * mass / (math.pi * density))**(1 / 3)


def sample_binary_captures(
    rng: SeededRandom, target: Target, *, hill_radius_km: float, min_mass_kg: float, max_mass_kg: float,
) -> Iterator[tuple[Encounter, CaptureOrbit]]:
    """Sample ordinary irregulars from the background flyby reservoir, not the early binary episode."""
    outer = SATELLITE_HILL_FRACTION * hill_radius_km
    age_myr = target.age_years / 1e6
    max_mass_kg = min(max_mass_kg, MASSIVE_CAPTURE_MIN_KG)
    for source in sources(target):
        if not source.share:
            continue
        mean_speed = source.v_inf_km_s
        for variety, fraction in source.varieties.items():
            density = VARIETY_DENSITY[variety]
            min_diameter = _diameter_for_mass(min_mass_kg, density)
            max_diameter = min(source.largest_m, _diameter_for_mass(max_mass_kg, density))
            if max_diameter <= min_diameter:
                continue
            window = _exchange_window(target, outer, density, min_diameter, mean_speed)
            if window is None:
                continue
            # For Maxwellian speeds, encounter flux weights the geometric term by v and the
            # focused term by 1/v. E[1/v] / (1/E[v]) = 4/pi. Periapsis is uniform in q² or q,
            # respectively, for the two terms of the focused cross section.
            geometric, focused = window.cross_sections()
            weighted = geometric + (4 / math.pi) * focused
            passes = (_passes(target, source, window.hi, min_diameter, max_diameter)
                      - _passes(target, source, window.lo, min_diameter, max_diameter))
            mean = passes * weighted / (geometric + focused) * fraction * BINARY_EXCHANGE_SCALE
            for _ in range(_poisson(rng, mean)):
                diameter = _truncated_power_law(rng, min_diameter, max_diameter)
                mass = math.pi / 6 * density * diameter**3
                v_inf, orbit = window.attempt(rng, diameter, mass, geometric, weighted)
                if orbit is not None:
                    yield Encounter(_encounter_time(rng, source, age_myr), diameter, mass,
                                    source.name, variety, v_inf), orbit


def _primordial_hill_passes(min_component_mass: float, max_component_mass: float) -> float:
    """Reference-episode Hill entries by binaries in the given component mass interval."""
    large, small = _DISK_LARGE_DIAMETER_SLOPE, _DISK_SMALL_DIAMETER_SLOPE
    # Equation (6) of Vokrouhlický et al. normalizes the number above the size break.
    above_break = (_REFERENCE_DISK_MASS_KG / _DISK_BREAK_MASS_KG
                   * (large - 4) * (4 - small) / ((large - 1) * (large - small)))
    mass_ratio = (1 + BINARY_COMPANION_MASS_RATIO) / _DISK_BREAK_MASS_KG
    exponent = (1 - large) / 3
    disk_systems = above_break * ((min_component_mass * mass_ratio)**exponent
                                  - (max_component_mass * mass_ratio)**exponent)
    return disk_systems * _KUIPER_BINARY_FRACTION * _NEPTUNE_HILL_ENTRIES_PER_SYSTEM


def sample_primordial_exchanges(
    rng: SeededRandom, target: Target, *, hill_radius_km: float,
) -> Iterator[tuple[Encounter, CaptureOrbit]]:
    """Sample large binary encounters during one cold-disk episode of an eligible ice giant."""
    if not target.inside_disk or target.insolation_equivalent_au < SNOW_LINE_EQUIVALENT_AU:
        return
    epoch_myr = min(_COLD_BINARY_EPOCH_MYR, target.age_years / 1e6)
    outer = SATELLITE_HILL_FRACTION * hill_radius_km
    mean_speed = target.orbital_speed_km_s * _COLD_BINARY_SPEED_FRACTION
    # Only the fraction of Hill entries that reach the breakup annulus becomes a trial.
    # Normalize both cross sections with the same velocity distribution.
    hill_cross_section = hill_radius_km * (hill_radius_km + (8 / math.pi) * G * target.mass_kg / (1e9 * mean_speed**2))
    for variety, fraction in RESERVOIR_VARIETIES["outer"].items():
        density = VARIETY_DENSITY[variety]
        lo = _diameter_for_mass(MASSIVE_CAPTURE_MIN_KG, density)
        hi = min(OUTER_MAX_VAGRANT_KM * 1000, _diameter_for_mass(_MASSIVE_CAPTURE_MAX_KG, density))
        window = _exchange_window(target, outer, density, lo, mean_speed)
        if window is None or hi <= lo:
            continue
        geometric, focused = window.cross_sections()
        weighted = geometric + (4 / math.pi) * focused
        largest_component = math.pi / 6 * density * hi**3
        mean = (_primordial_hill_passes(MASSIVE_CAPTURE_MIN_KG, largest_component) * fraction
                * (epoch_myr / _COLD_BINARY_EPOCH_MYR) * (weighted / hill_cross_section))
        for _ in range(_poisson(rng, mean)):
            diameter = _truncated_power_law(rng, lo, hi, slope=_DISK_LARGE_DIAMETER_SLOPE - 1)
            mass = math.pi / 6 * density * diameter**3
            speed, orbit = window.attempt(rng, diameter, mass, geometric, weighted)
            if orbit is not None:
                yield Encounter(rng.uniform(0, epoch_myr), diameter, mass, "native", variety, speed), orbit


def flyby_mean(target: Target, pass_radius_km: float) -> float:
    """Expected passes of massive wanderers (stars, rogue planets) inside this radius over the body's life."""
    per_cubic_pc = STARS_PER_CUBIC_PC * (1 + ROGUE_PLANETS_PER_STAR) * target.stellar_density
    speed_pc_per_myr = FLYBY_SPEED_KM_S * 3.156e13 / PC_KM
    return per_cubic_pc * math.pi * (pass_radius_km / PC_KM) ** 2 * speed_pc_per_myr * target.age_years / 1e6


def weighted_choice(rng: SeededRandom, weights: dict[str, float]) -> str:
    roll, total = rng.uniform(0, sum(weights.values())), 0.0
    for key, weight in weights.items():
        total += weight
        if roll <= total:
            return key
    return next(reversed(weights))


def _truncated_power_law(rng: SeededRandom, low: float, high: float, *, slope: float = IMPACTOR_SLOPE) -> float:
    if high <= low:
        return low
    span = 1 - (high / low) ** -slope
    return low * (1 - rng.uniform(0, 1) * span) ** (-1 / slope)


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
def _encounter_time(rng: SeededRandom, source: Source, age_myr: float) -> float:
    """Leftover planetesimals arrive on the chronology's early decay; the tail is steady."""
    if source.early:
        decay_myr = CHRONO_DECAY_GYR * 1000
        return -decay_myr * math.log(1 - rng.uniform(0, 1) * (1 - math.exp(-age_myr / decay_myr)))
    return rng.uniform(0, age_myr)


def _smallest_impactor_m(target: Target) -> float:
    """Impactors that dig a basin of MIN_BASIN_FRACTION, raised until only the largest few hundred remain."""
    v_inf = ASTEROID_VINF_FRACTION * target.orbital_speed_km_s
    smallest = _impactor_for_crater_m(MIN_BASIN_FRACTION * 2 * target.radius_km, _native_density(target),
                                      target.density_kg_m3, target.speed_m_s(v_inf), target.gravity,
                                      target.strength_pa)
    while expected_passes(target, pass_radius_km=target.radius_km, smallest_m=smallest) > MAX_SAMPLED_IMPACTS:
        smallest *= 1.5
    return smallest


def sample_impacts(rng: SeededRandom, target: Target) -> tuple[Impact, ...]:
    """Every basin-scale impact over the body's life, drawn in full (bombard draws only what it needs)."""
    impacts: list[Impact] = []
    for e in sample_encounters(rng, target, pass_radius_km=target.radius_km, smallest_m=_smallest_impactor_m(target)):
        speed = target.speed_m_s(e.v_inf_km_s)
        crater = _final_crater_km(e.diameter_m, VARIETY_DENSITY[e.variety], target.density_kg_m3, speed,
                                  target.gravity, target.strength_pa)
        impacts.append(Impact(e.time_myr, e.mass_kg, crater, e.source, e.variety,
                              0.5 * e.mass_kg * speed**2 / target.mass_kg))
    return tuple(impacts)


class _Stream:
    """One source's impacts as a Poisson point process over impactor diameter, drawn largest first.

    Count ~ Poisson(mean) with iid truncated power-law sizes is the same process as points whose
    cumulative intensity rises by Exp(1) steps: F̄(D_k) = E_k / mean, E_k = E_{k-1} + Exp(1), until E_k > mean.
    The head carries upper bounds (densest variety) on its crater and energy so merges never miss a larger one.
    """

    __slots__ = ("source", "mean", "tail", "smallest_m", "speed", "densest", "cumulative", "diameter_m",
                 "crater_bound_km", "energy_bound")

    def __init__(self, target: Target, source: Source, smallest_m: float):
        self.source = source
        self.mean = _passes(target, source, target.radius_km, smallest_m, source.largest_m)
        self.tail = (source.largest_m / smallest_m) ** -IMPACTOR_SLOPE if source.largest_m > smallest_m else 1.0
        self.smallest_m = smallest_m
        self.speed = target.speed_m_s(source.v_inf_km_s)
        self.densest = max(VARIETY_DENSITY[v] for v in source.varieties)
        self.cumulative = 0.0
        self.diameter_m = 0.0

    def advance(self, rng: SeededRandom, target: Target) -> bool:
        """Move to the next-largest point; False when the process is exhausted."""
        if self.mean <= 0:
            return False
        self.cumulative -= math.log(max(1e-300, 1 - rng.uniform(0, 1)))
        if self.cumulative > self.mean:
            self.mean = 0.0
            return False
        self.diameter_m = self.smallest_m * (self.tail + self.cumulative / self.mean * (1 - self.tail)) ** (-1 / IMPACTOR_SLOPE)
        self.crater_bound_km = _final_crater_km(self.diameter_m, self.densest, target.density_kg_m3, self.speed,
                                                target.gravity, target.strength_pa)
        self.energy_bound = 0.5 * math.pi / 6 * self.densest * self.diameter_m**3 * self.speed**2 / target.mass_kg
        return True

    def resolve(self, rng: SeededRandom, target: Target) -> Impact:
        """The head point's time, variety, exact crater and energy."""
        time = _encounter_time(rng, self.source, target.age_years / 1e6)
        variety = weighted_choice(rng, self.source.varieties)
        mass = math.pi / 6 * VARIETY_DENSITY[variety] * self.diameter_m**3
        crater = _final_crater_km(self.diameter_m, VARIETY_DENSITY[variety], target.density_kg_m3, self.speed,
                                  target.gravity, target.strength_pa)
        return Impact(time, mass, crater, self.source.name, variety, 0.5 * mass * self.speed**2 / target.mass_kg)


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
    """The record from an explicit impact list (every impact drawn up front)."""
    return _record(rng, target, list(impacts), [], climate=climate, composition=composition, resurfacing=resurfacing,
                   tidal_heating_io=tidal_heating_io, surface_pressure_bar=surface_pressure_bar, freeze_k=freeze_k,
                   reset_myr=reset_myr)


def bombard(
    rng: SeededRandom, target: Target, embryos: tuple[Impact, ...], *, climate: Climate, composition: Composition,
    resurfacing: float, tidal_heating_io: float, surface_pressure_bar: float, freeze_k: float,
    reset_myr: float | None = None,
) -> CraterRecord:
    """The vagrants' record, drawing impacts largest first and only as many as the record needs. Same
    distribution as crater_record over sample_impacts (every impact drawn), at a fraction of the work."""
    smallest = _smallest_impactor_m(target)
    streams = [stream for source in sources(target) if (stream := _Stream(target, source, smallest)).advance(rng, target)]
    return _record(rng, target, list(embryos), streams, climate=climate, composition=composition,
                   resurfacing=resurfacing, tidal_heating_io=tidal_heating_io,
                   surface_pressure_bar=surface_pressure_bar, freeze_k=freeze_k, reset_myr=reset_myr)


BASINS_KEPT = 8


def _record(
    rng: SeededRandom, target: Target, resolved: list[Impact], streams: list[_Stream], *, climate: Climate,
    composition: Composition, resurfacing: float, tidal_heating_io: float, surface_pressure_bar: float,
    freeze_k: float, reset_myr: float | None,
) -> CraterRecord:
    """What survives today: basins after the last global reset (an impact, or `reset_myr` from outside,
    e.g. a captured moon's tidal melt), thinned by resurfacing, then filled; the largest few are kept."""
    age_myr = target.age_years / 1e6
    hemisphere, disruption = max_basin_km(target.radius_km), disruption_energy_j_kg(target)
    # Every impact that could reset the surface comes first: a stream point can only if its bounds reach a cap.
    for stream in streams:
        while stream.mean > 0 and (stream.crater_bound_km >= hemisphere or stream.energy_bound >= disruption):
            resolved.append(stream.resolve(rng, target))
            stream.advance(rng, target)
    resets = [i.time_myr for i in resolved if is_global_reset(i, target)] + ([reset_myr] if reset_myr is not None else [])
    clock_start = max(resets, default=0.0)
    resurfacing_myr = RESURFACING_TIMESCALE_MYR / resurfacing if resurfacing > 1e-3 else math.inf
    icy = composition.ice >= 0.3
    volcanic = volcanic_lifetime_myr(target.radius_km, tidal_heating_io, icy)
    ice_warm_myr = (0.0 if not icy else math.inf if tidal_heating_io >= ICE_TIDAL_WARM_IO
                    else ICE_WARM_GYR * 1000 * (target.radius_km / GANYMEDE_RADIUS_KM) ** 2)
    # Largest crater first; a stream enters by its head's upper bound and is resolved when it reaches the top.
    heap: list[tuple[float, int, Impact | _Stream]] = [(-i.crater_km, n, i) for n, i in enumerate(resolved)]
    order = len(heap)
    for stream in streams:
        if stream.mean > 0:
            heap.append((-stream.crater_bound_km, order, stream))
            order += 1
    heapq.heapify(heap)
    basins: list[Basin] = []
    while heap and len(basins) < BASINS_KEPT:
        _, _, item = heapq.heappop(heap)
        if isinstance(item, _Stream):
            impact = item.resolve(rng, target)
            heapq.heappush(heap, (-impact.crater_km, order, impact))
            order += 1
            if item.advance(rng, target):
                heapq.heappush(heap, (-item.crater_bound_km, order, item))
                order += 1
            continue
        if item.time_myr < clock_start or is_global_reset(item, target):
            continue
        age = age_myr - item.time_myr
        if rng.uniform(0, 1) > math.exp(-age / resurfacing_myr):
            continue
        latitude = math.degrees(math.asin(rng.uniform(-1, 1)))
        rings = 1 if item.crater_km < 300 else min(4, 1 + int(math.log2(item.crater_km / 300)))
        basins.append(Basin(latitude, rng.uniform(0, 360), item.crater_km, age,
                            _fill(rng, latitude_deg=latitude, formed_myr=item.time_myr, climate=climate,
                                  composition=composition, volcanic_myr=volcanic, freeze_k=freeze_k), rings,
                            relaxed=item.time_myr < ice_warm_myr))
    return CraterRecord(tuple(basins), _crater_density(target, clock_start, resurfacing_myr, surface_pressure_bar),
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
    exposure = (target.focusing(v_inf) / MOON_FOCUSING * target.reservoir_scale
                * max(target.insolation_equivalent_au, 0.05) ** DISK_FLUX_EXPONENT)
    return (1 - math.exp(-2.0 * retained * exposure)) * math.exp(-3 * pressure_bar)
