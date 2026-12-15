"""The generation cascade.

Pick a star, a planet type and an orbital distance; everything else follows:
mass → composition → density → radius → albedo → atmosphere → climate → surface or
giant atmosphere → sky → spin → illumination. Where physics leaves a spread, procgen tables
(solar's, in procgen.py) draw the value.

Sol-calibrated tables (planet type, atmosphere type) are keyed on orbital distance in AU. We
feed them the insolation-equivalent distance d/√L, so a K dwarf's habitable zone behaves like
Sol's instead of being scorched or frozen by raw AU.

Catalog bodies use the same cascade: `known` values override individual steps and every step
that had to be drawn is listed in Body.estimated.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Callable, Collection, Iterable, Iterator
from dataclasses import dataclass, replace
from itertools import count
from typing import Any

from . import population, volatiles
from . import procgen as pg
from .atmospheres import (
    OXYGENATION_DELAY_GYR, OXYGENIC_LIFE_CHANCE, retention_probability, solid_atmosphere_type,
)
from .belts import BeltSupply, impact_debris, inner_belt, outer_belt, plan_dwarfs
from .bombardment import (
    SNOW_LINE_EQUIVALENT_AU, Impact, Target, bombard, crater_record, embryo_impact, sample_impacts,
)
from .climate import TRACE_FRACTION, WATER_TRIPLE_POINT_BAR, derive_climate, derive_sky
from .galaxy import MILKY_WAY, GalaxySpec, draw_setting, setting_at
from .history import (
    IMPACT_DISK_MASS_RATIO, SatellitePlan, apply_impacts_to_spin, log_uniform, plan_satellites, poisson,
    roll_events, with_resonance_gaps,
)
from .model import (
    BELT_TYPE, Atmosphere, Belt, Body, Climate, Composition, Event, GalacticSetting, Illumination, Orbit, Spin, Star,
    StarSystem,
)
from .names import letters, roman
from .orbits import (
    AU_KM, EARTH_IRRADIANCE_W_M2, G, TidalSpinBudget, generate_spin, irradiance_w_m2,
    orbital_period_days, planetshine_ratio, rayleigh, regular_moon_plane, star_angular_diameter_deg,
    subsolar_latitude_deg, terminator_width_deg,
)
from .procgen import SeededRandom
from .stellar_history import RemnantHost
from .stars import (
    R_SUN_KM, KnownPlanet, RealStar, StarLike, kroupa_mass, lifetime_gyr, main_sequence_star, mass_for_temperature,
)
from .surface import (
    ONE_BAR_OVER_EFFECTIVE, derive_giant, derive_surface, resurfacing_rate, tidal_heating_relative_to_io,
)

M_SUN = 1.989e30
M_EARTH = 5.972e24
R_EARTH_KM = 6371.0
GAS_TYPES = frozenset({"GG", "IG"})
COMPRESSED_SOLID_TYPES = frozenset({"SI", "TE", "SE", "CT"})
# Rocky planets whose atmosphere, water and climate come from a volatile history (volatiles.py). Silicate
# remnants and chthonian cores keep the drawn atmosphere until their inventories are modelled.
VOLATILE_TYPES = frozenset({"TE", "SE"})
MOON_ATMOSPHERE_CHANCE = {"O": 0.5, "T": 0.3}  # from solar's generate_moon_properties
NO_ATMOSPHERE = Atmosphere("NONE", 0.0, 0.0, 0.0, 0.0)
MUTUAL_HILL_SPACING = 10  # same conservative clearance used for fill-ins around known planets
COLD_HILL_SPACING = 2 * math.sqrt(3)  # circular pair benchmark, not a long-term stability guarantee
COLD_PRECURSOR_EXCESS = 0.10  # extra RV/imaging and microlensing draws before encounter losses
# Bond albedo of global cloud decks: Venus 0.76 (sulfuric acid), Titan 0.22–0.27 (organic haze).
CLOUD_DECK_ALBEDO = {"CO2_THICK": 0.75, "H2O": 0.7, "N2_CH4": 0.24}
SPACE_WEATHERING = (0.4, 0.6)  # airless silicate surfaces darken (Moon 0.12, Mercury 0.09)
VOLATILE_FROST_K = 60.0  # below this N2, CH4 and CO condense as bright surface frost
WATER_FREEZING_K = 273.15
DISK_EDGE_AU = 50.0  # Sol's planetesimal disk ends near the Kuiper cliff; disk radii ∝ M★^0.7 (Andrews 2020)
STELLAR_SURFACE_MARGIN = 1.2  # no orbit (or periapsis) within this many stellar radii
# A white dwarf's planets are its progenitor's survivors. The asymptotic giant branch draws in planets on
# circular orbits out to an initial radius growing with the star's and the planet's mass: Jovian planets
# 2.6 AU around a 1 M☉ star to 5 AU around a 5 M☉ star, terrestrial ones 1.5 to 2.8 AU (Mustill & Villaver
# 2012 [185], §VI). Between those masses the reach interpolates linearly in log star mass and log planet
# mass (a design choice); outside them the nearest end holds. Eccentric orbits reach up to 0.6 AU further
# (their §IV.2), which is left out.
ENGULFMENT_STAR_MSUN = (1.0, 5.0)
ENGULFMENT_PLANET_EARTH = (1.0, 318.0)
ENGULFMENT_REACH_AU = ((1.5, 2.8), (2.6, 5.0))  # (terrestrial, Jovian) × (1 M☉, 5 M☉)
# Adjacent planets: dimensionless spacing D = 2(a₂ − a₁)/(a₂ + a₁) is log-normal, log₁₀ D ~ N(−0.39, 0.18):
# EPOS's fit to Kepler DR25 multis (Mulders et al. 2018 [97], Table 2), peaking at period ratio ~1.8.
SPACING_LOG10_D, SPACING_SIGMA_DEX = -0.39, 0.18


def next_semi_major_axis(rng: SeededRandom, inner_au: float) -> float:
    """The next planet out: D drawn from EPOS's log-normal, kept below 2 (the infinite-orbit limit)."""
    while True:
        log_d = rng.gauss(SPACING_LOG10_D, SPACING_SIGMA_DEX)
        if log_d < math.log10(2):
            spacing = 10**log_d
            return inner_au * (2 + spacing) / (2 - spacing)


def classified_planet_type(drawn_type: str, mass_kg: float) -> str:
    """Return the physics class exposed by a generated planet."""
    if drawn_type == "CT":
        return "CT"
    if drawn_type in {"SI", "TE", "SE"}:
        return "TE" if mass_kg < 2.0 * M_EARTH else "SE"
    return drawn_type


def generation_spectral_class(star: Star) -> str:
    """The nearest main-sequence class for tables that have no white- or brown-dwarf row."""
    if star.spectral_class in "OBAFGKM":
        return star.spectral_class
    return "M" if star.spectral_class in {"L", "T", "Y"} else "G"


def rocky_radius_km(rng: SeededRandom, mass_kg: float, iron_fraction: float) -> float:
    """Self-compressed rocky planets: R = (1.07 − 0.21·CMF)·M^(1/3.7) in Earth units (Zeng,
    Sasselov & Jacobsen 2016), consistent with Otegi et al. (2020)'s rocky R ∝ M^0.29, with ~3%
    population scatter. Core mass fraction from the bulk iron fraction; Earth (0.33) gives 1.00."""
    core_mass_fraction = min(0.9, max(0.0, iron_fraction))
    return R_EARTH_KM * (1.07 - 0.21 * core_mass_fraction) * (mass_kg / M_EARTH) ** (1 / 3.7) * rng.gauss(1.0, 0.03)


def settle_albedo(rng: SeededRandom, albedo: float, atmosphere: Atmosphere, composition: Composition, *,
                  equilibrium_temperature_k: float, tidal_heating_io: float = 0.0) -> float:
    """Adjust procgen's composition albedo for what actually faces space."""
    if atmosphere.kind in CLOUD_DECK_ALBEDO:
        return CLOUD_DECK_ALBEDO[atmosphere.kind] * rng.uniform(0.92, 1.08)
    if tidal_heating_io >= 0.3:
        return rng.uniform(0.5, 0.7)  # fresh volcanic sulfur frost (Io 0.63)
    if composition.ice >= 0.2 and equilibrium_temperature_k < VOLATILE_FROST_K:
        return rng.uniform(0.6, 0.85)  # N2/CH4/CO frost on cold ice (Pluto 0.72, Triton 0.76 Bond)
    if not atmosphere.present and composition.ice < 0.2:
        return albedo * rng.uniform(*SPACE_WEATHERING)
    return albedo


def make_star(rng: SeededRandom, name: str, spectral_class: str | None = None) -> Star:
    """A main-sequence star: by default a Kroupa-IMF mass; for a requested class, a temperature inside
    that class's range, turned into the mass that has it. Everything else follows from the mass."""
    if spectral_class is None:
        return main_sequence_star(name, kroupa_mass(rng))
    low, high = pg.STAR_TYPE_TEMPERATURE_RANGES[spectral_class]
    return main_sequence_star(name, mass_for_temperature(rng.uniform(low, min(high, 45000.0))))


def insolation_equivalent_au(star: Star, distance_au: float) -> float:
    return distance_au / math.sqrt(star.luminosity_solar)


def composition_from(raw: dict[str, Any]) -> Composition:
    sulfur = raw.get("has_sulfur", 0.0)
    return Composition(
        iron=float(raw.get("iron_content", 0.0)),
        ice=float(raw.get("ice_content", 0.0)),
        water_coverage=float(raw.get("water_coverage", 0.0)),
        carbon=float(raw.get("carbon_content", 0.0)),
        organic_haze=float(raw.get("organic_haze", 0.0)),
        # Catalog XML stores sulfur as a boolean: read "true" as a trace, like procgen's 0–0.2 range.
        sulfur=0.1 if sulfur is True else 0.0 if sulfur is False else float(sulfur),
        has_methane=bool(raw.get("has_methane", False)),
    )


def build_atmosphere(rng: SeededRandom, kind: str, mass_kg: float, radius_km: float, temperature_k: float,
                     pressure_bar: float | None = None) -> Atmosphere:
    if kind == "NONE":
        return NO_ATMOSPHERE
    mean_mass = pg.ATMOSPHERE_MOLECULAR_MASSES[kind]
    pressure = pressure_bar if pressure_bar is not None else rng.uniform(*pg.ATMOSPHERE_PRESSURE_RANGES[kind])
    gravity = G * mass_kg / (radius_km * 1000) ** 2
    scale_height = pg.calculate_scale_height_km(temperature_k, mean_mass, gravity)
    return Atmosphere(kind, pressure, mean_mass, scale_height, pg.calculate_atmosphere_height_km(scale_height, pressure))


