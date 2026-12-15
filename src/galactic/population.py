"""Who a planet is, from what surveys found at its orbital period: radius from an occurrence grid, mass
from radius, type from both.

Inside the period range of a host's occurrence grid (GENERATION.md §4.1), a planet's radius bin is drawn in
proportion to the measured occurrence at its period: Hsu, Ford & Terrien (2020) for M dwarfs, Kunimoto &
Matthews (2020) for K, G and F dwarfs. Bins that hold only an upper limit count at that limit. The radius is
log-uniform inside the bin. Then:

* R ≥ 8 R⊕ uses Howard et al. (2012)'s giant size class. Instead of inverting a nearly flat giant
  radius relation, use Cumming et al. (2008)'s minimum-mass distribution as a proxy for true mass:
  dN ∝ M^−0.31 d ln M over 0.3–10 M_J.
* Below the radius valley the planet is rocky, M = 0.98·R^3.57; between the valley and 8 R⊕ it is
  volatile-rich, M = 1.64·R^1.49 (Parc et al. 2024). The valley moves with incident flux,
  log R_gap = 0.057·log(F/100 F⊕) + log 1.86 (Berger et al. 2020).
* Masses scatter log-normally with Forecaster's intrinsic radius dispersion turned into mass through the
  power law's exponent (σ_lnM = b·σ_R; Terran 4.03%, Neptunian 14.6%; Chen & Kipping 2017).

Outside a grid's period range the caller keeps its own per-zone draw (returns None).
"""

from __future__ import annotations

import csv
import math
from collections.abc import Iterator
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .atmospheres import MAXIMUM_GREENHOUSE, habitable_flux
from .history import poisson
from .procgen import SeededRandom

GRID_DIR = Path(__file__).with_name("occurrence")
GRID_FILES = ("hsu-ford-terrien-2020-table2.csv", "kunimoto-matthews-2020-table8.csv")
M_JUPITER_EARTH = 317.83

# Host temperature → grid column. Kunimoto & Matthews: K 3900–5300 K, G 5300–6000 K, F 6000–7300 K; Hsu's
# sample is J−Ks ≥ 0.779 (~K7 and later). Hosts beyond 7300 K or in the late M dwarfs use the nearest grid.
GRID_FLOORS_K = (("F", 6000.0), ("G", 5300.0), ("K", 3900.0))

GIANT_RADIUS_RE = 8.0
GIANT_MASS_RANGE_MJ = (0.3, 10.0)
GIANT_MASS_INDEX = -0.31  # dN ∝ M^α d ln M
ROCKY_COEFF, ROCKY_EXPONENT, ROCKY_SIGMA_R = 0.98, 3.57, 0.0403
VOLATILE_COEFF, VOLATILE_EXPONENT, VOLATILE_SIGMA_R = 1.64, 1.49, 0.146
VALLEY_R0_RE, VALLEY_FLUX_INDEX, VALLEY_F0 = 1.86, 0.057, 100.0
# Kopparapu et al. (2013), erratum Table 3; the early-M occurrence study uses this inner edge.
_MOIST_GREENHOUSE = (1.0146, 8.1884e-5, 1.9394e-9, -4.3618e-12, -6.8260e-16)
# Kopparapu et al. (2014), Table 1, one Earth mass, as used in Bryson et al.
_KEPLER_RUNAWAY = (1.107, 1.332e-4, 1.58e-8, -8.308e-12, -1.931e-15)
_KEPLER_MAXIMUM = (0.356, 6.171e-5, 1.698e-9, -3.198e-12, -5.575e-16)

