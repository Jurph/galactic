"""Climate: what a body's temperature, pressure and water do at its surface.

Inputs are physical (equilibrium temperature, atmosphere, composition, tidal lock); outputs are
the Climate and Sky records. Calibration anchors: Earth 288 K with liquid oceans and polar ice,
Venus ~735 K with no liquid water, Mars below water's triple point with CO2 frost caps.
"""

from __future__ import annotations

import math
from dataclasses import replace
from typing import TYPE_CHECKING

from .model import Atmosphere, Climate, CloudType, Composition, Sky
from .procgen import SeededRandom

if TYPE_CHECKING:
    from .energy_balance import Balance

# Grey-atmosphere infrared absorber strength per bar of the dry gases, by atmosphere type.
# τ = pressure × absorber (+ water vapor); Ts = Teq · (1 + 0.75 τ)^¼ (Eddington grey approximation).
# Calibrated: Venus (CO2, 92 bar) → ~735 K; Titan (N2_CH4) → ~94 K; Earth's 1 bar of N2/O2 gives
# τ 0.2 dry, and water vapor supplies the rest (→ 288 K).
ABSORBER_PER_BAR = {
    "NONE": 0.0, "CO2_THIN": 1.5, "CO2_THICK": 1.5, "N2_O2": 0.2, "N2": 0.2,
    "N2_CH4": 0.45, "H2O": 1.5, "SO2": 1.0, "H2_HE": 1.0, "O2": 0.2,
}
OXIDIZING_ATMOSPHERES = frozenset({"CO2_THIN", "CO2_THICK", "N2_O2", "H2O", "SO2", "O2"})

WATER_TRIPLE_POINT_BAR = 0.00612
WATER_FREEZE_K = 273.15
WATER_LATENT_OVER_R_K = 4895.0  # 40.7 kJ/mol ÷ R
# Water-vapor optical depth at Earth's 288 K over open water. It scales with saturation vapor
# pressure (Clausius–Clapeyron), but lapse-rate and cloud feedbacks offset about half of that in
# the real climate; at full strength this grey model's loop gain at 288 K is ~1.25 and Earth's
# warm state would be unstable. Half strength gives a gain of ~0.6, so 288 K is a stable state.
WATER_VAPOR_TAU_AT_288K = 0.64
WATER_VAPOR_FEEDBACK = 0.5
WATER_VAPOR_TAU_MAX = 10.0  # beyond this the runaway-greenhouse gate (atmospheres.py) has already acted
CO2_SUBLIMATION_K_AT_1ATM = 194.7
CO2_LATENT_OVER_R_K = 3031.0  # 25.2 kJ/mol ÷ R
ROCK_SOLIDUS_K = 1150.0  # basalt begins to melt

PROFILE_STEP_DEG = 5  # exported profile resolution
_AREA_EPSILON = 1e-12


def dry_optical_depth(atmosphere: Atmosphere) -> float:
    return atmosphere.surface_pressure_bar * ABSORBER_PER_BAR.get(atmosphere.kind, 0.0)


def greenhouse_optical_depth(atmosphere: Atmosphere, composition: Composition, equilibrium_temperature_k: float) -> float:
    """Dry gases plus water vapor where surface water and enough pressure for liquid exist.
    The vapor feedback has a warm and a cold fixed point; iterate down from the warm one."""
    dry = dry_optical_depth(atmosphere)
    wet = min(1.0, composition.water_coverage / 0.5)
    if wet <= 0.02 or atmosphere.surface_pressure_bar < WATER_TRIPLE_POINT_BAR:
        return dry
    tau = dry + WATER_VAPOR_TAU_AT_288K * wet
    for _ in range(30):
        temperature = surface_temperature_k(equilibrium_temperature_k, tau)
        vapor = WATER_VAPOR_TAU_AT_288K * wet * math.exp(
            WATER_VAPOR_FEEDBACK * WATER_LATENT_OVER_R_K * (1 / 288.0 - 1 / temperature))
        tau = dry + min(WATER_VAPOR_TAU_MAX, vapor)
    return tau