def radius_from_density_km(mass_kg: float, density_kg_m3: float) -> float:
    return (3 * mass_kg / (4 * math.pi * density_kg_m3)) ** (1 / 3) / 1000


class _Inputs:
    """Catalog values win; anything drawn instead is recorded as estimated (catalog bodies only)."""

    def __init__(self, known: dict[str, Any] | None):
        self.known = known or {}
        self.is_catalog = known is not None
        self.estimated: list[str] = []

    def pick(self, key: str, draw: Callable[[], Any]) -> Any:
        if key in self.known and self.known[key] is not None:
            return self.known[key]
        if self.is_catalog:
            self.estimated.append(key)
        return draw()

    def spin(self, initial: Spin, evolved: Spin, budget: TidalSpinBudget) -> Spin:
        measured_period = self.known.get("rotation_period_hours")
        # A modeled synchronous state cannot override an observed period or explicit non-lock.
        lock = self.pick("tidal_lock", lambda: evolved.tidal_lock if measured_period is None else "none")
        resonance = self.known.get("spin_orbit_ratio") if measured_period is not None else evolved.spin_orbit_ratio
        if lock != "none":
            fallback_period, fallback_tilt = budget.period_hours, 0.0
        elif evolved.tidal_lock != "none":
            fallback_period, fallback_tilt = initial.rotation_period_hours, initial.axial_tilt_deg
        else:
            fallback_period, fallback_tilt = evolved.rotation_period_hours, evolved.axial_tilt_deg
        return Spin(
            self.pick("rotation_period_hours", lambda: fallback_period),
            self.pick("axial_tilt_deg", lambda: fallback_tilt),
            self.pick("pole_longitude_deg", lambda: evolved.pole_longitude_deg),
            lock,
            resonance if lock == "none" else None,
        )

    def resonance_rng(self, rng: SeededRandom, budget: TidalSpinBudget) -> SeededRandom | None:
        if budget.triaxiality and budget.eccentricity and self.known.get("rotation_period_hours") is None:
            return rng.fork("spin-orbit capture")
        return None


def _spin_budget(
    orbit: Orbit, mass: float, radius: float, star: Star, parent: Body | None,
    distance_au: float, albedo: float, atmosphere: Atmosphere, composition: Composition,
    initial_spin: Spin, *, giant: bool = False,
) -> TidalSpinBudget:
    # Fix the liquid inventory at its pre-tidal climate to avoid a spin/climate feedback loop.
    ocean = 0.0
    if (not giant and atmosphere.kind != "H2_HE" and composition.water_coverage > TRACE_FRACTION
            and atmosphere.surface_pressure_bar >= WATER_TRIPLE_POINT_BAR):
        teq = pg.calculate_equilibrium_temperature(star.temperature_k, star.radius_km, distance_au, albedo)
        ocean = derive_climate(teq, atmosphere, composition, locked_to_star=False,
                               axial_tilt_deg=initial_spin.axial_tilt_deg, solid_surface=True).ocean_fraction
    flux = irradiance_w_m2(star, distance_au) if parent is None and not giant and atmosphere.present else 0.0
    return TidalSpinBudget.for_orbit(orbit, mass, radius, parent.mass_kg if parent else star.mass_kg,
                                    target="parent" if parent else "star", giant=giant,
                                    ocean_fraction=ocean, atmosphere=atmosphere, stellar_flux=flux)


def view_seed(*parts: Any) -> int:
    """uint32 from canonical physical inputs (names excluded): same physics → same view."""
    def canon(value: Any) -> Any:
        if isinstance(value, float):
            return float(f"{value:.6g}")
        if isinstance(value, (list, tuple)):
            return [canon(v) for v in value]
        if isinstance(value, dict):
            return {k: canon(value[k]) for k in sorted(value)}
        if hasattr(value, "__dataclass_fields__"):
            return canon({k: getattr(value, k) for k in value.__dataclass_fields__})
        return value
    text = json.dumps(canon(list(parts)), sort_keys=True, separators=(",", ":"))
    return int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)


def vagrant_target(
    star: Star, *, mass_kg: float, radius_km: float, density_kg_m3: float, heliocentric_distance_au: float,
    age_years: float, stellar_density: float, icy: bool, parent: Body | None = None, moon_orbit_km: float = 0.0,
    supply: BeltSupply | None = None,
) -> Target:
    """What the vagrant reservoir sees: the body, its heliocentric motion, a moon's parent's pull, and the
    belts that feed it (Sol's when `supply` is None)."""
    supply = supply or BeltSupply()
    d_eq = insolation_equivalent_au(star, heliocentric_distance_au)
    return Target(
        mass_kg=mass_kg, radius_km=radius_km, density_kg_m3=density_kg_m3,
        orbital_speed_km_s=math.sqrt(G * star.mass_kg / (heliocentric_distance_au * AU_KM * 1000)) / 1000,
        insolation_equivalent_au=d_eq,
        age_years=age_years, stellar_density=stellar_density,
        parent_escape_km_s=math.sqrt(2 * G * parent.mass_kg / (moon_orbit_km * 1000)) / 1000 if parent else 0.0,
        icy=icy, reservoir_scale=(star.mass_kg / M_SUN) ** 0.3 / math.sqrt(star.luminosity_solar),
        inside_disk=heliocentric_distance_au <= DISK_EDGE_AU * (star.mass_kg / M_SUN) ** 0.7,
        local_supply=supply.inner if d_eq < SNOW_LINE_EQUIVALENT_AU else supply.outer, comet_supply=supply.outer)


def assemble(
    *, rng: SeededRandom, name: str, kind: str, type_code: str, source: str, star: Star, parent: Body | None,
    mass_kg: float, radius_km: float, density_kg_m3: float, albedo: float, composition: Composition,
    atmosphere: Atmosphere, orbit: Orbit, heliocentric_distance_au: float, heliocentric_longitude_deg: float,
    spin: Spin, age_years: float, estimated: tuple[str, ...] = (), stellar_density: float = 1.0,
    giant_impacts: tuple[Event, ...] = (), surface_reset_myr: float | None = None,
    belt_supply: BeltSupply | None = None, climate: Climate | None = None, impacts: tuple[Impact, ...] | None = None,
    biosphere: bool | None = None, liquid_water_gyr: float | None = None,
) -> Body:
    """Derive everything that follows from a body's physical inputs. A volatile history supplies the
    present ``climate`` and the full ``impacts`` list it ran through; the crater record then comes from
    those same impacts. It also says whether a biosphere lives there (else: N2–O2 air over open water) and
    how long surface water was liquid (else: the body's age if water is liquid now, otherwise none)."""
    teq = pg.calculate_equilibrium_temperature(star.temperature_k, star.radius_km, heliocentric_distance_au, albedo)
    gravity = G * mass_kg / (radius_km * 1000) ** 2
    is_gas = type_code in GAS_TYPES or atmosphere.kind == "H2_HE"
    locked_to_star = spin.tidal_lock == "star"
    seed = view_seed(type_code, mass_kg, radius_km, composition, atmosphere.kind,
                     atmosphere.surface_pressure_bar, orbit.semi_major_axis_km, star.temperature_k)
    if is_gas:
        giant, sky = derive_giant(
            rng, type_code, teq, composition, mass_kg, age_years,
            radius_km=radius_km, rotation_period_hours=spin.rotation_period_hours,
            tidally_locked=locked_to_star, weather_seed=seed,
        )
        climate = derive_climate(teq, atmosphere, composition, locked_to_star=locked_to_star,
                                 axial_tilt_deg=spin.axial_tilt_deg, solid_surface=False,
                                 one_bar_temperature_k=giant.effective_temperature_k * ONE_BAR_OVER_EFFECTIVE)
        surface = None
    else:
        giant = None
        if climate is None:
            climate = derive_climate(teq, atmosphere, composition, locked_to_star=locked_to_star,
                                     axial_tilt_deg=spin.axial_tilt_deg, solid_surface=True)
        sky = derive_sky(rng, atmosphere, climate)
        tidal = tidal_heating_relative_to_io(parent.mass_kg, radius_km, orbit.semi_major_axis_km) if parent else 0.0
        resurfacing = resurfacing_rate(mass_kg, climate, tidal, icy=composition.ice >= 0.3)
        # Vagrants see the body's heliocentric motion; a moon's parent focuses them onto it.
        target = vagrant_target(star, mass_kg=mass_kg, radius_km=radius_km, density_kg_m3=density_kg_m3,
                                heliocentric_distance_au=heliocentric_distance_au, age_years=age_years,
                                stellar_density=stellar_density, icy=composition.ice >= 0.3, parent=parent,
                                moon_orbit_km=orbit.semi_major_axis_km, supply=belt_supply)
        if impacts is not None:
            craters = crater_record(
                SeededRandom(seed, "craters"), target, impacts, climate=climate, composition=composition,
                resurfacing=resurfacing, tidal_heating_io=tidal, surface_pressure_bar=atmosphere.surface_pressure_bar,
                freeze_k=WATER_FREEZING_K, reset_myr=surface_reset_myr)
        else:
            embryos = tuple(embryo_impact(target, e.mass_kg, e.time_myr)
                            for e in giant_impacts if e.kind == "giant_impact")
            craters = bombard(
                SeededRandom(seed, "bombardment"), target, embryos, climate=climate,
                composition=composition, resurfacing=resurfacing, tidal_heating_io=tidal,
                surface_pressure_bar=atmosphere.surface_pressure_bar, freeze_k=WATER_FREEZING_K,
                reset_myr=surface_reset_myr)
        if liquid_water_gyr is None:  # no volatile history: water liquid now is taken to be as old as the body
            liquid_water_gyr = age_years / 1e9 if climate.ocean_fraction > 0.01 else 0.0
        surface = derive_surface(rng, radius_km=radius_km, surface_gravity_m_s2=gravity, composition=composition,
                                 atmosphere=atmosphere, climate=climate, tidal_heating_io=tidal,
                                 resurfacing=resurfacing, craters=craters, liquid_water_gyr=liquid_water_gyr,
                                 exposed_core=type_code == "M",  # the metallic variety: a bare core fragment
                                 biosphere=biosphere)
    irradiance = irradiance_w_m2(star, heliocentric_distance_au)
    star_diameter = star_angular_diameter_deg(star, heliocentric_distance_au)
    illumination = Illumination(
        irradiance_w_m2=irradiance,
        insolation_earth=irradiance / EARTH_IRRADIANCE_W_M2,
        star_angular_diameter_deg=star_diameter,
        terminator_width_deg=terminator_width_deg(star_diameter, atmosphere, radius_km),
        planetshine_ratio=planetshine_ratio(parent.albedo, parent.radius_km, orbit.semi_major_axis_km) if parent else 0.0,
        subsolar_latitude_deg=subsolar_latitude_deg(spin.axial_tilt_deg, spin.pole_longitude_deg, heliocentric_longitude_deg),
    )
    return Body(
        name=name, kind=kind, type_code=type_code, source=source, star=star.name,
        parent=parent.name if parent else None, mass_kg=mass_kg, radius_km=radius_km,
        density_kg_m3=density_kg_m3, albedo=albedo, equilibrium_temperature_k=teq,
        surface_gravity_m_s2=gravity, escape_velocity_km_s=pg.calculate_escape_velocity_km_s(mass_kg, radius_km),
        composition=composition, atmosphere=atmosphere, orbit=orbit,
        heliocentric_distance_au=heliocentric_distance_au, spin=spin, climate=climate,
        illumination=illumination, sky=sky, surface=surface, giant=giant, estimated=estimated,
        view_seed=seed,
    )