# Yang, Xie & Zhou (2020), §III.2.1 and Eqs. 15–16.
# Fulton et al. (2021), §IV.2: planets/star integrated over two cold RV bands.
COLD_RV_BANDS = ((2.0, 8.0, 0.141), (8.0, 32.0, 0.089))
_COLD_RV_MIN_MASS_EARTH = 30.0
# Suzuki et al. (2016), Table 4: combined sample, free break. Occurrence per dex in q and s.
_LENS_RATE, _LENS_BREAK_Q = 0.62, 1.65e-4
_LENS_SLOPES = (0.47, -0.92)
_LENS_SEPARATION_SLOPE = 0.50
_LENS_SEPARATION = (0.3, 5.0)  # extended lensing zone
_LENS_MIN_Q = 2.6e-5  # the paper's Kepler comparison; extrapolation below the original sample
_SOLAR_MASS_EARTH = 332_946.0
# sqrt(4 G M☉ D_eff / c²) in AU, for a 6 kpc lens and 8 kpc bulge source.
_SOLAR_EINSTEIN_RADIUS_AU = 3.49
# Relative slopes from the marginal fits to Fulton Figures 7–8 (tools/fit_cold_occurrence.py).
# Normalize at solar mass and composition; the pooled 2–8 AU rate remains the reference there.
COLD_HOST_MASS_INDEX, COLD_HOST_FEH_INDEX = 2.62, 1.77
# Nielsen et al. (2019), Eq. 7, Fig. 9 and Table 3, all-star giant-planet fit.
WIDE_GIANT_HOST_RANGE = (1.5, 5.0)  # use only above the RV host-mass ceiling to avoid overlap
WIDE_GIANT_MASS_MJ = (5.0, 13.0)
WIDE_GIANT_AXIS_AU = (10.0, 100.0)
# Giacalone & Dressing (2025), §6: 3σ upper limits (not detections) for 0.5–10 d.
A_SHORT_PERIOD_DAYS = (0.5, 10.0)
A_SHORT_RADIUS_RE = (1.0, 8.0)
A_SHORT_UPPER = ((1.0, 2.0, 0.186), (2.0, 4.0, 0.0091), (4.0, 8.0, 0.0022))
_A_SHORT_RATES = tuple((low, high, 1 / (1 + math.log(0.0027) / math.log1p(-upper)))
                      for low, high, upper in A_SHORT_UPPER)
# Mignon et al. (2025), Table 3: period bounds in days, m sin i in Earth masses, planets/star.
# Only bins with detections; upper-limit bins are not estimates of occurrence.
_M_DWARF_RV_LOW = ((100.0, 1000.0, 3.2, 100.0, 0.15),)
_M_DWARF_RV_HIGH = ((100.0, 1000.0, 3.2, 100.0, 0.20),
                    (100.0, 1000.0, 100.0, 3162.0, 0.02),
                    (1000.0, 10000.0, 100.0, 3162.0, 0.06))


def inner_planet_count(rng: SeededRandom, temperature_k: float) -> int | None:
    """Kepler-like multiplicity, or None outside the fitted host temperature range."""
    if not 3000 <= temperature_k <= 7500:
        return None
    incidence = 0.30 + 0.43 / (1 + math.exp((temperature_k - 6061) / 161))
    if rng.uniform(0, 1) >= incidence:
        return 0
    mean = 2.6 if temperature_k <= 6000 else 1.9
    while not (count := poisson(rng, mean)):  # condition on a host with at least one planet
        pass
    return count


def extrapolated_inner_count(rng: SeededRandom, temperature_k: float) -> int:
    """Hold the nearest Yang host incidence and multiplicity through adjacent late-M and A hosts."""
    if not 2400 <= temperature_k <= 10_000:
        return 0  # no inner population modeled beyond adjacent stellar classes
    count = inner_planet_count(rng, min(7500, max(3000, temperature_k)))
    assert count is not None
    return count


def a_star_short_planets(rng: SeededRandom) -> Iterator[tuple[float, float]]:
    """(period in days, radius in Earth radii) using the mean of the null-detection posterior.

    Eq. 15 implies Beta(1, n_trial + 1) with the survey's uniform prior. Invert its 3σ
    quantile to obtain the mean. Positions within each cell are log-uniform priors.
    """
    low_period, high_period = A_SHORT_PERIOD_DAYS
    for low_radius, high_radius, rate in _A_SHORT_RATES:
        # Preserve the inferred fraction of hosts with at least one planet.
        for _ in range(poisson(rng, -math.log1p(-rate))):
            yield (math.exp(rng.uniform(math.log(low_period), math.log(high_period))),
                   math.exp(rng.uniform(math.log(low_radius), math.log(high_radius))))


def _in_cold_rv_domain(temperature_k: float, mass_solar: float) -> bool:
    return 3900 <= temperature_k < 7300 and 0.3 <= mass_solar <= 1.5