def surface_temperature_k(equilibrium_temperature_k: float, optical_depth: float) -> float:
    return equilibrium_temperature_k * (1 + 0.75 * optical_depth) ** 0.25


def heat_redistribution(pressure_bar: float) -> float:
    """0 for airless bodies (no transport), approaching 1 under thick atmospheres."""
    return pressure_bar / (1 + pressure_bar)


WATER_CRITICAL_K = 647.096  # no liquid water above this at any pressure (IAPWS)


def water_boiling_point_k(pressure_bar: float) -> float | None:
    """Clausius–Clapeyron, capped at the critical point; None below the triple point, where liquid water
    cannot exist."""
    if pressure_bar < WATER_TRIPLE_POINT_BAR:
        return None
    return min(WATER_CRITICAL_K, 1 / (1 / 373.15 - math.log(pressure_bar / 1.01325) / WATER_LATENT_OVER_R_K))


def co2_frost_point_k(atmosphere: Atmosphere) -> float | None:
    """CO2's frost point at its partial pressure (the total for CO2_* kinds without a gas breakdown)."""
    partial = dict(atmosphere.gases).get("CO2")
    if partial is None:
        if not atmosphere.kind.startswith("CO2"):
            return None
        partial = atmosphere.surface_pressure_bar
    if partial <= 1e-6:
        return None
    return 1 / (1 / CO2_SUBLIMATION_K_AT_1ATM - math.log(partial / 1.01325) / CO2_LATENT_OVER_R_K)


_SEASONS = 24
NIGHT_FLOOR_K = 25.0  # internal heat keeps polar night above ~25 K (lunar permanently shadowed craters)
TRACE_FRACTION = 0.001  # area fractions below this don't change a world's water phase


def daily_insolation(latitude_deg: float, declination_deg: float) -> float:
    """Daily-mean top-of-atmosphere insolation at a latitude, in units of the stellar flux S."""
    lat = math.radians(max(-89.9, min(89.9, latitude_deg)))
    dec = math.radians(declination_deg)
    x = -math.tan(lat) * math.tan(dec)
    if x >= 1:
        return 0.0  # polar night
    h0 = math.pi if x <= -1 else math.acos(x)
    return (h0 * math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.sin(h0)) / math.pi


def _rotator_profiles(
    angles: tuple[float, ...], mean_k: float, redistribution: float, axial_tilt_deg: float
) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """Annual-mean and coldest-season temperature by latitude."""
    obliquity = min(axial_tilt_deg, 180 - axial_tilt_deg)
    sin_obliquity = math.sin(math.radians(obliquity))
    # The 24 seasons contain only 13 distinct declinations.  Keep multiplicity
    # for the annual mean while evaluating each distinct value once.
    distinct: dict[float, int] = {}
    for k in range(_SEASONS):
        sin_dec = sin_obliquity * math.sin(2 * math.pi * k / _SEASONS)
        distinct[sin_dec] = distinct.get(sin_dec, 0) + 1
    seasons = []
    for sin_dec, multiplicity in distinct.items():
        cos_dec = math.sqrt(max(0.0, 1 - sin_dec * sin_dec))
        seasons.append((sin_dec, cos_dec, sin_dec / max(cos_dec, 1e-15), multiplicity))
    scale = mean_k * 4 ** 0.25
    annual, coldest = [], []
    for latitude in angles:
        lat = math.radians(max(-89.9, min(89.9, latitude)))
        sin_lat, cos_lat, minus_tan_lat = math.sin(lat), math.cos(lat), -math.tan(lat)
        total, cold = 0.0, math.inf
        for sin_dec, cos_dec, tan_dec, multiplicity in seasons:
            x = minus_tan_lat * tan_dec
            if x >= 1:
                q = 0.0
            else:
                h0 = math.pi if x <= -1 else math.acos(x)
                q = (h0 * sin_lat * sin_dec + cos_lat * cos_dec * math.sin(h0)) / math.pi
            temperature = max(NIGHT_FLOOR_K, scale * ((1 - redistribution) * q + redistribution / 4) ** 0.25)
            total += temperature * multiplicity
            cold = min(cold, temperature)
        annual.append(total / _SEASONS)
        coldest.append(cold)
    return tuple(annual), tuple(coldest)