def _system_eccentricity(rng: SeededRandom, star: Star, radius_km: float, period_days: float,
                         distance_au: float, *, rv: bool) -> float:
    # At periapsis the centers must be farther apart than the sum of the radii.
    limit = 1 - (star.radius_km + radius_km) / (distance_au * AU_KM)
    if rv:
        return population.rv_eccentricity(rng, limit)
    radius_earth = radius_km / R_EARTH_KM
    if (1 <= period_days <= 100 and 0.5 <= radius_earth <= 16
            and 4700 <= star.temperature_k <= 6500 and 0.7 <= star.radius_km / R_SUN_KM <= 1.4
            and 100 * G * star.mass_kg / (1000 * star.radius_km)**2 > 1e4):  # log g > 4 in cgs
        return population.kepler_eccentricity(rng, radius_earth, period_days, limit)
    return rayleigh(rng, 0.05, 0.6)


def _draw_type(
    rng: SeededRandom, inputs: _Inputs, star: Star, distance_au: float, *, planet_type: str | None,
    mass_prior_kg: float | None, metallicity_dex: float,
) -> tuple[population.DrawnPlanet | None, str]:
    """A survey draw where one applies, else the catalog's type or procgen's table. These are the first
    draws on a planet's stream, so a fresh copy of the stream previews the type before the planet exists."""
    d_eq = insolation_equivalent_au(star, distance_au)
    survey = None
    if not inputs.is_catalog and planet_type is None:
        period = orbital_period_days(distance_au * AU_KM, star.mass_kg)
        survey = (population.draw(rng, temperature_k=star.temperature_k, period_days=period, insolation_earth=d_eq**-2)
                  if mass_prior_kg is None else population.cold_body(rng, mass_prior_kg / M_EARTH))
    ptype = (survey.type_code if survey is not None else
             inputs.pick("type_code", lambda: planet_type or pg.generate_planet_type(
                 rng, d_eq, generation_spectral_class(star), metallicity_dex)))
    return survey, ptype


def generate_planet(
    rng: SeededRandom, star: Star, distance_au: float, name: str, *, age_years: float,
    planet_type: str | None = None, known: dict[str, Any] | None = None, with_moons: bool = True,
    stellar_density: float = 1.0, history: tuple[Event, ...] = (), metallicity_dex: float = 0.0,
    mass_prior_kg: float | None = None, system_eccentricity: bool = False, belt_supply: BeltSupply | None = None,
    survey_prior: population.DrawnPlanet | None = None, host: RemnantHost | None = None,
    eccentricity_prior: float | None = None,
) -> Body:
    """``host``: around a white dwarf, the progenitor its planet lived with first (volatile history)."""
    inputs = _Inputs(known)
    d_eq = insolation_equivalent_au(star, distance_au)
    generation_class = generation_spectral_class(star)
    period = orbital_period_days(distance_au * AU_KM, star.mass_kg)
    if survey_prior is None:
        formation_star = star if host is None else main_sequence_star(star.name, host.progenitor_mass_msun)
        formation_au = distance_au if host is None else distance_au / host.orbit_expansion
        survey, ptype = _draw_type(rng, inputs, formation_star, formation_au, planet_type=planet_type,
                                   mass_prior_kg=mass_prior_kg, metallicity_dex=metallicity_dex)
    else:
        survey, ptype = survey_prior, survey_prior.type_code
    raw_composition = pg.generate_composition(rng, ptype)
    composition = inputs.pick("composition", lambda: composition_from(raw_composition))
    if survey is not None:
        mass = survey.mass_earth * M_EARTH
        radius = survey.radius_earth * R_EARTH_KM
    else:
        props = pg.PLANET_PROPERTIES_BY_TYPE[ptype]
        mass = inputs.pick("mass_kg", lambda: (mass_prior_kg if mass_prior_kg is not None else
                                               log_uniform(rng, *props["mass_range_earth"]) * M_EARTH))
        if ptype in GAS_TYPES:
            radius = inputs.pick("radius_km", lambda: rng.uniform(*props["radius_range_earth"]) * R_EARTH_KM)
        elif ptype in COMPRESSED_SOLID_TYPES:
            radius = inputs.pick("radius_km", lambda: rocky_radius_km(rng, mass, composition.iron))
        else:
            density_raw = pg.calculate_density_from_composition(rng, raw_composition, ptype)
            radius = inputs.pick("radius_km", lambda: radius_from_density_km(mass, density_raw))
    density = inputs.pick("density_kg_m3", lambda: mass / (4 / 3 * math.pi * (radius * 1000) ** 3))
    first_albedo = pg.generate_albedo(rng, raw_composition, ptype, has_atmosphere=False)
    first_teq = pg.calculate_equilibrium_temperature(star.temperature_k, star.radius_km, distance_au, first_albedo)

    def draw_atmosphere() -> Atmosphere:
        if ptype in GAS_TYPES:
            kind = pg.determine_atmosphere_type(rng, ptype, d_eq, 0.0, first_teq, generation_class)
        else:
            kind = solid_atmosphere_type(
                rng, planet_type=ptype, insolation_earth=star.luminosity_solar / distance_au**2,
                star_temperature_k=star.temperature_k, luminosity_solar=star.luminosity_solar,
                escape_velocity_km_s=pg.calculate_escape_velocity_km_s(mass, radius),
                equilibrium_temperature_k=first_teq, insolation_equivalent_au=d_eq, star_class=generation_class)
        return build_atmosphere(rng, kind, mass, radius, first_teq)

    # Rocky planets get their air, water, albedo, climate and spin from a volatile history (below), unless a
    # catalog states the air or a measured rotation.
    volatile = (ptype in VOLATILE_TYPES and inputs.known.get("atmosphere") is None
                and inputs.known.get("rotation_period_hours") is None and (star.spectral_class != "D" or host is not None))
    atmosphere = NO_ATMOSPHERE if volatile else inputs.pick("atmosphere", draw_atmosphere)

    def draw_albedo() -> float:
        if ptype in GAS_TYPES:  # cloud-top albedo; procgen's atmosphere boost would count the clouds twice
            return pg.generate_albedo(rng, raw_composition, ptype, has_atmosphere=False)
        return settle_albedo(rng, pg.generate_albedo(rng, raw_composition, ptype, atmosphere.present),
                             atmosphere, composition, equilibrium_temperature_k=first_teq)

    albedo = first_albedo if volatile else inputs.pick("albedo", draw_albedo)
    orbit = Orbit(
        semi_major_axis_km=distance_au * AU_KM,
        period_days=inputs.pick("orbital_period_days", lambda: period),
        eccentricity=inputs.pick("eccentricity", lambda: _system_eccentricity(
            rng, star, radius, period, distance_au, rv=mass_prior_kg is not None)
            if system_eccentricity and not inputs.is_catalog else rayleigh(rng, 0.05, 0.6)),
        inclination_deg=inputs.pick("inclination_deg", lambda: abs(rng.gauss(0, 2))),
        longitude_at_epoch_deg=inputs.pick("longitude_at_epoch_deg", lambda: rng.uniform(0, 360)),
        # Orientation is free; the eccentricity fits do not provide an apsidal model.
        longitude_of_periapsis_deg=inputs.pick("longitude_of_periapsis_deg", lambda: rng.uniform(0, 360)),
        ascending_node_deg=inputs.pick("ascending_node_deg", lambda: rng.uniform(0, 360)),
    )
    if eccentricity_prior is not None:
        orbit = replace(orbit, eccentricity=eccentricity_prior)
    initial_spin = generate_spin(rng, kind="planet", type_code=ptype)
    giant = ptype in GAS_TYPES
    hill = pg.calculate_hill_sphere_radius_km(mass, star.mass_kg, distance_au, orbit.eccentricity)
    # Encounter history: catalog planets carry the published one; procgen rolls its own.
    events: tuple[Event, ...] = history
    target = vagrant_target(star, mass_kg=mass, radius_km=radius, density_kg_m3=density,
                            heliocentric_distance_au=distance_au, age_years=age_years,
                            stellar_density=stellar_density, icy=composition.ice >= 0.3, supply=belt_supply)
    if not inputs.is_catalog and ptype != "AB":
        events = roll_events(rng, planet_type=ptype, target=target, hill_radius_km=hill)
        if history:
            events = tuple(sorted((*history, *events), key=lambda event: event.time_myr))
    impacts = present = biotic = None
    spin = initial_spin
    if volatile:
        if inputs.is_catalog:
            inputs.estimated.extend(("atmosphere", "albedo", "rotation_period_hours", "axial_tilt_deg", "tidal_lock"))
        present, biotic, impacts = _volatile_history(
            star, ptype=ptype, mass=mass, radius=radius, density=density, distance_au=distance_au, orbit=orbit,
            spin=initial_spin, age_years=age_years, composition=composition, target=target, events=events,
            host=host)
    else:
        budget = _spin_budget(orbit, mass, radius, star, None, distance_au, albedo,
                              atmosphere, composition, initial_spin, giant=giant)
        resonance_rng = inputs.resonance_rng(rng, budget)
        last_spin_change = 0.0
        for event in events if not inputs.is_catalog else ():
            if event.kind == "giant_impact":
                impact_year = event.time_myr * 1e6
                spin = budget.evolve(spin, impact_year - last_spin_change, resonance_rng=resonance_rng)
                spin = apply_impacts_to_spin(rng, spin, (event,), mass, radius, giant=giant)
                last_spin_change = impact_year
        spin = inputs.spin(initial_spin, budget.evolve(spin, age_years - last_spin_change,
                                                      resonance_rng=resonance_rng), budget)

    def body(state: volatiles.PlanetSnapshot | None, body_rng: SeededRandom) -> Body:
        assembled = assemble(
            rng=body_rng, name=name, kind="planet", type_code=ptype,
            source="catalog" if inputs.is_catalog else "procgen", star=star, parent=None, mass_kg=mass,
            radius_km=radius, density_kg_m3=density, albedo=state.albedo if state else albedo,
            composition=state.composition if state else composition,
            atmosphere=state.atmosphere if state else atmosphere, orbit=orbit, heliocentric_distance_au=distance_au,
            heliocentric_longitude_deg=orbit.longitude_at_epoch_deg, spin=state.spin if state else spin,
            age_years=age_years, estimated=tuple(inputs.estimated), stellar_density=stellar_density,
            giant_impacts=events, belt_supply=belt_supply, climate=state.climate if state else None,
            impacts=impacts, biosphere=state.biosphere if state else None,
            liquid_water_gyr=state.volatiles.liquid_water_gyr if state else None)
        return replace(assembled, type_code=classified_planet_type(ptype, mass),
                       volatiles=state.volatiles if state else None)

    planet = body(present, rng)
    if biotic is not None:  # the speculative biosphere layer, shown only when the viewer asks for it
        planet = replace(planet, with_life=body(biotic, rng.fork("biosphere")))
    if not with_moons:
        return replace(planet, history=events)
    plan = plan_satellites(rng, planet_type=ptype, mass_kg=mass, radius_km=radius, density_kg_m3=density,
                           hill_radius_km=hill, age_years=age_years,
                           equilibrium_temperature_k=planet.equilibrium_temperature_k, events=events)
    moons = realize_moons(rng, planet, star, age_years, plan, stellar_density, belt_supply)
    rings = with_resonance_gaps(plan.rings, [(m.orbit.semi_major_axis_km / radius, m.mass_kg) for m in moons], mass)
    return replace(planet, moons=moons, rings=rings, history=plan.events)