def cold_giants(rng: SeededRandom, temperature_k: float, mass_solar: float,
                metallicity_dex: float, *, rate_scale: float = 1.0) -> Iterator[tuple[float, float]]:
    """Draw (AU, Earth masses) from the RV or imaging occurrence densities."""
    if _in_cold_rv_domain(temperature_k, mass_solar):
        mass = max(0.4, min(1.4, mass_solar))
        feh = max(-0.425, min(0.325, metallicity_dex))
        relative = mass**COLD_HOST_MASS_INDEX * 10**(COLD_HOST_FEH_INDEX * feh)
        for i, (low, high, rate) in enumerate(COLD_RV_BANDS):
            # Transfer the 1–5 AU trend only to the overlapping 2–8 AU band.
            mean = rate * rate_scale * (relative if i == 0 else 1)
            for _ in range(poisson(rng, mean)):
                yield (math.exp(rng.uniform(math.log(low), math.log(high))),
                       math.exp(rng.uniform(math.log(_COLD_RV_MIN_MASS_EARTH), math.log(6000))))
    elif WIDE_GIANT_HOST_RANGE[0] < mass_solar <= WIDE_GIANT_HOST_RANGE[1]:
        # The same survey saw no hosts above 1.8 M☉ and cautions that the rise may turn over.
        # Hold that edge rather than steeply extrapolating the all-sample slope.
        rate = 0.035 * (min(mass_solar, 1.8) / 1.75)**2.03
        for _ in range(poisson(rng, rate * rate_scale)):
            yield (_power_draw(rng, WIDE_GIANT_AXIS_AU, -1.68),
                   M_JUPITER_EARTH * _power_draw(rng, WIDE_GIANT_MASS_MJ, -2.277))


def _power_draw(rng: SeededRandom, bounds: tuple[float, float], density_index: float) -> float:
    exponent = density_index + 1
    low, high = (x**exponent for x in bounds)
    return (low + rng.uniform(0, 1) * (high - low))**(1 / exponent)


def cold_microlensing_planets(
    rng: SeededRandom, temperature_k: float, mass_solar: float, min_au: float, max_au: float,
    *, rate_scale: float = 1.0,
) -> Iterator[tuple[float, float]]:
    """Fill the sub-RV-mass part of the cold distribution without counting it twice."""
    if not _in_cold_rv_domain(temperature_k, mass_solar) or min_au >= max_au:
        return
    host_mass = mass_solar * _SOLAR_MASS_EARTH
    q_hi = _COLD_RV_MIN_MASS_EARTH / host_mass
    s_lo, s_hi = _LENS_SEPARATION
    m = _LENS_SEPARATION_SLOPE
    s_integral = (s_hi**m - s_lo**m) / (m * math.log(10))
    einstein_au = _SOLAR_EINSTEIN_RADIUS_AU * math.sqrt(mass_solar)
    for lo, hi, slope in (
        (_LENS_MIN_Q, min(q_hi, _LENS_BREAK_Q), _LENS_SLOPES[0]),
        (_LENS_BREAK_Q, q_hi, _LENS_SLOPES[1]),
    ):
        if lo >= hi:
            continue
        q_integral = ((hi / _LENS_BREAK_Q)**slope - (lo / _LENS_BREAK_Q)**slope) / (slope * math.log(10))
        for _ in range(poisson(rng, rate_scale * _LENS_RATE * q_integral * s_integral)):
            projected_au = einstein_au * _power_draw(rng, _LENS_SEPARATION, m - 1)
            # Approximate circular-orbit deprojection with an isotropic radius vector.
            mu = 1 - rng.uniform(0, 1)
            sin_angle = math.sqrt((1 - mu) * (1 + mu))
            if not min_au * sin_angle <= projected_au < max_au * sin_angle:
                continue
            yield projected_au / sin_angle, host_mass * _power_draw(rng, (lo, hi), slope - 1)


def cold_m_dwarfs(rng: SeededRandom, mass_solar: float, period_floor_days: float,
                  period_at_au_days: float) -> list[tuple[float, float]]:
    """Draw sorted (AU, Earth masses) outside the host's inner grid from the HARPS bins."""
    if not 0.10 <= mass_solar <= 0.75:
        return []
    bins = _M_DWARF_RV_LOW if mass_solar <= 0.35 else _M_DWARF_RV_HIGH
    worlds = []
    for first, last, low_mass, high_mass, rate in bins:
        low = max(period_floor_days, first)
        if low >= last:
            continue
        mean = rate * math.log(last / low) / math.log(last / first)
        for _ in range(poisson(rng, mean)):
            period = math.exp(rng.uniform(math.log(low), math.log(last)))
            mass = math.exp(rng.uniform(math.log(low_mass), math.log(high_mass)))
            worlds.append(((period / period_at_au_days)**(2 / 3), mass))
    worlds.sort()
    return worlds


