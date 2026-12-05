"""Surfaces and giant atmospheres: what composition and climate look like from orbit."""

from __future__ import annotations

import math

from .bombardment import CraterRecord, max_basin_km
from .climate import OXIDIZING_ATMOSPHERES
from .model import Atmosphere, Climate, Composition, GiantAtmosphere, Sky, Surface
from .procgen import SeededRandom

EARTH_GRAVITY = 9.81
LUNA_MASS_KG = 7.342e22
JUPITER_MASS_KG = 1.898e27
IO_RADIUS_KM = 1821.6
IO_SEMI_MAJOR_AXIS_KM = 421_700.0

# How strongly a bulk fraction shows up as surface area (bulk iron is mostly in the core, surface
# sulfur and ice are bright veneers). Heuristic table; tune here, not in renderers.
SURFACE_EXPRESSION = {"water_ice": 2.2, "sulfur": 3.0, "carbon": 2.0, "iron": 0.8}
VACUUM_ICE_STABLE_K = 150.0  # bare water ice survives sublimation over geologic time below this


def tidal_heating_relative_to_io(parent_mass_kg: float, radius_km: float, semi_major_axis_km: float) -> float:
    """Tidal dissipation ∝ M_p^2.5 R^5 a^-7.5 (forced eccentricity assumed similar); Io = 1."""
    return (
        (parent_mass_kg / JUPITER_MASS_KG) ** 2.5
        * (radius_km / IO_RADIUS_KM) ** 5
        * (IO_SEMI_MAJOR_AXIS_KM / semi_major_axis_km) ** 7.5
    )


def surface_materials(
    composition: Composition, climate: Climate, atmosphere: Atmosphere, tidal_heating_io: float
) -> tuple[dict[str, float], bool]:
    """Area fractions of surface materials, and whether the surface chemistry is oxidizing."""
    oxidizing = atmosphere.kind in OXIDIZING_ATMOSPHERES or composition.water_coverage > 0.01
    cold = climate.surface_temperature_k < VACUUM_ICE_STABLE_K
    raw = {
        "water_ice": min(1.0, composition.ice * SURFACE_EXPRESSION["water_ice"]) if cold else 0.0,
        # Tidal volcanism (Io) paints the surface with sulfur regardless of bulk sulfur.
        "sulfur": composition.sulfur * SURFACE_EXPRESSION["sulfur"] + min(tidal_heating_io, 1.0),
        "carbon" if not cold else "tholins": (composition.carbon + composition.organic_haze) * SURFACE_EXPRESSION["carbon"],
        "hematite" if oxidizing else "metal": composition.iron * SURFACE_EXPRESSION["iron"],
    }
    raw["silicate"] = max(0.15, 1 - sum(raw.values()))
    total = sum(raw.values())
    return {name: value / total for name, value in raw.items() if value > 0}, oxidizing


ICE_TIDAL_RESPONSE = 50.0  # ice shells fracture and convect at ~2% of Io's heating (Europa ≈ 0.014 Io)


def resurfacing_rate(mass_kg: float, climate: Climate, tidal_heating_io: float, *, icy: bool) -> float:
    """Renewal, 0..1: tidal volcanism (or ice tectonics), molten surfaces, liquid-water erosion, and the
    internal heat of large planets (small bodies go quiet and keep their craters; Venus-sized ones keep
    repaving)."""
    internal = 1 - min(1.0, max(0.0, 1.3 - 0.35 * math.log10(mass_kg / LUNA_MASS_KG)))
    tidal = tidal_heating_io * (ICE_TIDAL_RESPONSE if icy else 1.0)
    return min(1.0, max(tidal, 2 * climate.melt_fraction, 0.6 * min(1.0, climate.ocean_fraction / 0.1), internal))


def derive_surface(
    rng: SeededRandom,
    *,
    radius_km: float,
    surface_gravity_m_s2: float,
    composition: Composition,
    atmosphere: Atmosphere,
    climate: Climate,
    tidal_heating_io: float,
    resurfacing: float,
    craters: CraterRecord,
) -> Surface:
    materials, oxidizing = surface_materials(composition, climate, atmosphere, tidal_heating_io)
    if composition.water_coverage > 0.01:
        basin = composition.water_coverage
    else:  # dry lowland maria; icy crusts relax their basins away
        basin = rng.uniform(0.1, 0.4) * (1 - materials.get("water_ice", 0.0))
    return Surface(
        basin_fraction=basin,
        materials=materials,
        oxidizing=oxidizing,
        tidal_heating_io=tidal_heating_io,
        resurfacing=resurfacing,
        crater_density=craters.crater_density,
        relief_scale=min(3.0, max(0.5, (EARTH_GRAVITY / surface_gravity_m_s2) ** 0.35)),
        biosphere=atmosphere.kind == "N2_O2" and climate.ocean_fraction > 0.01,
        basins=craters.basins,
        max_basin_km=max_basin_km(radius_km),
        last_global_reset_myr=craters.last_global_reset_myr,
    )


# Sudarsky et al. (2000) giant-planet classes by equilibrium temperature.
SUDARSKY_CLASSES = ((150.0, "I", "ammonia", 1.0), (350.0, "II", "water", 1.0), (800.0, "III", "none", 0.0),
                    (1400.0, "IV", "none", 0.0), (math.inf, "V", "silicate", 1.0))


def _smooth(edge0: float, edge1: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3 - 2 * t)


# Giants still radiate heat of formation. Jupiter T_int ≈ 100 K at 4.6 Gyr; cooling models give
# roughly T_int ∝ M^0.3 · t^-0.3. The spread covers Uranus's anomalously cold interior (~0.6×)
# and Neptune's warm one (~1.3×).
JUPITER_INTERNAL_K = 100.0
ONE_BAR_OVER_EFFECTIVE = 1.33  # 1-bar temperature / T_eff for Sol's giants (1.22–1.41)


def derive_giant(
    rng: SeededRandom, type_code: str, equilibrium_temperature_k: float, composition: Composition,
    mass_kg: float, age_years: float,
) -> tuple[GiantAtmosphere, Sky]:
    teq = equilibrium_temperature_k
    _, cls, cloud, coverage = next(row for row in SUDARSKY_CLASSES if teq < row[0])
    # Methane absorbs red; it shows once the cloud deck sits deep enough (cold) — ice giants most.
    methane = (1.0 if composition.has_methane else 0.0) * _smooth(80, 40, teq) * (1.0 if type_code == "IG" else 0.6)
    internal = (JUPITER_INTERNAL_K * (mass_kg / JUPITER_MASS_KG) ** 0.3 * (age_years / 4.6e9) ** -0.3
                * rng.uniform(0.6, 1.35))
    giant = GiantAtmosphere(
        sudarsky_class=cls,
        methane_absorption=methane,
        chromophore_haze=min(1.0, 3 * (composition.organic_haze + composition.carbon)),
        thermal_glow=_smooth(900, 1800, teq),
        internal_temperature_k=internal,
        effective_temperature_k=(teq**4 + internal**4) ** 0.25,
    )
    return giant, Sky(cloud_type=cloud, cloud_coverage=coverage)