@dataclass(frozen=True, slots=True)
class _SpinTrack:
    """Tidal spin evolution for the volatile history: the budget is rebuilt for each interval's air and
    oceans (thermal atmospheric tides, ocean dissipation), and giant impacts add their angular momentum."""

    orbit: Orbit
    mass: float
    radius: float
    star: Star
    rng: SeededRandom  # impact geometry
    resonance_rng: SeededRandom | None  # spin-orbit capture

    def advance(self, spin: Spin, years: float, atmosphere: Atmosphere, ocean_fraction: float,
                flux_w_m2: float) -> Spin:
        budget = TidalSpinBudget.for_orbit(self.orbit, self.mass, self.radius, self.star.mass_kg, target="star",
                                           ocean_fraction=ocean_fraction, atmosphere=atmosphere,
                                           stellar_flux=flux_w_m2 if atmosphere.present else 0.0)
        if spin.tidal_lock == "star" and budget.thermal_ratio > 1:
            # Thermal tides now outweigh the gravitational restoring torque at synchronism, so the lock is
            # unstable (Leconte et al. 2015): the spin leaves it, from synchronous rotation.
            spin = Spin(budget.period_hours, 0.0, spin.pole_longitude_deg, "none")
        return budget.evolve(spin, years, resonance_rng=self.resonance_rng)

    def kick(self, spin: Spin, impact: Impact) -> Spin:
        event = Event("giant_impact", impact.time_myr, "native", impact.impactor_mass_kg, "R", "")
        return apply_impacts_to_spin(self.rng, spin, (event,), self.mass, self.radius, giant=False)


def _volatile_history(
    star: Star, *, ptype: str, mass: float, radius: float, density: float, distance_au: float, orbit: Orbit,
    spin: Spin, age_years: float, composition: Composition, target: Target, events: tuple[Event, ...],
    host: RemnantHost | None = None,
) -> tuple[volatiles.PlanetSnapshot, volatiles.PlanetSnapshot | None, tuple[Impact, ...]]:
    """Run a rocky planet's volatile history (volatiles.py) through its own impacts, with its spin. Returns
    the abiotic present; the present with oxygenic life, when the biosphere layer's draw gives it life and
    its water stays liquid long enough (else None); and the impacts for the crater record.

    Both runs share every random stream, so they agree until photosynthesis begins."""
    physical = view_seed(ptype, mass, radius, distance_au, star.temperature_k, age_years)
    vrng = SeededRandom(physical, "volatiles")
    impacts = sample_impacts(SeededRandom(physical, "bombardment"), target)
    embryos = tuple(embryo_impact(target, e.mass_kg, e.time_myr) for e in events if e.kind == "giant_impact")
    planet = volatiles.Planet(mass, radius, density, star.temperature_k, star.luminosity_solar, distance_au,
                              orbit.eccentricity, spin.axial_tilt_deg, False, age_years, composition.water_coverage,
                              star.mass_kg / M_SUN, composition, host=host)
    # Escape is decided by the starlight a planet formed under: its progenitor's, around a white dwarf.
    luminosity = star.luminosity_solar if host is None else host.progenitor_luminosity_solar
    formed_au = distance_au if host is None else distance_au / host.orbit_expansion
    retains = vrng.uniform(0, 1) < retention_probability(
        luminosity / formed_au**2, pg.calculate_escape_velocity_km_s(mass, radius), luminosity)
    life = vrng.uniform(0, 1) < OXYGENIC_LIFE_CHANCE
    low, high = OXYGENATION_DELAY_GYR
    delay = math.exp(vrng.uniform(math.log(low), math.log(high)))
    ledger = volatiles.initial_ledger(vrng, planet)

    def run(alive: bool) -> volatiles.PlanetSnapshot:
        track = _SpinTrack(orbit, mass, radius, star, SeededRandom(physical, "spin kicks"),
                           SeededRandom(physical, "spin-orbit capture") if orbit.eccentricity else None)
        return volatiles.evolve(
            vrng, planet, retains_atmosphere=retains, impacts=impacts, giant_impacts=embryos, ledger=ledger,
            oxygenic_life=(alive, delay), spin=spin, spin_track=track)

    abiotic = run(False)
    ever_liquid = abiotic.volatiles.liquid_water_gyr > 0 or abiotic.volatiles.liquid_since_myr is not None
    biotic = run(True) if life and ever_liquid else None
    return abiotic, biotic if biotic is not None and biotic.biosphere else None, embryos + impacts


def moon_atmosphere(rng: SeededRandom, variety: str, mass_kg: float, radius_km: float, temperature_k: float) -> Atmosphere:
    """Organic and terrestrial moons may hold air if Jeans escape allows (Titan: cold N2/CH4)."""
    chance = MOON_ATMOSPHERE_CHANCE.get(variety, 0.0)
    if not chance or rng.uniform(0, 1) >= chance:
        return NO_ATMOSPHERE
    kind = "N2_CH4" if variety == "O" else "N2"
    escape = pg.calculate_escape_velocity_km_s(mass_kg, radius_km)
    if not pg.can_retain_atmosphere(escape, temperature_k, pg.ATMOSPHERE_MOLECULAR_MASSES[kind]):
        return NO_ATMOSPHERE
    return build_atmosphere(rng, kind, mass_kg, radius_km, temperature_k)


def moon_raw_composition(rng: SeededRandom, variety: str) -> dict[str, Any]:
    if variety == "M":  # a captured metallic core fragment (Psyche-like); no native moon forms this way
        return {"iron_content": rng.uniform(0.6, 0.95), "ice_content": 0.0, "has_methane": False,
                "has_sulfur": rng.uniform(0.0, 0.05), "water_coverage": 0.0,
                "carbon_content": rng.uniform(0.0, 0.05), "organic_haze": 0.0}
    return pg.generate_moon_composition(rng, variety)


def generate_moon(
    rng: SeededRandom, planet: Body, star: Star, semi_major_axis_km: float, name: str, *,
    age_years: float, mass_kg: float | None = None, variety: str | None = None, origin: str = "native",
    inclination_deg: float | None = None, known: dict[str, Any] | None = None, stellar_density: float = 1.0,
    tidal_melt_myr: float | None = None, formation_myr: float = 0.0, belt_supply: BeltSupply | None = None,
    eccentricity: float | None = None,
) -> Body:
    """A moon at a given orbit. History plans supply mass, origin and, for captured vagrants, the
    composition class of the reservoir they came from; otherwise procgen's tables draw them."""
    inputs = _Inputs(known)
    variety = inputs.pick("type_code", lambda: variety or pg.generate_moon_variety_by_parent(
        rng, planet.type_code, semi_major_axis_km / AU_KM))
    raw_composition = moon_raw_composition(rng, variety)
    composition = inputs.pick("composition", lambda: composition_from(raw_composition))
    size = pg.generate_moon_size(rng, variety, planet.mass_kg, is_orbiting_star=False)
    mass = inputs.pick("mass_kg", lambda: mass_kg if mass_kg is not None else size["mass_kg"])
    density = inputs.pick("density_kg_m3", lambda: pg.calculate_density_from_composition(rng, raw_composition, None))
    radius = inputs.pick("radius_km", lambda: radius_from_density_km(mass, density))
    distance_au = planet.heliocentric_distance_au
    first_teq = pg.calculate_equilibrium_temperature(star.temperature_k, star.radius_km, distance_au, 0.3)
    atmosphere = inputs.pick("atmosphere", lambda: moon_atmosphere(rng, variety, mass, radius, first_teq))
    tidal = tidal_heating_relative_to_io(planet.mass_kg, radius, semi_major_axis_km)
    albedo = inputs.pick("albedo", lambda: settle_albedo(
        rng, pg.generate_albedo(rng, raw_composition, None, atmosphere.present), atmosphere, composition,
        equilibrium_temperature_k=first_teq, tidal_heating_io=tidal))
    orbit = Orbit(
        semi_major_axis_km=semi_major_axis_km,
        period_days=inputs.pick("orbital_period_days", lambda: orbital_period_days(semi_major_axis_km, planet.mass_kg)),
        eccentricity=inputs.pick("eccentricity", lambda: eccentricity if eccentricity is not None
                                 else rayleigh(rng, 0.01, 0.3)),
        inclination_deg=inputs.pick("inclination_deg", lambda: inclination_deg if inclination_deg is not None
                                    else abs(rng.gauss(0, 1))),
        longitude_at_epoch_deg=inputs.pick("longitude_at_epoch_deg", lambda: rng.uniform(0, 360)),
        longitude_of_periapsis_deg=inputs.pick("longitude_of_periapsis_deg", lambda: rng.uniform(0, 360)),
        ascending_node_deg=inputs.pick("ascending_node_deg", lambda: rng.uniform(0, 360)),
    )
    if not inputs.is_catalog and inclination_deg is None and origin in (
        "native", "impact_debris", "ring_spawned", "disruption_debris",
    ):
        inclination, node = regular_moon_plane(orbit, planet, star.mass_kg)
        orbit = replace(orbit, inclination_deg=inclination, ascending_node_deg=node)
    initial_spin = generate_spin(rng, kind="moon", type_code=variety)
    budget = _spin_budget(orbit, mass, radius, star, planet, distance_au, albedo,
                          atmosphere, composition, initial_spin)
    spin = inputs.spin(initial_spin, budget.evolve(initial_spin, age_years - formation_myr * 1e6,
                                                  resonance_rng=inputs.resonance_rng(rng, budget)), budget)
    moon = assemble(
        rng=rng, name=name, kind="moon", type_code=variety, source="catalog" if inputs.is_catalog else "procgen",
        star=star, parent=planet, mass_kg=mass, radius_km=radius, density_kg_m3=density, albedo=albedo,
        composition=composition, atmosphere=atmosphere, orbit=orbit, heliocentric_distance_au=distance_au,
        heliocentric_longitude_deg=planet.orbit.longitude_at_epoch_deg, spin=spin, age_years=age_years,
        estimated=tuple(inputs.estimated), stellar_density=stellar_density, surface_reset_myr=tidal_melt_myr,
        belt_supply=belt_supply,
    )
    return replace(moon, origin=origin)