@dataclass(frozen=True, slots=True)
class Bin:
    radius_min_re: float
    radius_max_re: float
    rate: float  # planets per star; an upper limit where only a limit was measured


@dataclass(frozen=True, slots=True)
class DrawnPlanet:
    type_code: str
    mass_earth: float
    radius_earth: float


@dataclass(frozen=True, slots=True)
class TemperateSurvey:
    rate: float  # mean planets per star, not fraction of stars with a planet
    minimum_radius_earth: float
    inner_flux: float
    outer_flux: float

    def draw(self, rng: SeededRandom) -> DrawnPlanet:
        radius = math.exp(rng.uniform(math.log(self.minimum_radius_earth), math.log(1.5)))
        return _rocky_body(rng, radius)


def temperate_survey(temperature_k: float) -> TemperateSurvey | None:
    """Calibrate conservative-HZ small planets only within the dwarf survey domains."""
    if 3000 <= temperature_k < 3900:
        # Dressing & Charbonneau (2015), §7.4: 1–1.5 Earth radii, moist to maximum greenhouse.
        rate, radius, inner_edge, outer_edge = 0.16, 1.0, _MOIST_GREENHOUSE, MAXIMUM_GREENHOUSE
    elif 3900 <= temperature_k <= 6300:
        # Bryson et al. (2021), Model 1, lower occurrence estimate. Use the K and G rows
        # separately, and the pooled 4800–6300 K row for the remaining F-star tail.
        rate = 0.32 if temperature_k < 5300 else 0.38 if temperature_k < 6000 else 0.37
        radius, inner_edge, outer_edge = 0.5, _KEPLER_RUNAWAY, _KEPLER_MAXIMUM
    else:
        return None
    return TemperateSurvey(rate, radius, habitable_flux(temperature_k, inner_edge),
                           habitable_flux(temperature_k, outer_edge))


def _rocky_body(rng: SeededRandom, radius: float) -> DrawnPlanet:
    mass = ROCKY_COEFF * radius**ROCKY_EXPONENT * math.exp(rng.gauss(0, ROCKY_EXPONENT * ROCKY_SIGMA_R))
    return DrawnPlanet("TE" if mass < 2.0 else "SE", mass, radius)


def cold_body(rng: SeededRandom, mass_earth: float) -> DrawnPlanet:
    """Forecast type and radius for mass-selected cold planets (Chen & Kipping 2017, Table 1)."""
    terran_end, neptune_end = 2.04, 0.414 * M_JUPITER_EARTH
    neptune_norm = 1.008 * terran_end**(0.2790 - 0.589)
    if mass_earth < neptune_end:
        radius = neptune_norm * mass_earth**0.589 * math.exp(rng.gauss(0, VOLATILE_SIGMA_R))
        return DrawnPlanet("IG", mass_earth, radius)
    radius = neptune_norm * neptune_end**0.589 * (mass_earth / neptune_end)**-0.044
    radius *= math.exp(rng.gauss(0, 0.0737))
    return DrawnPlanet("GG", mass_earth, radius)


@lru_cache(maxsize=1)
def grids() -> dict[str, tuple[tuple[float, float, float, tuple[Bin, ...]], ...]]:
    """Group radius bins and precompute their total weight per host and period band."""
    tables: dict[str, dict[tuple[float, float], list[Bin]]] = {}
    for name in GRID_FILES:
        with (GRID_DIR / name).open(encoding="utf-8") as handle:
            rows = csv.DictReader(line for line in handle if not line.startswith("#"))
            for row in rows:
                bands = tables.setdefault(row["host"], {})
                period = float(row["period_min_d"]), float(row["period_max_d"])
                bands.setdefault(period, []).append(Bin(
                    float(row["radius_min_re"]), float(row["radius_max_re"]), float(row["rate"])))
    return {host: tuple((low, high, sum(b.rate for b in bins), tuple(bins))
                        for (low, high), bins in bands.items())
            for host, bands in tables.items()}


def period_bounds(temperature_k: float) -> tuple[float, float]:
    """Period interval available to the radius grid, lower edge inclusive and upper exclusive."""
    bands = grids()[host_grid(temperature_k)]
    return bands[0][0], bands[-1][1]


def host_grid(temperature_k: float) -> str:
    return next((host for host, floor in GRID_FLOORS_K if temperature_k >= floor), "M")


def valley_radius_re(insolation_earth: float) -> float:
    return VALLEY_R0_RE * (insolation_earth / VALLEY_F0) ** VALLEY_FLUX_INDEX


