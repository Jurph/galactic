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

from .generate import (
    blackbody_rgb, build_atmosphere, composition_from, generate_moon, generate_planet, NO_ATMOSPHERE,
)
from .galaxy import setting_from_catalog
from .model import Event, Rings, Star, StarSystem
from .procgen import SeededRandom, calculate_equilibrium_temperature

DEFAULT_CATALOG = Path(__file__).resolve().parents[2] / "data" / "milkyway-v005.xml"
CATALOG_SEED = 20250607  # the XML's own universe seed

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
    if is_moon and _float(node, "orbital_period_hours") is not None:
        known["orbital_period_days"] = _float(node, "orbital_period_hours") / 24
    if not is_moon:
        known["orbital_period_days"] = _float(node, "orbital_period_days")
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
    return Star(node.findtext("name") or "?", spectral, temperature, _float(node, "mass_kg") or 1.989e30,
                _float(node, "radius_km") or 696340.0, _float(node, "luminosity_solar") or 1.0,
                blackbody_rgb(temperature))


def load_catalog(path: Path = DEFAULT_CATALOG, seed: int = CATALOG_SEED) -> tuple[StarSystem, ...]:
    root = ET.parse(path).getroot()
    systems = []
    for system in root.iter("system"):
        system_name = system.findtext("name") or "?"
        age = _float(system, "system_age_years") or 4.6e9
        coordinates = [_float(system, f"galactic_{axis}_ly") for axis in "xyz"]
        galaxy = setting_from_catalog(*coordinates) if None not in coordinates else None
        for star_node in system.findall("star"):
            star = _star(star_node)
            planets = []
            # Unknown orbits: same spacing draw as generate_system (inner edge ∝ √L, geometric steps).
            spacing = SeededRandom(seed, f"catalog/{star.name}/orbits")
            fallback_distance = spacing.uniform(0.05, 0.4) * math.sqrt(star.luminosity_solar)
            for planet_node in star_node.findall("planet"):
                name = planet_node.findtext("name") or "?"
                rng = SeededRandom(seed, f"catalog/{name}")
                distance = _float(planet_node, "orbital_distance_au")
                if distance is None:
                    distance = fallback_distance
                fallback_distance = distance * spacing.uniform(1.4, 2.2)
                teq = calculate_equilibrium_temperature(star.temperature_k, star.radius_km, distance,
                                                        _float(planet_node, "albedo") or 0.3)
                known = _known_body(planet_node, rng, is_moon=False, temperature_k=teq)
                density = galaxy.stellar_density if galaxy else 1.0
                planet = generate_planet(rng, star, distance, name, age_years=age, known=known, with_moons=False,
                                         stellar_density=density, history=CATALOG_HISTORY.get(name, ()))
                if _float(planet_node, "orbital_distance_au") is None:
                    planet = replace(planet, estimated=planet.estimated + ("orbital_distance_au",))
                moons = []
                for moon_node in planet_node.findall("moon"):
                    moon_name = moon_node.findtext("name") or "?"
                    moon_rng = SeededRandom(seed, f"catalog/{name}/{moon_name}")
                    semi_major_axis = _float(moon_node, "orbital_distance_km") or planet.radius_km * 10
                    moon_teq = calculate_equilibrium_temperature(star.temperature_k, star.radius_km, distance,
                                                                 _float(moon_node, "albedo") or 0.3)
                    moons.append(generate_moon(moon_rng, planet, star, semi_major_axis, moon_name, age_years=age,
                                               stellar_density=density, tidal_melt_myr=CATALOG_TIDAL_MELT_MYR.get(moon_name),
                                               origin=CATALOG_MOON_ORIGIN.get(moon_name, "unknown"),
                                               known=_known_body(moon_node, moon_rng, is_moon=True, temperature_k=moon_teq)))
                planets.append(replace(planet, moons=tuple(moons), rings=CATALOG_RINGS.get(name)))
            systems.append(StarSystem(name=system_name, seed=seed, age_years=age, star=star, planets=tuple(planets),
                                      galaxy=galaxy))
    return tuple(systems)


def find_body(systems: tuple[StarSystem, ...], name: str):
    for system in systems:
        for planet in system.planets:
            if planet.name == name:
                return planet
            for moon in planet.moons:
                if moon.name == name:
                    return moon
    raise KeyError(name)