def generate_dwarf_planet(
    rng: SeededRandom, star: Star, distance_au: float, name: str, *, age_years: float, variety: str,
    mass: float, radius: float, known: dict[str, Any] | None = None, eccentricity: float | None = None,
    stellar_density: float = 1.0, belt_supply: BeltSupply | None = None,
) -> Body:
    """A small world with moon-like composition, orbiting and lit by the star."""
    inputs = _Inputs(known)
    raw_composition = moon_raw_composition(rng, variety)
    composition = inputs.pick("composition", lambda: composition_from(raw_composition))
    density = inputs.pick("density_kg_m3", lambda: mass / (4 / 3 * math.pi * (radius * 1000) ** 3))
    first_teq = pg.calculate_equilibrium_temperature(star.temperature_k, star.radius_km, distance_au, 0.3)
    atmosphere = inputs.pick("atmosphere", lambda: moon_atmosphere(rng, variety, mass, radius, first_teq))
    albedo = inputs.pick("albedo", lambda: settle_albedo(
        rng, pg.generate_albedo(rng, raw_composition, None, atmosphere.present), atmosphere, composition,
        equilibrium_temperature_k=first_teq))
    orbit = Orbit(
        semi_major_axis_km=distance_au * AU_KM,
        period_days=inputs.pick("orbital_period_days", lambda: orbital_period_days(distance_au * AU_KM, star.mass_kg)),
        eccentricity=inputs.pick("eccentricity", lambda: rayleigh(rng, 0.1, 0.6) if eccentricity is None else eccentricity),
        inclination_deg=inputs.pick("inclination_deg", lambda: abs(rng.gauss(0, 8))),
        longitude_at_epoch_deg=inputs.pick("longitude_at_epoch_deg", lambda: rng.uniform(0, 360)),
        longitude_of_periapsis_deg=inputs.pick("longitude_of_periapsis_deg", lambda: rng.uniform(0, 360)),
        ascending_node_deg=inputs.pick("ascending_node_deg", lambda: rng.uniform(0, 360)),
    )
    initial_spin = generate_spin(rng, kind="moon", type_code=variety)
    budget = _spin_budget(orbit, mass, radius, star, None, distance_au, albedo,
                          atmosphere, composition, initial_spin)
    spin = inputs.spin(initial_spin, budget.evolve(initial_spin, age_years,
                                                  resonance_rng=inputs.resonance_rng(rng, budget)), budget)
    return assemble(
        rng=rng, name=name, kind="planet", type_code="DW", source="catalog" if inputs.is_catalog else "procgen",
        star=star, parent=None,
        mass_kg=mass, radius_km=radius, density_kg_m3=density, albedo=albedo, composition=composition,
        atmosphere=atmosphere, orbit=orbit, heliocentric_distance_au=distance_au,
        heliocentric_longitude_deg=orbit.longitude_at_epoch_deg, spin=spin, age_years=age_years,
        estimated=tuple(inputs.estimated), stellar_density=stellar_density, belt_supply=belt_supply,
    )


def realize_moons(rng: SeededRandom, planet: Body, star: Star, age_years: float, plan: SatellitePlan,
                  stellar_density: float, belt_supply: BeltSupply | None = None) -> tuple[Body, ...]:
    """Turn a history's moon plan into bodies, innermost first, through the normal cascade."""
    moons = []
    for index, spec in enumerate(plan.moons):
        moon_rng = SeededRandom(rng.randint(0, 2**31 - 1), f"{planet.name}/moon{index}")
        moons.append(generate_moon(
            moon_rng, planet, star, spec.semi_major_axis_planet_radii * planet.radius_km,
            f"{planet.name} {roman(index + 1)}", age_years=age_years, mass_kg=spec.mass_kg, variety=spec.variety,
            stellar_density=stellar_density, origin=spec.origin, inclination_deg=spec.inclination_deg,
            tidal_melt_myr=spec.tidal_melt_myr, formation_myr=spec.formation_myr, belt_supply=belt_supply,
            eccentricity=spec.eccentricity))
    return tuple(moons)


def generate_system(seed: int, name: str, *, spectral_class: str | None = None,
                    galaxy: GalacticSetting | None = None) -> StarSystem:
    """A system around a fresh star. Without `galaxy`, it is placed at a random disk position; its local
    star density then scales the vagrants every body meets, and its sky follows from the position. The
    age stays inside the star's main-sequence lifetime (a B star is never 5 Gyr old)."""
    rng = SeededRandom(seed, name)
    setting = galaxy or draw_setting(SeededRandom(seed, f"{name}/galaxy"))
    star = make_star(rng, f"{name} A", spectral_class)
    oldest = min(10.0, 0.95 * lifetime_gyr(star.mass_kg / M_SUN))
    age = rng.uniform(min(1.0, oldest / 2), oldest) * 1e9
    return generate_system_around(seed, name, star, age_years=age, galaxy=setting)


def _inner_orbits(rng: SeededRandom, star: Star, count: int) -> list[float]:
    """Place a complete EPOS chain inside the host's radius grid before building any planets."""
    if not count:
        return []
    first_day, last_day = population.period_bounds(star.temperature_k)
    year_days = orbital_period_days(AU_KM, star.mass_kg)
    max_au = (last_day / year_days)**(2 / 3)
    # The A-star continuation uses the F-star period grid and multi-planet inner edge together.
    use_epos = count > 1 and 3900 <= star.temperature_k <= 10_000
    if not use_epos:
        min_au = (first_day / year_days)**(2 / 3)
        dust_scale = math.sqrt(star.luminosity_solar)
        low, high = max(min_au, 0.05 * dust_scale), min(max_au, 0.4 * dust_scale)
        if low >= high:
            low, high = min_au, max_au
    while True:
        if use_epos:
            period = population.epos_first_period(rng, max(first_day, 2.0), last_day)
            first_orbit = (period / year_days)**(2 / 3)
        else:
            first_orbit = rng.uniform(low, high)
        orbits = [first_orbit]
        for _ in range(count - 1):
            distance = next_semi_major_axis(rng, orbits[-1])
            if distance >= max_au:
                break
            orbits.append(distance)
        else:
            return orbits


@dataclass(frozen=True, slots=True)
class _Slot:
    """A planet the system will have, placed before any body is built."""

    index: int
    distance_au: float
    planet_type: str | None
    mass_prior_kg: float | None
    system_eccentricity: bool
    survey_prior: population.DrawnPlanet | None = None
    eccentricity: float | None = None
    encounters: tuple[Event, ...] = ()


def _plan_orbits(
    seed: int, name: str, star: Star, metallicity_dex: float, *, temperate: bool = True,
    precursor_excess: float = COLD_PRECURSOR_EXCESS,
) -> list[_Slot]:
    """Plan the inner chain, cold planets and calibrated temperate population."""
    spacing = SeededRandom(seed, f"{name}/planets")
    inner_count = population.extrapolated_inner_count(SeededRandom(seed, f"{name}/incidence"), star.temperature_k)
    inner = _inner_orbits(spacing, star, inner_count)
    slots = [_Slot(index, distance, None, None, True) for index, distance in enumerate(inner)]
    outer_rng = SeededRandom(seed, f"{name}/cold-giants")
    next_index = len(slots)
    if 7500 < star.temperature_k <= 10_000 and star.radius_km <= 2.5 * R_SUN_KM:
        slots = _a_star_short_cells(seed, name, star, slots)
        rng = SeededRandom(seed, f"{name}/A-star short periods")
        year_days = orbital_period_days(AU_KM, star.mass_kg)
        for period, radius in population.a_star_short_planets(rng):
            distance = (period / year_days)**(2 / 3)
            survey = population.planet_from_radius(rng, radius, star.luminosity_solar / distance**2)
            slots.append(_Slot(next_index, distance, None, None, True, survey))
            next_index += 1
    mass_solar = star.mass_kg / M_SUN
    cool_grid = population.host_grid(star.temperature_k) == "M" and mass_solar <= 0.75
    if cool_grid:
        _, period_floor = population.period_bounds(star.temperature_k)
        outer = population.cold_m_dwarfs(outer_rng, mass_solar, period_floor, orbital_period_days(AU_KM, star.mass_kg))
    else:
        outer = population.cold_giants(outer_rng, star.temperature_k, mass_solar, metallicity_dex)

    def add(worlds: Iterable[tuple[float, float]]) -> None:
        nonlocal next_index
        for distance, mass in worlds:
            slots.append(_Slot(next_index, distance, None, mass * M_EARTH, True))
            next_index += 1

    add(outer)
    snow_line = SNOW_LINE_EQUIVALENT_AU * math.sqrt(star.luminosity_solar)
    if not cool_grid:
        _, last_inner_day = population.period_bounds(star.temperature_k)
        year_days = orbital_period_days(AU_KM, star.mass_kg)
        cold_min_au = max(snow_line, (last_inner_day / year_days)**(2 / 3))
        disk_edge = DISK_EDGE_AU * mass_solar**0.7
        add(population.cold_microlensing_planets(
            SeededRandom(seed, f"{name}/cold microlensing"), star.temperature_k, mass_solar, cold_min_au, disk_edge,
        ))
        if precursor_excess:
            add((a, m) for a, m in population.cold_giants(
                SeededRandom(seed, f"{name}/extra cold giants"), star.temperature_k, mass_solar, metallicity_dex,
                rate_scale=precursor_excess,
            ) if a >= snow_line)
            add(population.cold_microlensing_planets(
                SeededRandom(seed, f"{name}/extra cold microlensing"), star.temperature_k, mass_solar,
                cold_min_au, disk_edge, rate_scale=precursor_excess,
            ))
    # Keep slot indices so filtering a slot does not change any other planet's random stream.
    surface_au = STELLAR_SURFACE_MARGIN * star.radius_km / AU_KM
    outside_surface = _resolve_cold_encounters(seed, name, star, metallicity_dex,
                                               [slot for slot in slots if slot.distance_au > surface_au], snow_line)
    # Restrict the dwarf survey prior to FGKM hosts with log(g [cm/s²]) ≥ 4.
    if not temperate or star.spectral_class not in {"F", "G", "K", "M"} or (
        G * star.mass_kg / (star.radius_km * 1000) ** 2 < 100
    ):
        return outside_surface
    survey = population.temperate_survey(star.temperature_k)
    if survey is None:
        return outside_surface
    return _place_temperate(seed, name, star, outside_surface, survey, surface_au, next_index)