def _star_locked_profile(angles: tuple[float, ...], mean_k: float, redistribution: float) -> tuple[float, ...]:
    """Temperature by angle from the substellar point; no seasons. T⁴ area-mean equals mean⁴."""
    shape = [((1 - redistribution) * max(math.cos(math.radians(a)), 0.0) + redistribution / 4) ** 0.25 for a in angles]
    weights = [math.sin(math.radians(a)) for a in angles]
    mean_t4 = sum(w * s**4 for w, s in zip(weights, shape)) / sum(weights)
    return tuple(mean_k * s / mean_t4**0.25 for s in shape)


def _profile_angles(locked: bool, step_deg: float) -> tuple[float, ...]:
    span = 180.0 if locked else 90.0
    steps = round(span / step_deg)
    return tuple(span * i / steps for i in range(steps + 1))


def temperature_profiles(
    mean_k: float, redistribution: float, locked_to_star: bool, axial_tilt_deg: float, step_deg: float
) -> tuple[tuple[float, ...], tuple[float, ...], tuple[float, ...], tuple[float, ...]]:
    """Angles, annual-mean temperatures, coldest-season temperatures, and area weights."""
    angles = _profile_angles(locked_to_star, step_deg)
    if locked_to_star:
        annual = _star_locked_profile(angles, mean_k, redistribution)
        coldest = annual
        weights = tuple(math.sin(math.radians(a)) for a in angles)
    else:
        annual, coldest = _rotator_profiles(angles, mean_k, redistribution, axial_tilt_deg)
        weights = tuple(math.cos(math.radians(a)) for a in angles)
    return angles, annual, coldest, weights


def _profile_area(angles: tuple[float, ...], start: float, end: float, locked: bool) -> float:
    if locked:
        return math.cos(math.radians(start)) - math.cos(math.radians(end))
    return math.sin(math.radians(end)) - math.sin(math.radians(start))


def _fraction_below(angles: tuple[float, ...], temps: tuple[float, ...], threshold: float, locked: bool) -> float:
    """Area fraction colder than `threshold`, temperature linear between profile nodes."""
    total = _profile_area(angles, angles[0], angles[-1], locked)
    area = 0.0
    for a, b, ta, tb in zip(angles, angles[1:], temps, temps[1:]):
        if ta < threshold and tb < threshold:
            area += _profile_area(angles, a, b, locked)
        elif (ta < threshold) != (tb < threshold):
            cross = a + (b - a) * (threshold - ta) / (tb - ta)
            area += _profile_area(angles, a, cross, locked) if ta < threshold else _profile_area(angles, cross, b, locked)
    return max(0.0, min(1.0, area / total)) if total > 0 else 0.0


def _inventory_ice(
    angles: tuple[float, ...], temps: tuple[float, ...], stable_k: float, target: float, locked: bool
) -> tuple[float, float | None]:
    stable = _fraction_below(angles, temps, stable_k, locked)
    target = min(stable, target)
    if target <= 0:
        return 0.0, None
    if target >= stable - _AREA_EPSILON:
        return stable, max(t for t in temps if t < stable_k)
    low, high = min(temps), stable_k
    for _ in range(50):
        mid = (low + high) / 2
        if _fraction_below(angles, temps, mid, locked) < target:
            low = mid
        else:
            high = mid
    return target, (low + high) / 2


