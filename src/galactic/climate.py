"""Climate: what a body's temperature, pressure and water do at its surface.

Inputs are physical (equilibrium temperature, atmosphere, composition, tidal lock); outputs are
the Climate and Sky records. Calibration anchors: Earth 288 K with liquid oceans and polar ice,
Venus ~735 K with no liquid water, Mars below water's triple point with CO2 frost caps.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from .model import Atmosphere, Climate, CloudType, Composition, Sky
from .procgen import SeededRandom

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
_FINE_STEP_DEG = 0.5  # internal resolution for area fractions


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


def water_boiling_point_k(pressure_bar: float) -> float | None:
    """Clausius–Clapeyron; None below the triple point, where liquid water cannot exist."""
    if pressure_bar < WATER_TRIPLE_POINT_BAR:
        return None
    return 1 / (1 / 373.15 - math.log(pressure_bar / 1.01325) / WATER_LATENT_OVER_R_K)


def co2_frost_point_k(atmosphere: Atmosphere) -> float | None:
    if not atmosphere.kind.startswith("CO2"):
        return None
    pressure = max(atmosphere.surface_pressure_bar, 1e-6)
    return 1 / (1 / CO2_SUBLIMATION_K_AT_1ATM - math.log(pressure / 1.01325) / CO2_LATENT_OVER_R_K)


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
    """Annual-mean and coldest-season temperature by latitude.

    Local radiative balance T ∝ ((1−r)·Q + r·S/4)^¼ with Q the daily-mean insolation through the
    year. Q averages to S/4 over the sphere and the year, so T⁴ averages to mean⁴ exactly.
    Obliquity past 90° gives the same insolation as its supplement.
    """
    obliquity = min(axial_tilt_deg, 180 - axial_tilt_deg)
    declinations = [math.degrees(math.asin(math.sin(math.radians(obliquity)) * math.sin(2 * math.pi * k / _SEASONS)))
                    for k in range(_SEASONS)]
    # daily_insolation, inlined with each latitude's and season's trig computed once (this loop is
    # most of a system's generation time). Same operations in the same order: identical results.
    seasons = [(math.sin(dec), math.cos(dec), math.tan(dec)) for dec in map(math.radians, declinations)]
    scale = mean_k * 4 ** 0.25
    annual, coldest = [], []
    for latitude in angles:
        lat = math.radians(max(-89.9, min(89.9, latitude)))
        sin_lat, cos_lat, minus_tan_lat = math.sin(lat), math.cos(lat), -math.tan(lat)
        temps = []
        for sin_dec, cos_dec, tan_dec in seasons:
            x = minus_tan_lat * tan_dec
            if x >= 1:
                q = 0.0  # polar night
            else:
                h0 = math.pi if x <= -1 else math.acos(x)
                q = (h0 * sin_lat * sin_dec + cos_lat * cos_dec * math.sin(h0)) / math.pi
            temps.append(max(NIGHT_FLOOR_K, scale * ((1 - redistribution) * q + redistribution / 4) ** 0.25))
        annual.append(sum(temps) / len(temps))
        coldest.append(min(temps))
    return tuple(annual), tuple(coldest)


def _star_locked_profile(angles: tuple[float, ...], mean_k: float, redistribution: float) -> tuple[float, ...]:
    """Temperature by angle from the substellar point; no seasons. T⁴ area-mean equals mean⁴."""
    shape = [((1 - redistribution) * max(math.cos(math.radians(a)), 0.0) + redistribution / 4) ** 0.25 for a in angles]
    weights = [math.sin(math.radians(a)) for a in angles]
    mean_t4 = sum(w * s**4 for w, s in zip(weights, shape)) / sum(weights)
    return tuple(mean_k * s / mean_t4**0.25 for s in shape)


def temperature_profiles(
    mean_k: float, redistribution: float, locked_to_star: bool, axial_tilt_deg: float, step_deg: float
) -> tuple[tuple[float, ...], tuple[float, ...], tuple[float, ...], tuple[float, ...]]:
    """Angles, annual-mean temperatures, coldest-season temperatures, and area weights."""
    span = 180.0 if locked_to_star else 90.0
    count = round(span / step_deg) + 1
    angles = tuple(span * i / (count - 1) for i in range(count))
    if locked_to_star:
        annual = _star_locked_profile(angles, mean_k, redistribution)
        coldest = annual
        weights = tuple(math.sin(math.radians(a)) for a in angles)
    else:
        annual, coldest = _rotator_profiles(angles, mean_k, redistribution, axial_tilt_deg)
        weights = tuple(math.cos(math.radians(a)) for a in angles)
    return angles, annual, coldest, weights


def _area_fraction(temps: tuple[float, ...], weights: tuple[float, ...], predicate: Callable[[float], bool]) -> float:
    total = sum(weights)
    return sum(w for t, w in zip(temps, weights) if predicate(t)) / total if total else 0.0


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
    fine_angles, fine, fine_coldest, weights = temperature_profiles(
        mean, redistribution, locked_to_star, axial_tilt_deg, _FINE_STEP_DEG)
    if locked_to_star:  # normalised over its own grid, so the export profile is computed separately
        angles, annual, coldest, _ = temperature_profiles(mean, redistribution, True, axial_tilt_deg, PROFILE_STEP_DEG)
    else:  # every 5° latitude is on the 0.5° grid, so the export profile is a subsample
        stride = round(PROFILE_STEP_DEG / _FINE_STEP_DEG)
        angles, annual, coldest = fine_angles[::stride], fine[::stride], fine_coldest[::stride]

    boil = water_boiling_point_k(atmosphere.surface_pressure_bar)
    frost = co2_frost_point_k(atmosphere)

    def area(predicate: Callable[[float], bool], temps: tuple[float, ...] = fine) -> float:
        return _area_fraction(temps, weights, predicate)

    water = composition.water_coverage if solid_surface else 0.0
    ocean = ice = 0.0
    ice_line = None
    phase = "none"
    if water > TRACE_FRACTION:
        liquid = area(lambda t: WATER_FREEZE_K <= t < boil) if boil is not None else 0.0
        ocean = water * liquid
        # Ice stability depends on the pressure regime: liquid-water freezing above the
        # triple point, the Mars-like frost point below it, and cold traps without air.
        if atmosphere.surface_pressure_bar >= WATER_TRIPLE_POINT_BAR:
            ice_threshold = WATER_FREEZE_K
        elif atmosphere.present:
            ice_threshold = 198.0
        else:
            ice_threshold = 110.0
        stable = [(t, w) for t, w in zip(fine, weights) if t < ice_threshold]
        stable.sort(key=lambda tw: tw[0])
        available = sum(w for _, w in stable)
        target = min(available, water * sum(weights))
        covered = 0.0
        for temperature, weight in stable:
            if covered >= target:
                break
            covered += min(weight, target - covered)
            ice_line = temperature
        ice = covered / sum(weights) if weights else 0.0
        if ocean > TRACE_FRACTION and ice > TRACE_FRACTION:
            phase = "liquid+ice"
        elif ocean > TRACE_FRACTION:
            phase = "liquid"
        elif ice > TRACE_FRACTION:
            phase = "ice"
        else:
            phase = "vapor"  # boiled off, or sublimated with no air to hold it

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
        # CO2 frost is seasonal (Mars): its extent is where the coldest season drops below the frost point.
        co2_frost_fraction=area(lambda t: t < frost, fine_coldest) if frost is not None and solid_surface else 0.0,
        melt_fraction=area(lambda t: t >= ROCK_SOLIDUS_K) if solid_surface else 0.0,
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