def _resolve_cold_encounters(
    seed: int, name: str, star: Star, metallicity_dex: float, slots: list[_Slot], snow_line: float,
) -> list[_Slot]:
    """Resolve close cold giant pairs before building planets, moons, or belts."""
    beyond = [slot for slot in slots if slot.distance_au >= snow_line]
    if len(beyond) < 2:
        return slots

    cold: list[tuple[_Slot, population.DrawnPlanet]] = []
    for slot in beyond:
        body = slot.survey_prior
        if body is None:
            body, _ = _draw_type(SeededRandom(seed, f"{name}/{slot.index}"), _Inputs(None), star, slot.distance_au,
                                 planet_type=slot.planet_type, mass_prior_kg=slot.mass_prior_kg,
                                 metallicity_dex=metallicity_dex)
        if body is not None and body.type_code in GAS_TYPES:
            cold.append((slot, body))
    if len(cold) < 2:
        return slots

    # Multis need their eccentricities before any body is built. Draw the same marginal law
    # on an orbital stream independent of composition, atmosphere, and satellite draws.
    cold = [(replace(slot, eccentricity=_system_eccentricity(
        SeededRandom(seed, f"{name}/{slot.index}/cold orbit"), star, body.radius_earth * R_EARTH_KM,
        orbital_period_days(slot.distance_au * AU_KM, star.mass_kg), slot.distance_au,
        rv=slot.mass_prior_kg is not None)), body) for slot, body in cold]

    indices = {slot.index for slot, _ in cold}
    others = [slot for slot in slots if slot.index not in indices]
    inner_floor = max((slot.distance_au for slot in others if slot.distance_au < snow_line), default=0.0)
    safe_floor = max(inner_floor, STELLAR_SURFACE_MARGIN * star.radius_km / AU_KM)
    rng = SeededRandom(seed, f"{name}/planetary encounters")
    time_myr = 0.0

    def hill_margin(x: float, y: float, mass_earth: float) -> float:
        hill = (x + y) / 2 * (mass_earth * M_EARTH / (3 * star.mass_kg)) ** (1 / 3)
        return y - x - COLD_HILL_SPACING * hill

    def clearance(a: tuple[_Slot, population.DrawnPlanet], b: tuple[_Slot, population.DrawnPlanet]) -> float:
        (p, u), (q, v) = sorted((a, b), key=lambda entry: entry[0].distance_au)
        x, y = p.distance_au, q.distance_au
        assert p.eccentricity is not None and q.eccentricity is not None
        return min(hill_margin(x, y, u.mass_earth + v.mass_earth),
                   y * (1 - q.eccentricity) - x * (1 + p.eccentricity))

    def moved(slot: _Slot, body: population.DrawnPlanet, a: float, e: float, event: Event) -> _Slot:
        return replace(slot, distance_au=a, eccentricity=e, survey_prior=body, mass_prior_kg=body.mass_earth * M_EARTH,
                       encounters=(*slot.encounters, event))

    while True:
        cold.sort(key=lambda entry: entry[0].distance_au)
        for i, left in enumerate(cold):
            # An eccentric interloper can reach past its immediate neighbour.
            j = next((j for j in range(i + 1, len(cold)) if clearance(left, cold[j]) < 0), None)
            if j is not None:
                break
        else:
            return sorted(others + [slot for slot, _ in cold], key=lambda slot: slot.index)
        p, u = left
        q, v = cold[j]
        rest = cold[:i] + cold[i + 1:j] + cold[j + 1:]
        x, y = p.distance_au, q.distance_au
        energy = u.mass_earth / x + v.mass_earth / y  # binding energy in units of GM★ M⊕/2
        time_myr += rng.uniform(5, 25)

        # This is an encounter table, not an N-body integration: a bound scatter keeps both bodies
        # only if it finds a clear configuration with the same aggregate Kepler binding energy.
        scatter_chance = 0.45 if hill_margin(x, y, u.mass_earth + v.mass_earth) < 0 else 0.65
        scattered = False
        if rng.uniform(0, 1) < scatter_chance:
            e_in, e_out = rng.uniform(0.01, 0.12), rng.uniform(0.03, 0.20)
            min_inner = max(min(snow_line, x), safe_floor / (1 - e_in))
            energy_at_limit = energy - u.mass_earth / min_inner
            max_outer = min(3 * y, v.mass_earth / energy_at_limit) if energy_at_limit > 0 else 3 * y
            if max_outer > y:
                # Probe three parts of the permitted energy interval instead of requiring a wide kick.
                for offset in (1, 2, 0):
                    outer = y + (max_outer - y) * (offset + rng.uniform(0, 1)) / 3
                    inner = u.mass_earth / (energy - v.mass_earth / outer)
                    a = moved(p, u, inner, e_in, Event("planetary_scatter", time_myr, "native",
                                                      v.mass_earth * M_EARTH, "", "scattered inward by another planet"))
                    b = moved(q, v, outer, e_out, Event("planetary_scatter", time_myr, "native",
                                                       u.mass_earth * M_EARTH, "", "scattered outward by another planet"))
                    if (clearance((a, u), (b, v)) >= 0
                            and all(clearance(candidate, neighbor) >= 0 for candidate in ((a, u), (b, v))
                                    for neighbor in rest)):
                        cold = [*rest, (a, u), (b, v)]
                        scattered = True
                        break
        if scattered:
            continue

        primary, large, small = (p, u, v) if u.mass_earth >= v.mass_earth else (q, v, u)
        total = u.mass_earth + v.mass_earth
        radius_sum = (u.radius_earth + v.radius_earth) * R_EARTH_KM
        escape_ratio = 2 * total * M_EARTH / star.mass_kg * ((x + y) / 2 * AU_KM / radius_sum)
        # Li et al. (2021), Fig. 12: ejections gain on mergers at wider orbits. This smooth
        # Safronov-number proxy is a prior, not their fitted branching ratio.
        merger_chance = 24 / (24 + escape_ratio)
        a = large.mass_earth / energy  # marginal escape: the ejected body's final orbital energy is zero
        e = rng.uniform(0.10, 0.35)
        if rng.uniform(0, 1) >= merger_chance and a * (1 - e) > safe_floor:
            event = Event("planetary_ejection", time_myr, "native", small.mass_earth * M_EARTH, "",
                          "another planet escaped the system")
            cold = [*rest, (moved(primary, large, a, e, event), large)]
            continue

        # Treat a tidal disruption that ends in accretion as a merger, not a planet-sized belt.
        # Only an ice-giant contributor supplies condensable ejecta in this approximation.
        ice = sum(body.mass_earth for body in (u, v) if body.type_code == "IG")
        solids = min(0.03 * total, ice * log_uniform(rng, 0.002, 0.02)) if ice else 0.0
        disk = min(0.75 * solids, total * log_uniform(rng, *IMPACT_DISK_MASS_RATIO)) if solids else 0.0
        debris = (solids - disk) * rng.uniform(0.1, 0.5) if solids else 0.0
        merged = population.cold_body(rng, total - disk - debris)
        a = total / energy
        e = min(rng.uniform(0.0, 0.08), max(0.0, 1 - safe_floor / a))
        event = Event("planetary_merger", time_myr, "native", small.mass_earth * M_EARTH, "I" if ice else "",
                      "merged with another planet", disk_mass_kg=disk * M_EARTH, ejecta_mass_kg=debris * M_EARTH)
        cold = [*rest, (moved(primary, merged, a, e, event), merged)]


def _a_star_short_cells(seed: int, name: str, star: Star, slots: list[_Slot]) -> list[_Slot]:
    """Remove borrowed F-grid draws in the cells replaced by the A-star survey."""
    low_period, high_period = population.A_SHORT_PERIOD_DAYS
    low_radius, high_radius = population.A_SHORT_RADIUS_RE
    keep: list[_Slot] = []
    for slot in slots:
        a = slot.distance_au
        period = orbital_period_days(a * AU_KM, star.mass_kg)
        if low_period <= period < high_period:
            prior = population.draw(SeededRandom(seed, f"{name}/{slot.index}"),
                                    temperature_k=star.temperature_k, period_days=period,
                                    insolation_earth=insolation_equivalent_au(star, a)**-2)
            if prior is not None and low_radius <= prior.radius_earth < high_radius:
                continue
        keep.append(slot)
    return keep