def derive_climate(
    equilibrium_temperature_k: float,
    atmosphere: Atmosphere,
    composition: Composition,
    *,
    locked_to_star: bool,
    axial_tilt_deg: float,
    solid_surface: bool,
    one_bar_temperature_k: float | None = None,
) -> Climate:
    """Giants pass their 1-bar temperature (internal heat included); solids use the greenhouse."""
    tau = greenhouse_optical_depth(atmosphere, composition, equilibrium_temperature_k) if one_bar_temperature_k is None else 0.0
    mean = surface_temperature_k(equilibrium_temperature_k, tau) if one_bar_temperature_k is None else one_bar_temperature_k
    redistribution = heat_redistribution(atmosphere.surface_pressure_bar)
    angles, annual, coldest, _ = temperature_profiles(
        mean, redistribution, locked_to_star, axial_tilt_deg, PROFILE_STEP_DEG
    )
    return _surface_climate(tau, mean, redistribution, angles, annual, coldest, atmosphere, composition,
                            locked_to_star=locked_to_star, solid_surface=solid_surface)


def _balance_temperatures(balance: Balance, angles: tuple[float, ...]) -> tuple[float, ...]:
    centres, temps = balance.geometry.centres_deg, balance.temperatures_k
    return tuple(_interpolate(centres, temps, a) for a in angles)


def _liquid_area(angles: tuple[float, ...], temps: tuple[float, ...], boil: float, locked: bool) -> float:
    return max(0.0, _fraction_below(angles, temps, boil, locked)
               - _fraction_below(angles, temps, WATER_FREEZE_K, locked))


def ocean_fraction_from_balance(balance: Balance, water_cover: float, pressure_bar: float) -> float:
    """The same liquid area reported by the final climate; the sea-ice albedo ramp is not a phase rule."""
    if water_cover <= TRACE_FRACTION or (boil := water_boiling_point_k(pressure_bar)) is None:
        return 0.0
    locked = balance.geometry.locked
    angles = _profile_angles(locked, PROFILE_STEP_DEG)
    return water_cover * _liquid_area(angles, _balance_temperatures(balance, angles), boil, locked)


def climate_from_balance(
    balance: Balance, atmosphere: Atmosphere, composition: Composition, *, axial_tilt_deg: float,
) -> Climate:
    """The present climate from the energy balance (volatiles.py): its annual-mean belt temperatures on the
    exported profile grid. The balance is annual-mean only, so the coldest season keeps the analytic
    profiles' seasonal swing below the annual mean."""
    locked = balance.geometry.locked
    mean = balance.mean_k
    redistribution = heat_redistribution(atmosphere.surface_pressure_bar)
    angles, analytic_annual, analytic_coldest, _ = temperature_profiles(
        mean, redistribution, locked, axial_tilt_deg, PROFILE_STEP_DEG)
    annual = _balance_temperatures(balance, angles)
    coldest = annual if locked else tuple(
        max(NIGHT_FLOOR_K, t - (a - c)) for t, a, c in zip(annual, analytic_annual, analytic_coldest))
    absorbed_k = (balance.absorbed_w_m2 / 4 / 5.670374419e-8) ** 0.25 if balance.absorbed_w_m2 > 0 else 0.0
    tau = (4 / 3) * ((mean / absorbed_k) ** 4 - 1) if absorbed_k > 0 else 0.0
    return replace(_surface_climate(max(0.0, tau), mean, redistribution, angles, annual, coldest, atmosphere,
                                    composition, locked_to_star=locked, solid_surface=True),
                   radiation_basis=balance.basis, solver_converged=balance.converged)


def _interpolate(xs: tuple[float, ...], ys: tuple[float, ...], x: float) -> float:
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for a, b, ya, yb in zip(xs, xs[1:], ys, ys[1:]):
        if a <= x <= b:
            return ya + (yb - ya) * (x - a) / (b - a)
    return ys[-1]


