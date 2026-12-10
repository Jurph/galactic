"""Catalog systems (real stars and planets) from solar's universe XML, through the same cascade.

Real values override cascade steps; anything the XML lacks is drawn from procgen tables and
listed in Body.estimated. Moons come only from the catalog (none are invented for real systems).
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from dataclasses import replace
from pathlib import Path
from typing import Any

from .belts import SOL_BELTS, BeltSupply
from .generate import (
    belt_bodies, build_atmosphere, composition_from, generate_dwarf_planet, generate_moon, generate_planet,
    next_semi_major_axis, plan_belts, NO_ATMOSPHERE,
)
from .galaxy import setting_from_catalog
from .orbits import AU_KM
from .stars import blackbody_rgb
from .model import Event, Rings, Star, StarSystem
from .procgen import SeededRandom
from .real_multiples import real_families
from .stellar import Host, Pair, PairOrbit, StellarEnvironment

DEFAULT_CATALOG = Path(__file__).resolve().parents[2] / "data" / "milkyway-v005.xml"
CATALOG_SEED = 20250607  # the XML's own universe seed
SOL_BELT_NAMES = {"inner": "Asteroid Belt", "outer": "Kuiper Belt"}

# Published origins of Sol's moons; "unknown" where the literature is split.
#   Luna: giant impact. Galileans and Jupiter's inner moons: native disk (Canup & Ward 2002; Sasaki
#   et al. 2010). Jupiter's outer irregulars: captured (Nesvorný et al. 2007). Titan: native survivor
#   (Canup 2010). Uranus's major moons: impact vapor disk (Ida et al. 2020). Triton: captured (Agnor &
#   Hamilton 2006). Phobos/Deimos (capture vs impact vs partial capture) and Saturn's mid-sized moons
#   (ring-spawned vs merger debris) are contested.
_JOVIAN_IRREGULARS = ("Himalia", "Elara", "Lysithea", "Leda", "Pasiphae", "Carme", "Sinope", "Ananke",
                      "Carpo", "Valetudo", "Dia")
CATALOG_MOON_ORIGIN = {
    "Luna": "impact_debris",
    **{name: "native" for name in ("Io", "Europa", "Ganymede", "Callisto", "Amalthea", "Thebe", "Metis", "Adrastea")},
    **{name: "captured" for name in _JOVIAN_IRREGULARS},
    "Titan": "native",
    **{name: "impact_debris" for name in ("Miranda", "Ariel", "Umbriel", "Titania", "Oberon")},
    "Triton": "captured",
    "Charon": "impact_debris",
}

# Sol's ring systems (radii in planet equatorial radii; optical depth averaged over the ring area).
# Saturn: D ring to A ring outer edge, mass from Cassini (Iess et al. 2019). Jupiter: halo + main ring.
# Uranus: ring 6 to the ε ring, very dark. Neptune: Galle to Adams ring, dusty.
CATALOG_RINGS = {
    # Gaps: Cassini Division (Mimas 2:1; 117,580–122,170 km) and the Encke Gap (cleared by Pan).
    "Saturn": Rings("unknown", "ice", 1.11, 2.27, 1.0, 1.54e19, 0.5, None, ((1.99, 0.076, 0.9), (2.217, 0.006, 1.0))),
    "Jupiter": Rings("unknown", "dust", 1.29, 1.81, 1e-6, 1e14, 0.05, None),
    "Uranus": Rings("unknown", "rock", 1.64, 2.00, 0.01, 1e16, 0.02, None),
    "Neptune": Rings("unknown", "dust", 1.69, 2.54, 1e-4, 1e16, 0.05, None),
}

# Giant impacts the literature broadly agrees on. Theia: ~0.1 Earth masses some 30–100 Myr in (Canup 2004).
# Uranus: ~2 Earth masses (Kegerreis et al. 2018). Borealis on Mars is left to the bombardment (debated).
CATALOG_HISTORY = {
    "Earth": (Event("giant_impact", 60.0, "native", 0.1 * 5.972e24, "R", "Theia: the Moon-forming impact"),),
    "Uranus": (Event("giant_impact", 20.0, "native", 2 * 5.972e24, "R", "the tipping impact"),),
}
# Surface clocks restarted from outside the bombardment: Triton's crater count says 10–100 Myr
# (Schenk & Zahnle 2007), its capture tides melted it (time after formation, Myr).
CATALOG_TIDAL_MELT_MYR = {"Triton": 4550.0}

# J2000 mean elements (e, i°, mean longitude L°, longitude of perihelion ϖ°, ascending node Ω°) from JPL's
# "Approximate Positions of the Planets" (Standish). Earth's node is undefined at i ≈ 0. Ceres: JPL
# small-body database, rounded (its mean longitude is approximate).
CATALOG_ORBITS = {
    "Mercury": (0.20564, 7.005, 252.250, 77.458, 48.331),
    "Venus": (0.00678, 3.395, 181.979, 131.602, 76.680),
    "Earth": (0.01671, 0.0, 100.465, 102.938, 0.0),
    "Mars": (0.09339, 1.850, 355.447, 336.056, 49.560),
    "Jupiter": (0.04839, 1.304, 34.396, 14.728, 100.474),
    "Saturn": (0.05386, 2.486, 49.954, 92.599, 113.662),
    "Uranus": (0.04726, 0.773, 313.238, 170.954, 74.017),
    "Neptune": (0.00859, 1.770, 304.880, 44.965, 131.784),
    "Pluto": (0.24883, 17.140, 238.929, 224.069, 110.304),
    "Ceres": (0.0758, 10.59, 160.0, 153.8, 80.3),
}

# Moons solar's file lacks. Charon (New Horizons; Stern et al. 2015): a giant-impact twin (Canup 2005),
# mutually locked with Pluto.
CATALOG_EXTRA_MOONS: dict[str, tuple[dict[str, Any], ...]] = {
    "Pluto": ({
        "name": "Charon", "semi_major_axis_km": 19_591.0, "type_code": "I", "mass_kg": 1.586e21, "radius_km": 606.0,
        "density_kg_m3": 1702.0, "albedo": 0.25, "orbital_period_days": 6.387, "rotation_period_hours": 153.3,
        "axial_tilt_deg": 0.0, "tidal_lock": "parent", "atmosphere": NO_ATMOSPHERE,
        "composition": composition_from({"iron_content": 0.0, "ice_content": 0.45, "has_methane": False,
                                         "has_sulfur": False, "water_coverage": 0.0, "carbon_content": 0.0,
                                         "organic_haze": 0.0}),
    },),
}


def _float(node: ET.Element, tag: str) -> float | None:
    text = node.findtext(tag)
    return float(text) if text not in (None, "") else None


def _bool(node: ET.Element, tag: str) -> bool | None:
    text = node.findtext(tag)
    return None if text is None else text.strip().lower() == "true"


def _composition(node: ET.Element):
    comp = node.find("composition")
    if comp is None:
        return None
    raw: dict[str, Any] = {}
    for child in comp:
        text = (child.text or "").strip().lower()
        raw[child.tag] = (text == "true") if text in ("true", "false") else float(text)
    return composition_from(raw)


def _known_body(node: ET.Element, rng: SeededRandom, *, is_moon: bool, temperature_k: float) -> dict[str, Any]:
    mass, radius = _float(node, "mass_kg"), _float(node, "radius_km")
    period_hours = _float(node, "rotation_period_hours")
    locked = _bool(node, "is_tidally_locked")
    known: dict[str, Any] = {
        "type_code": node.findtext("moon_type" if is_moon else "type"),
        "mass_kg": mass, "radius_km": radius,
        "density_kg_m3": _float(node, "density_kg_m3"),
        "albedo": _float(node, "albedo"),
        "composition": _composition(node),
        # Catalog marks retrograde rotation with a negative period; the model uses tilt > 90° instead.
        "rotation_period_hours": abs(period_hours) if period_hours is not None else None,
        "axial_tilt_deg": _float(node, "axial_tilt_deg"),
        "tidal_lock": None if locked is None else ("parent" if is_moon else "star") if locked else "none",
    }
    if not is_moon and node.findtext("name") == "Mars" and known["composition"] is not None:
        # Polar layered deposits cover about 2.4e6 km² of Mars's 1.448e8 km²
        # surface, so retain a small but nonzero water inventory (~0.017).
        known["composition"] = replace(known["composition"], water_coverage=0.017)
    if is_moon and _float(node, "orbital_period_hours") is not None:
        known["orbital_period_days"] = _float(node, "orbital_period_hours") / 24
    if not is_moon:
        known["orbital_period_days"] = _float(node, "orbital_period_days")
        if node.findtext("name") == "Mercury":
            known["spin_orbit_ratio"] = 1.5  # measured sidereal 3:2 spin–orbit resonance
    atmosphere = node.find("atmosphere")
    if atmosphere is not None and mass and radius:
        kind = atmosphere.findtext("atmosphere_type") or "NONE"
        known["atmosphere"] = build_atmosphere(rng, kind, mass, radius, temperature_k, _float(atmosphere, "surface_pressure_bar"))
    elif mass and radius and (node.find("composition") is not None):
        known["atmosphere"] = NO_ATMOSPHERE  # a described body without an <atmosphere> has none
    return known


def _star(node: ET.Element) -> Star:
    temperature = _float(node, "temperature_k") or 5778.0
    spectral = (node.findtext("type") or "G")[0]
    return Star(
        node.findtext("name") or "?", spectral, temperature, _float(node, "mass_kg") or 1.989e30,
        _float(node, "radius_km") or 696340.0, _float(node, "luminosity_solar") or 1.0,
        blackbody_rgb(temperature), source="catalog",
    )


def load_catalog(path: Path = DEFAULT_CATALOG, seed: int = CATALOG_SEED) -> tuple[StarSystem, ...]:
    root = ET.parse(path).getroot()
    grouped: dict[str, list[ET.Element]] = {}
    for row in root.iter("system"):
        grouped.setdefault(row.findtext("name") or "?", []).append(row)
    systems = []
    for system_name, rows in grouped.items():
        system = rows[0]
        age = _float(system, "system_age_years") or 4.6e9
        coordinates = [_float(system, f"galactic_{axis}_ly") for axis in "xyz"]
        galaxy = setting_from_catalog(*coordinates) if None not in coordinates else None
        nodes = [node for row in rows for node in row.findall("star")]
        ordered = sorted(((node, _star(node)) for node in nodes), key=lambda entry: -entry[1].mass_kg)
        stars = tuple(replace(star, component=chr(ord("A") + i)) for i, (_, star) in enumerate(ordered))
        # The bundled visual binaries have orbit records in the real-star layer. XML bodies retain
        # their own measurements and streams, with the current component labels and lighting.
        sources = {"Alpha Centauri System": "HIP 71683", "Sirius System": "HIP 32349",
                   "61 Cygni System": "HIP 104214"}
        family = real_families().get(sources.get(system_name, "")) if len(stars) == 2 else None
        pair = next((pair for pair in family.environment.pairs if {pair.primary, pair.secondary} == {"A", "B"}),
                    None) if family else None
        env = (StellarEnvironment(Pair(stars[0], stars[1], PairOrbit(
            pair.semi_major_axis_au, pair.eccentricity, pair.inclination_deg, pair.phase_deg,
            pair.period_days, pair.source))) if pair else None)
        hosts = {host.label: host for host in env.hosts} if env else {}
        all_planets = []
        for (star_node, _), star in zip(ordered, stars):
            host = hosts.get(star.component) or Host.single(star)
            id_prefix = "" if star.component == "A" else f"{star.component}/"
            density = galaxy.stellar_density if galaxy else 1.0
            # Unknown orbits: same draw as generate_system (inner edge ∝ √L, then EPOS spacing).
            spacing = SeededRandom(seed, f"catalog/{star.name}/orbits")
            fallback_distance = spacing.uniform(0.05, 0.4) * math.sqrt(host.luminosity_solar)
            orbits = []
            for planet_node in star_node.findall("planet"):
                distance = _float(planet_node, "orbital_distance_au")
                orbits.append((planet_node, fallback_distance if distance is None else distance))
                fallback_distance = next_semi_major_axis(spacing, orbits[-1][1])
            # Sol's belts are measured; every other catalog star gets the procedural ones its planets allow.
            if star.name == "Sol":
                belts, belt_names = SOL_BELTS, SOL_BELT_NAMES
            else:
                belts = plan_belts(SeededRandom(seed, f"catalog/{star.name}/belts"), host,
                                   [(distance, node.findtext("type") or "") for node, distance in orbits])
                belt_names = {"inner": f"{star.name} Inner Belt", "outer": f"{star.name} Outer Belt"}
            supply = BeltSupply.of(belts)
            planets = []
            for planet_node, distance in orbits:
                name = planet_node.findtext("name") or "?"
                rng = SeededRandom(seed, f"catalog/{name}")
                teq = host.light(distance).equilibrium_temperature_k(_float(planet_node, "albedo") or 0.3)
                known = _known_body(planet_node, rng, is_moon=False, temperature_k=teq) | _orbit_elements(name)
                planet = generate_planet(rng, host, distance, name, body_id=f"{id_prefix}{name}", age_years=age, known=known,
                                         with_moons=False, stellar_density=density,
                                         history=CATALOG_HISTORY.get(name, ()), belt_supply=supply)
                if _float(planet_node, "orbital_distance_au") is None:
                    planet = replace(planet, estimated=planet.estimated + ("orbital_distance_au",))
                moons = []
                for moon_node in planet_node.findall("moon"):
                    moon_name = moon_node.findtext("name") or "?"
                    moon_rng = SeededRandom(seed, f"catalog/{name}/{moon_name}")
                    semi_major_axis = _float(moon_node, "orbital_distance_km") or planet.radius_km * 10
                    moon_teq = host.light(distance).equilibrium_temperature_k(_float(moon_node, "albedo") or 0.3)
                    moons.append(generate_moon(moon_rng, planet, host, semi_major_axis, moon_name,
                                               body_id=f"{id_prefix}{moon_name}", age_years=age,
                                               stellar_density=density, tidal_melt_myr=CATALOG_TIDAL_MELT_MYR.get(moon_name),
                                               origin=CATALOG_MOON_ORIGIN.get(moon_name, "unknown"),
                                               known=_known_body(moon_node, moon_rng, is_moon=True, temperature_k=moon_teq),
                                               belt_supply=supply))
                planets.append(replace(planet, moons=tuple(moons), rings=CATALOG_RINGS.get(name)))
            # solar lists dwarf planets as moons of the star itself.
            for dwarf_node in star_node.findall("moon"):
                planets.append(_dwarf_planet(dwarf_node, host, seed=seed, age=age, density=density, supply=supply))
            planets += belt_bodies(belts, planets, belt_names, seed=seed, name=f"catalog/{star.name}", host=host,
                                   age_years=age, stellar_density=density, supply=supply,
                                   source="catalog" if star.name == "Sol" else "procgen", id_prefix=id_prefix)
            planets.sort(key=lambda p: p.orbit.semi_major_axis_km)
            all_planets.extend(planets)
        if stars:
            systems.append(StarSystem(name=system_name, seed=seed, age_years=age, stars=stars,
                                      planets=tuple(all_planets), galaxy=galaxy, pairs=env.pairs if env else ()))
    return tuple(systems)


def catalog_planet_classes(path: Path = DEFAULT_CATALOG) -> dict[str, str]:
    """The catalog's own planet classes: generation priors, not the physics class bodies report."""
    root = ET.parse(path).getroot()
    return {node.findtext("name") or "?": node.findtext("type") or "" for node in root.iter("planet")}