def _place_temperate(
    seed: int, name: str, star: Star, slots: list[_Slot], survey: population.TemperateSurvey,
    surface_au: float, next_index: int,
) -> list[_Slot]:
    """Replace the overlapping radius–flux cell, then sample dynamically clear log-radius intervals."""
    inner = max(surface_au, math.sqrt(star.luminosity_solar / survey.inner_flux))
    outer = math.sqrt(star.luminosity_solar / survey.outer_flux)
    if inner >= outer:
        return slots
    other: list[_Slot] = []
    occupied: list[tuple[float, float]] = []
    rng = SeededRandom(seed, f"{name}/temperate")
    count = poisson(rng, survey.rate)
    for slot in slots:
        a = slot.distance_au
        in_zone = inner <= a <= outer
        if not count and not in_zone:
            other.append(slot)
            continue
        mass = slot.mass_prior_kg
        if slot.planet_type is None:
            preview_rng = SeededRandom(seed, f"{name}/{slot.index}")
            if mass is None:
                preview = population.draw(preview_rng, temperature_k=star.temperature_k,
                                          period_days=orbital_period_days(a * AU_KM, star.mass_kg),
                                          insolation_earth=insolation_equivalent_au(star, a)**-2)
            else:
                preview = population.cold_body(preview_rng, mass / M_EARTH)
            if preview is not None:
                if in_zone and survey.minimum_radius_earth <= preview.radius_earth < 1.5:
                    continue
                mass = preview.mass_earth * M_EARTH
        other.append(slot)
        if count and mass is not None:
            occupied.append((a, mass))
    for index in range(next_index, next_index + count):
        body = survey.draw(rng)
        mass = body.mass_earth * M_EARTH
        distance = _temperate_distance(rng, inner, outer, mass, occupied, star.mass_kg)
        if distance is not None:
            other.append(_Slot(index, distance, None, None, True, body))
            occupied.append((distance, mass))
    return other


def _temperate_distance(
    rng: SeededRandom, inner: float, outer: float, mass: float, occupied: list[tuple[float, float]], star_mass: float,
) -> float | None:
    intervals = [(inner, outer)]
    for a, neighbour_mass in occupied:
        # Solve |a-b| ≥ spacing × (a+b)/2 × [(m1+m2)/3M★]^(1/3) for candidate orbit b.
        k = 0.5 * MUTUAL_HILL_SPACING * ((mass + neighbour_mass) / (3 * star_mass)) ** (1 / 3)
        if k >= 1:
            return None
        ratio = (1 - k) / (1 + k)
        intervals = [(low, high) for start, end in intervals
                     for low, high in ((start, min(end, a * ratio)), (max(start, a / ratio), end))
                     if low < high]
        if not intervals:
            return None
    # Weight each clear interval by its log width.
    spans = [(math.log(low), math.log(high / low)) for low, high in intervals]
    pick = rng.uniform(0, sum(width for _, width in spans))
    for start, width in spans[:-1]:
        if pick < width:
            return math.exp(start + pick)
        pick -= width
    return math.exp(spans[-1][0] + pick)


def _slot_type(seed: int, name: str, slot: _Slot, star: Star, metallicity_dex: float) -> str:
    """The type the slot's planet will draw, previewed on a fresh copy of its stream."""
    if slot.survey_prior is not None:
        return slot.survey_prior.type_code
    return _draw_type(SeededRandom(seed, f"{name}/{slot.index}"), _Inputs(None), star, slot.distance_au,
                      planet_type=slot.planet_type, mass_prior_kg=slot.mass_prior_kg, metallicity_dex=metallicity_dex)[1]


def _planet_designations(reserved: Collection[str] = ()) -> Iterator[str]:
    """Yield b through z, then aa onward, skipping catalogued designations."""
    for index in count(2):  # 'a' is reserved for the star
        designation = letters(index)
        if designation not in reserved:
            yield designation


def _build_planets(
    seed: int, name: str, star: Star, slots: list[_Slot], *, prefix: str, age_years: float,
    galaxy: GalacticSetting, metallicity_dex: float, supply: BeltSupply, host: RemnantHost | None = None,
) -> list[Body]:
    return [generate_planet(SeededRandom(seed, f"{name}/{slot.index}"), star, slot.distance_au,
                            f"{prefix} {designation}", age_years=age_years,
                            stellar_density=galaxy.stellar_density, metallicity_dex=metallicity_dex,
                            planet_type=slot.planet_type, mass_prior_kg=slot.mass_prior_kg,
                            system_eccentricity=slot.system_eccentricity, belt_supply=supply,
                            survey_prior=slot.survey_prior, host=host, eccentricity_prior=slot.eccentricity,
                            history=tuple(replace(e, time_myr=min(e.time_myr, age_years / 1e6))
                                          for e in slot.encounters))
            for slot, designation in zip(sorted(slots, key=lambda slot: slot.distance_au), _planet_designations())]


def plan_belts(rng: SeededRandom, star: Star, planets: list[tuple[float, str]]) -> tuple[Belt, ...]:
    """The belts a system keeps, from its planets' (semi-major axis in au, type code)."""
    inner = inner_belt(planets, star.luminosity_solar)
    outer = outer_belt(rng, star.luminosity_solar)
    return (outer,) if inner is None else (inner, outer)


def engulfment_au(initial_mass_solar: float, planet_mass_earth: float) -> float:
    """The widest main-sequence orbit the star's giant phases draw in (ENGULFMENT_REACH_AU)."""
    def along(value: float, ends: tuple[float, float]) -> float:
        return min(1.0, max(0.0, math.log(value / ends[0]) / math.log(ends[1] / ends[0])))

    s, p = along(initial_mass_solar, ENGULFMENT_STAR_MSUN), along(max(planet_mass_earth, 1e-9), ENGULFMENT_PLANET_EARTH)
    (t1, t5), (j1, j5) = ENGULFMENT_REACH_AU
    terrestrial, jovian = t1 + s * (t5 - t1), j1 + s * (j5 - j1)
    return terrestrial + p * (jovian - terrestrial)


def _white_dwarf_slots(
    seed: int, name: str, host: RemnantHost, metallicity_dex: float, *, temperate: bool = True,
) -> tuple[list[_Slot], list[tuple[float, str]], Star]:
    """The progenitor's planets that outlive its giant phases, on their widened orbits; with the
    progenitor's own architecture (au, type) for its belts, and the progenitor star. Each planet keeps the
    type and survey draw it formed with."""
    progenitor = main_sequence_star(name, host.progenitor_mass_msun)
    survivors: list[_Slot] = []
    architecture: list[tuple[float, str]] = []
    for slot in _plan_orbits(seed, name, progenitor, metallicity_dex, temperate=temperate):
        rng = SeededRandom(seed, f"{name}/{slot.index}")
        survey = slot.survey_prior
        if survey is None:
            survey, ptype = _draw_type(rng, _Inputs(None), progenitor, slot.distance_au,
                                       planet_type=slot.planet_type, mass_prior_kg=slot.mass_prior_kg,
                                       metallicity_dex=metallicity_dex)
        else:
            ptype = survey.type_code
        if survey is not None:
            mass_earth = survey.mass_earth
        elif slot.mass_prior_kg is not None:
            mass_earth = slot.mass_prior_kg / M_EARTH
        else:
            # Same stream order as generate_planet: composition precedes the fallback mass.
            pg.generate_composition(rng, ptype)
            mass_earth = log_uniform(rng, *pg.PLANET_PROPERTIES_BY_TYPE[ptype]["mass_range_earth"])
        architecture.append((slot.distance_au, ptype))
        if slot.distance_au > engulfment_au(host.progenitor_mass_msun, mass_earth):
            survivors.append(replace(slot, distance_au=slot.distance_au * host.orbit_expansion))
    return survivors, architecture, progenitor


def _white_dwarf_belts(seed: int, name: str, progenitor: Star, host: RemnantHost,
                       architecture: list[tuple[float, str]]) -> tuple[Belt, ...]:
    """The progenitor's belts, less what its giant phases drew in (the terrestrial reach), widened as the
    planets' orbits are."""
    reach = engulfment_au(host.progenitor_mass_msun, ENGULFMENT_PLANET_EARTH[0])
    scale = host.orbit_expansion
    return tuple(replace(belt, inner_au=max(belt.inner_au, reach) * scale, outer_au=belt.outer_au * scale)
                 for belt in plan_belts(SeededRandom(seed, f"{name}/belts"), progenitor, architecture)
                 if belt.outer_au > reach)


def _resolve_belt_members(
    belts: tuple[Belt, ...], planets: list[Body], *, seed: int, name: str, prefix: str, star: Star,
    age_years: float, stellar_density: float, supply: BeltSupply,
) -> tuple[Belt, ...]:
    """Append explicit dwarf worlds and leave only their belt's unresolved mass."""
    if not belts:
        return belts
    occupied = [(p.heliocentric_distance_au, p.orbit.eccentricity, p.mass_kg) for p in planets]
    reserved = {p.name for p in planets}
    stellar_surface = STELLAR_SURFACE_MARGIN * star.radius_km / AU_KM
    remaining = []
    dwarf_ids = count(1)
    for belt in belts:
        stream = f"{name}/dwarfs/{belt.origin}"
        exterior_belt = replace(belt, inner_au=stellar_surface) if belt.inner_au < stellar_surface else belt
        plans = plan_dwarfs(SeededRandom(seed, stream), exterior_belt, star.mass_kg, occupied)
        mass = belt.mass_kg
        for i, plan in enumerate(sorted(plans, key=lambda p: p.distance_au)):
            dwarf_name = f"{prefix} d{next(dwarf_ids)}"
            while dwarf_name in reserved:
                dwarf_name = f"{prefix} d{next(dwarf_ids)}"
            planets.append(generate_dwarf_planet(
                SeededRandom(seed, f"{stream}/{i}"), star, plan.distance_au, dwarf_name,
                age_years=age_years, variety=plan.variety, mass=plan.mass_kg, radius=plan.radius_km,
                eccentricity=plan.eccentricity, stellar_density=stellar_density, belt_supply=supply,
            ))
            occupied.append((plan.distance_au, plan.eccentricity, plan.mass_kg))
            mass -= plan.mass_kg
        remaining.append(replace(belt, mass_kg=mass) if plans else belt)
    return tuple(remaining)


def belt_bodies(
    belts: tuple[Belt, ...], planets: list[Body], names: dict[str, str], *, seed: int, name: str, star: Star,
    age_years: float, stellar_density: float, supply: BeltSupply, source: str = "procgen",
) -> list[Body]:
    """Representative bodies for the belts (`names` by origin) and for recent giant-impact debris rings.
    The views draw belts as scattered dust and boulders; the body carries the belt's total mass."""
    def body(stream: str, belt: Belt, body_name: str, progenitor: Body | None = None) -> Body:
        made = generate_planet(SeededRandom(seed, f"{name}/belt/{stream}"), star, (belt.inner_au + belt.outer_au) / 2,
                               body_name, age_years=age_years, planet_type="AB", mass_prior_kg=belt.mass_kg,
                               with_moons=False, stellar_density=stellar_density, belt_supply=supply)
        return replace(made, type_code=BELT_TYPE[belt.origin], belt=belt, source=source,
                       composition=progenitor.composition if progenitor is not None else made.composition)
    bodies = [body(belt.origin, belt, names[belt.origin]) for belt in belts]
    bodies += [body(planet.name, ring, f"{planet.name} Debris Ring", planet)
               for planet, ring in impact_debris(planets, age_years / 1e6)]
    return bodies