def _surface_climate(
    tau: float, mean: float, redistribution: float, angles: tuple[float, ...], annual: tuple[float, ...],
    coldest: tuple[float, ...], atmosphere: Atmosphere, composition: Composition, *, locked_to_star: bool,
    solid_surface: bool,
) -> Climate:
    """Water phase, ice, CO2 frost and lava from temperature profiles."""
    boil = water_boiling_point_k(atmosphere.surface_pressure_bar)
    frost = co2_frost_point_k(atmosphere)
    water = composition.water_coverage if solid_surface else 0.0
    ocean = ice = 0.0
    ice_line = None
    phase = "none"
    if solid_surface and water > TRACE_FRACTION:
        if boil is not None:
            ocean = water * _liquid_area(angles, annual, boil, locked_to_star)
        if atmosphere.surface_pressure_bar >= WATER_TRIPLE_POINT_BAR:
            ice_threshold = WATER_FREEZE_K
        elif atmosphere.present:
            ice_threshold = 198.0
        else:
            ice_threshold = 110.0
        ice, ice_line = _inventory_ice(angles, annual, ice_threshold, water, locked_to_star)
        if ice <= TRACE_FRACTION:  # specks this small don't count as surface ice
            ice, ice_line = 0.0, None
        if ocean > TRACE_FRACTION and ice > TRACE_FRACTION:
            phase = "liquid+ice"
        elif ocean > TRACE_FRACTION:
            phase = "liquid"
        elif ice > TRACE_FRACTION:
            phase = "ice"
        else:
            phase = "vapor"
    co2_fraction = _fraction_below(angles, coldest, frost, locked_to_star) if solid_surface and frost is not None else 0.0
    melt = (
        1.0 - _fraction_below(angles, annual, ROCK_SOLIDUS_K, locked_to_star)
        if solid_surface else 0.0
    )
    return Climate(
        greenhouse_optical_depth=tau,
        surface_temperature_k=mean,
        heat_redistribution=redistribution,
        profile_axis="stellar_angle" if locked_to_star else "latitude",
        profile_deg=angles,
        profile_k=annual,
        profile_coldest_k=coldest,
        water_boiling_point_k=boil,
        co2_frost_point_k=frost,
        ice_line_k=ice_line,
        water_phase=phase,
        ocean_fraction=ocean,
        ice_cover_fraction=ice,
        co2_frost_fraction=co2_fraction,
        melt_fraction=melt,
    )


# Cloud regime by atmosphere type: (cloud type, mean coverage, spread). Overcast decks have no spread.
CLOUD_REGIMES: dict[str, tuple[CloudType, float, float]] = {
    "NONE": ("none", 0.0, 0.0),
    "CO2_THIN": ("dust", 0.12, 0.08),
    "CO2_THICK": ("sulfuric_acid", 1.0, 0.0),
    "N2_O2": ("water", 0.55, 0.15),
    "N2": ("water", 0.35, 0.15),
    "N2_CH4": ("organic_haze", 1.0, 0.0),
    "H2O": ("steam", 1.0, 0.0),
    "SO2": ("sulfur_dioxide", 0.1, 0.05),
    "O2": ("none", 0.0, 0.0),  # abiotic oxygen worlds have lost their water: no clouds
}


def derive_sky(rng: SeededRandom, atmosphere: Atmosphere, climate: Climate) -> Sky:
    """Clouds for solid bodies. Water clouds need an evaporating water source."""
    cloud_type, mean, spread = CLOUD_REGIMES.get(atmosphere.kind, ("none", 0.0, 0.0))
    if cloud_type == "water" and climate.ocean_fraction <= 0:
        cloud_type, mean, spread = ("none", 0.0, 0.0) if atmosphere.kind == "N2" else ("water", 0.1, 0.05)
    coverage = mean if spread == 0 else min(0.98, max(0.0, mean + rng.uniform(-spread, spread)))
    return Sky(cloud_type=cloud_type, cloud_coverage=coverage)