def _orbit_elements(name: str) -> dict[str, float]:
    if name not in CATALOG_ORBITS:
        return {}
    keys = ("eccentricity", "inclination_deg", "longitude_at_epoch_deg", "longitude_of_periapsis_deg",
            "ascending_node_deg")
    return dict(zip(keys, CATALOG_ORBITS[name]))


def _dwarf_planet(node: ET.Element, host: Host, *, seed: int, age: float, density: float, supply: BeltSupply):
    name = node.findtext("name") or "?"
    rng = SeededRandom(seed, f"catalog/{name}")
    distance = (_float(node, "orbital_distance_km") or 0.0) / AU_KM
    teq = host.light(distance).equilibrium_temperature_k(_float(node, "albedo") or 0.3)
    known = _known_body(node, rng, is_moon=True, temperature_k=teq) | _orbit_elements(name)
    known["variety"] = known.pop("type_code")
    known.pop("tidal_lock")
    dwarf = generate_dwarf_planet(rng, host, distance, name, body_id=name, age_years=age, known=known,
                                  stellar_density=density, belt_supply=supply)
    moons = []
    for moon_known in CATALOG_EXTRA_MOONS.get(name, ()):
        moon_name = moon_known["name"]
        moon_rng = SeededRandom(seed, f"catalog/{name}/{moon_name}")
        fields = {k: v for k, v in moon_known.items() if k not in ("name", "semi_major_axis_km")}
        moons.append(generate_moon(moon_rng, dwarf, host, moon_known["semi_major_axis_km"], moon_name,
                                   body_id=moon_name, age_years=age,
                                   stellar_density=density, origin=CATALOG_MOON_ORIGIN.get(moon_name, "unknown"),
                                   known=fields, belt_supply=supply))
    return replace(dwarf, moons=tuple(moons))


def find_body(systems: tuple[StarSystem, ...], name: str):
    for system in systems:
        for planet in system.planets:
            if planet.name == name:
                return planet
            for moon in planet.moons:
                if moon.name == name:
                    return moon
    raise KeyError(name)