def generate_system_around(
    seed: int, name: str, star: Star, *, age_years: float, galaxy: GalacticSetting, metallicity_dex: float = 0.0,
    host: RemnantHost | None = None,
) -> StarSystem:
    """Place the orbits, keep the belts that architecture allows, then build every body against them. Around
    a white dwarf (``host``) the orbits are its progenitor's survivors (``_white_dwarf_slots``)."""
    if host is None:
        slots = _plan_orbits(seed, name, star, metallicity_dex)
        belts = plan_belts(SeededRandom(seed, f"{name}/belts"), star,
                           [(slot.distance_au, _slot_type(seed, name, slot, star, metallicity_dex)) for slot in slots])
    else:
        slots, architecture, progenitor = _white_dwarf_slots(seed, name, host, metallicity_dex)
        belts = _white_dwarf_belts(seed, name, progenitor, host, architecture)
    supply = BeltSupply.of(belts)
    planets = _build_planets(seed, name, star, slots, prefix=name, age_years=age_years, galaxy=galaxy,
                             metallicity_dex=metallicity_dex, supply=supply, host=host)
    belts = _resolve_belt_members(belts, planets, seed=seed, name=name, prefix=name, star=star,
                                  age_years=age_years, stellar_density=galaxy.stellar_density, supply=supply)
    planets += belt_bodies(belts, planets, {"inner": f"{name} Inner Belt", "outer": f"{name} Outer Belt"},
                           seed=seed, name=name, star=star, age_years=age_years,
                           stellar_density=galaxy.stellar_density, supply=supply)
    return StarSystem(name=name, seed=seed, age_years=age_years, star=star,
                      planets=tuple(sorted(planets, key=lambda body: body.heliocentric_distance_au)),
                      galaxy=galaxy, metallicity_dex=metallicity_dex)


def _known_planet_type(planet: KnownPlanet, mass_earth: float | None, fallback: str) -> str:
    radius = planet.radius_earth
    if (radius is not None and radius >= 8.0) or (mass_earth is not None and mass_earth > 0.41 * 317.83):
        return "GG"
    if (radius is not None and radius >= 2.5) or (mass_earth is not None and mass_earth > 25.0):
        return "IG"
    if mass_earth is not None:
        return "TE" if mass_earth < 2.0 else "SE"
    if radius is not None:
        return "TE" if radius < 1.5 else "SE"
    return fallback


def _planet_distance_au(rng: SeededRandom, planet: KnownPlanet, star: Star) -> tuple[float, bool]:
    if planet.semi_major_axis_au is not None:
        return planet.semi_major_axis_au, False
    if planet.period_days is not None:
        period_s = planet.period_days * 86400
        distance_m = (G * star.mass_kg * (period_s / (2 * math.pi)) ** 2) ** (1 / 3)
        return distance_m / (AU_KM * 1000), True
    inner = 0.05 * math.sqrt(star.luminosity_solar)
    outer = DISK_EDGE_AU * (star.mass_kg / M_SUN) ** 0.7
    return log_uniform(rng, inner, max(inner * 1.01, outer)), True


@dataclass(frozen=True, slots=True)
class _KnownInputs:
    rng: SeededRandom  # the planet's stream, positioned after these draws
    distance_au: float
    distance_estimated: bool
    mass_earth: float | None
    mass_estimated: bool
    type_code: str


def _known_inputs(record: RealStar, planet: KnownPlanet, star: Star) -> _KnownInputs:
    rng = SeededRandom(record.seed, f"known/{planet.name}")
    distance, distance_estimated = _planet_distance_au(rng, planet, star)
    mass_earth = planet.mass_earth
    mass_estimated = False
    if mass_earth is not None and planet.mass_provenance == "Msini":
        if planet.inclination_deg is None:
            cosine = rng.uniform(0, 1)
            sin_inclination = math.sqrt(1 - cosine**2)
        else:
            sin_inclination = abs(math.sin(math.radians(planet.inclination_deg)))
        mass_earth /= max(0.2, sin_inclination)
        mass_estimated = True
    fallback_type = pg.generate_planet_type(
        rng, insolation_equivalent_au(star, distance),
        generation_spectral_class(star), record.metallicity_dex,
    )
    return _KnownInputs(rng, distance, distance_estimated, mass_earth, mass_estimated,
                        _known_planet_type(planet, mass_earth, fallback_type))


def _known_planet(
    record: RealStar, planet: KnownPlanet, galaxy: GalacticSetting, *, with_moons: bool = True,
    belt_supply: BeltSupply | None = None,
) -> Body:
    star = record.star()
    inputs = _known_inputs(record, planet, star)
    known = {
        "type_code": inputs.type_code,
        "mass_kg": inputs.mass_earth * M_EARTH if inputs.mass_earth is not None else None,
        "radius_km": planet.radius_earth * R_EARTH_KM if planet.radius_earth is not None else None,
        "orbital_period_days": planet.period_days,
        "eccentricity": planet.eccentricity,
    }
    body = generate_planet(
        inputs.rng, star, inputs.distance_au, planet.name, age_years=record.age_gyr * 1e9, known=known,
        with_moons=with_moons, stellar_density=galaxy.stellar_density,
        metallicity_dex=record.metallicity_dex, belt_supply=belt_supply,
    )
    extra = []
    if inputs.distance_estimated:
        extra.append("orbital_distance_au")
    if inputs.mass_estimated:
        extra.append("mass_kg (M sin i / sin i)")
    return replace(body, estimated=tuple(dict.fromkeys((*body.estimated, *extra))))


def _clear_of_known(fill_in: Body, known: list[Body], star: Star) -> bool:
    for planet in known:
        mean_axis = (fill_in.heliocentric_distance_au + planet.heliocentric_distance_au) / 2
        mutual_hill = mean_axis * ((fill_in.mass_kg + planet.mass_kg) / (3 * star.mass_kg)) ** (1 / 3)
        if abs(fill_in.heliocentric_distance_au - planet.heliocentric_distance_au) < MUTUAL_HILL_SPACING * mutual_hill:
            return False
    return True


def _rename_generated_planet(planet: Body, name: str) -> Body:
    moons = tuple(replace(moon, name=f"{name} {roman(index)}", parent=name)
                  for index, moon in enumerate(planet.moons, start=1))
    living = planet.with_life and replace(planet.with_life, name=name)
    return replace(planet, name=name, moons=moons, with_life=living)


def generate_real_system(record: RealStar, spec: GalaxySpec = MILKY_WAY) -> StarSystem:
    setting = setting_at(record.radius_kpc, record.azimuth_deg, record.z_pc, spec)
    star = record.star()
    age_years = record.age_gyr * 1e9
    host = record.remnant_host()
    temperate = not (record.known_planets or record.giant)
    known_architecture = [(k.distance_au, k.type_code)
                          for k in (_known_inputs(record, p, star) for p in record.known_planets)]
    if record.white_dwarf and host is None:
        # Low-mass binary remnants and age-inconsistent single-star fits have no inferred architecture.
        slots, belts = [], ()
    elif host is None:
        slots = _plan_orbits(record.seed, record.code, star, record.metallicity_dex, temperate=temperate)
        # The belts follow the known planets and every generated slot; a fill-in later dropped for crowding a
        # known planet sits next to that planet, so the giant-and-gap test barely changes.
        architecture = known_architecture + [
            (slot.distance_au, _slot_type(record.seed, record.code, slot, star, record.metallicity_dex))
            for slot in slots]
        belts = plan_belts(SeededRandom(record.seed, f"{record.code}/belts"), star, architecture)
    else:
        slots, architecture, progenitor = _white_dwarf_slots(record.seed, record.code, host, record.metallicity_dex,
                                                             temperate=temperate)
        belts = _white_dwarf_belts(record.seed, record.code, progenitor, host, architecture)
    supply = BeltSupply.of(belts)
    generated = _build_planets(record.seed, record.code, star, slots, prefix=record.display_name, age_years=age_years,
                               galaxy=setting, metallicity_dex=record.metallicity_dex, supply=supply, host=host)
    known = [_known_planet(record, planet, setting, belt_supply=supply) for planet in record.known_planets]
    stellar_surface_au = STELLAR_SURFACE_MARGIN * star.radius_km / AU_KM
    fill_ins = sorted((
        planet for planet in generated
        if planet.heliocentric_distance_au * (1 - planet.orbit.eccentricity) > stellar_surface_au
        and _clear_of_known(planet, known, star)
    ), key=lambda planet: planet.heliocentric_distance_au)
    known_letters = {planet.name.rpartition(" ")[2] for planet in known}
    available_letters = _planet_designations(known_letters)
    fill_ins = [_rename_generated_planet(planet, f"{record.display_name} {next(available_letters)}")
                for planet in fill_ins]
    planets = [*known, *fill_ins]
    prefix = record.display_name
    belts = _resolve_belt_members(belts, planets, seed=record.seed, name=record.code, prefix=prefix, star=star,
                                  age_years=age_years, stellar_density=setting.stellar_density, supply=supply)
    planets += belt_bodies(belts, planets, {"inner": f"{prefix} Inner Belt", "outer": f"{prefix} Outer Belt"},
                           seed=record.seed, name=record.code, star=star, age_years=age_years,
                           stellar_density=setting.stellar_density, supply=supply)
    return StarSystem(name=record.display_name, seed=record.seed, age_years=age_years, star=star,
                      planets=tuple(sorted(planets, key=lambda body: body.heliocentric_distance_au)),
                      galaxy=setting, metallicity_dex=record.metallicity_dex)


def generate_system_for(record: StarLike, spec: GalaxySpec = MILKY_WAY) -> StarSystem:
    """The planetary system of a star-layer record: its star, age and metallicity, its place's sky."""
    if isinstance(record, RealStar):
        return generate_real_system(record, spec)
    setting = setting_at(record.radius_kpc, record.azimuth_deg, record.z_pc, spec)
    star = record.star()
    if star.spectral_class in {"NS", "BH"}:
        # No core-collapse survivor or second-generation population is generated. This is a
        # model limit, not an assertion that pulsar planets cannot exist.
        return StarSystem(name=record.code, seed=record.seed, age_years=record.age_gyr * 1e9, star=star,
                          planets=(), galaxy=setting, metallicity_dex=record.metallicity_dex)
    return generate_system_around(record.seed, record.code, star, age_years=record.age_gyr * 1e9,
                                  galaxy=setting, metallicity_dex=record.metallicity_dex,
                                  host=record.remnant_host())