def giant_mass_earth(rng: SeededRandom) -> float:
    low, high = (m ** GIANT_MASS_INDEX for m in GIANT_MASS_RANGE_MJ)
    return (low + rng.uniform(0, 1) * (high - low)) ** (1 / GIANT_MASS_INDEX) * M_JUPITER_EARTH


def draw(rng: SeededRandom, *, temperature_k: float, period_days: float, insolation_earth: float) -> DrawnPlanet | None:
    """A planet at this period around this host, or None where the host's grid does not reach."""
    for low, high, total, column in grids()[host_grid(temperature_k)]:
        if low <= period_days < high:
            break
    else:
        return None
    pick = rng.uniform(0, total)
    chosen = column[-1]
    for b in column:
        pick -= b.rate
        if pick < 0:
            chosen = b
            break
    radius = math.exp(rng.uniform(math.log(chosen.radius_min_re), math.log(chosen.radius_max_re)))
    return planet_from_radius(rng, radius, insolation_earth)


def planet_from_radius(rng: SeededRandom, radius: float, insolation_earth: float) -> DrawnPlanet:
    """Use the same mass forecast and radius valley for any radius-selected population."""
    if radius >= GIANT_RADIUS_RE:
        return DrawnPlanet("GG", giant_mass_earth(rng), radius)
    if radius < valley_radius_re(insolation_earth):
        return _rocky_body(rng, radius)
    mass = VOLATILE_COEFF * radius**VOLATILE_EXPONENT * math.exp(rng.gauss(0, VOLATILE_EXPONENT * VOLATILE_SIGMA_R))
    return DrawnPlanet("IG", mass, radius)


def kepler_eccentricity(rng: SeededRandom, radius_earth: float, period_days: float, limit: float) -> float:
    """Gilbert et al. (2025), Table 3 Beta fits conditioned on size and a non-impacting orbit."""
    valley = 1.8 * (period_days / 10.0)**-0.11
    if radius_earth < 1.0:
        alpha, beta = 3.94, 75.08
    elif radius_earth < valley:
        alpha, beta = 1.40, 33.36
    elif radius_earth < 4.0:
        alpha, beta = 0.54, 7.35
    elif radius_earth < 8.0:
        alpha, beta = 0.56, 3.33
    else:
        alpha, beta = 0.58, 2.62

    if limit >= alpha / (alpha + beta):
        while (eccentricity := rng.betavariate(alpha, beta)) >= limit:
            pass
    else:
        # Tight truncation: use the e^(alpha-1) factor as the proposal rather than
        # rejecting almost every unrestricted Beta draw. All the fitted beta values exceed 1.
        while True:
            eccentricity = limit * rng.uniform(0, 1)**(1 / alpha)
            if rng.uniform(0, 1) < (1 - eccentricity)**(beta - 1):
                break
    return eccentricity


def rv_eccentricity(rng: SeededRandom, limit: float) -> float:
    """Stevenson et al. (2025), Eq. 18 and Table 2, conditioned on e below the impact limit."""
    rate, sigma = 3.39, 0.111
    exponential = 0.70 / -math.expm1(-rate)
    rayleigh = 0.30 / -math.expm1(-0.5 / sigma**2)
    e_weight = exponential * -math.expm1(-rate * limit)
    r_weight = rayleigh * -math.expm1(-0.5 * (limit / sigma)**2)
    pick = rng.uniform(0, e_weight + r_weight)
    if pick < e_weight:
        return -math.log1p(-pick / exponential) / rate
    return sigma * math.sqrt(-2 * math.log1p(-(pick - e_weight) / rayleigh))


def epos_first_period(rng: SeededRandom, first_day: float, last_day: float) -> float:
    """Mulders et al. (2018), Eq. 3 and Table 2: broken power law in d ln P."""
    pivot, rising, falling = 12.0, 1.6, -0.9
    low, high = first_day / pivot, last_day / pivot
    left = low**rising
    right = max(low, 1.0)**falling
    short_weight = (min(high, 1.0)**rising - left) / rising if low < 1 else 0.0
    long_weight = (high**falling - right) / falling if high > 1 else 0.0
    pick = rng.uniform(0, short_weight + long_weight)
    if pick < short_weight or not long_weight:
        return pivot * (left + rising * pick)**(1 / rising)
    return pivot * (right + falling * (pick - short_weight))**(1 / falling)
