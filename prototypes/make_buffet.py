"""PROTOTYPE — throwaway. Export a "buffet" of celestial bodies for the planet sandbox.

Bodies come from two sources, both using solar's physics:
  * Sol anchors parsed from solar/xml/milkyway-v005.xml (real values: calibration targets).
  * Procedural bodies built with solar/mysite/universe/procedural_generation.py, assembled
    in the same order solar's tests use (that module has no system orchestrator yet).

Every body gets `view_seed`: a hash of its canonical physical parameters, so the same
physics always yields the same rendered view. The name is deliberately excluded.

Fields that solar's generator does not produce (axial tilt, rotation period for unlocked
procedural bodies) are filled from the body's own RNG and listed in `filler`.

Run:  python make_buffet.py      (writes buffet.js next to this file; no Django needed)
"""

import hashlib
import importlib.util
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOLAR = HERE.parents[1] / "solar"
PG_PATH = SOLAR / "mysite" / "universe" / "procedural_generation.py"
SOL_XML = SOLAR / "xml" / "milkyway-v005.xml"

_spec = importlib.util.spec_from_file_location("solar_procgen", PG_PATH)
pg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pg)

UNIVERSE_SEED = 20251205
M_SUN = 1.989e30
M_EARTH = 5.972e24
R_EARTH_KM = 6371.0
AGE_YEARS = 4.6e9
SOL = {"star_type": "G", "temperature_k": 5778.0, "radius_km": 696340.0, "mass_kg": M_SUN}
ATMO_NONE = {
    "has_atmosphere": False,
    "atmosphere_type": "NONE",
    "surface_pressure_bar": 0.0,
    "atmosphere_height_km": 0.0,
}


def _round_sig(value, digits=6):
    if isinstance(value, bool) or not isinstance(value, float) or value == 0:
        return value
    return round(value, digits - 1 - int(math.floor(math.log10(abs(value)))))


def view_seed(body):
    """uint32 from the canonical physical parameters (name and bookkeeping excluded)."""
    physical = {
        key: body[key]
        for key in (
            "kind", "type_code", "mass_kg", "radius_km", "temperature_k",
            "orbital_distance_au", "albedo", "equilibrium_temperature_k",
            "axial_tilt_deg", "composition", "atmosphere", "host",
        )
        if key in body
    }

    def canon(obj):
        if isinstance(obj, dict):
            return {k: canon(obj[k]) for k in sorted(obj)}
        return _round_sig(obj)

    text = json.dumps(canon(physical), sort_keys=True, separators=(",", ":"))
    return int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)


def host_of(star):
    return {k: star[k] for k in ("star_type", "temperature_k", "radius_km", "mass_kg")}


def make_star(rng, star_type, name):
    temperature = pg.generate_star_temperature(rng, star_type)
    mass = pg.generate_star_mass_solar(rng, star_type) * M_SUN
    density = pg.generate_star_density(rng, star_type)
    radius = pg.calculate_star_radius_from_mass_density(mass, density)
    return {
        "name": name,
        "source": "procgen",
        "kind": "star",
        "type_code": star_type,
        "star_type": star_type,
        "temperature_k": temperature,
        "mass_kg": mass,
        "radius_km": radius,
        "luminosity_solar": pg.calculate_star_luminosity_solar(radius, temperature),
    }


def make_planet(rng, planet_type, distance_au, star, name):
    props = pg.PLANET_PROPERTIES_BY_TYPE[planet_type]
    composition = pg.generate_composition(rng, planet_type)
    mass = rng.uniform(*props["mass_range_earth"]) * M_EARTH
    radius = rng.uniform(*props["radius_range_earth"]) * R_EARTH_KM
    density = pg.calculate_density_from_composition(rng, composition, planet_type)
    first_albedo = pg.generate_albedo(rng, composition, planet_type, has_atmosphere=False)
    first_teq = pg.calculate_equilibrium_temperature(
        star["temperature_k"], star["radius_km"], distance_au, first_albedo
    )
    atmosphere = pg.generate_atmosphere(
        rng, planet_type, mass, radius, distance_au, first_teq, star["star_type"]
    )
    albedo = pg.generate_albedo(rng, composition, planet_type, atmosphere["has_atmosphere"])
    teq = pg.calculate_equilibrium_temperature(
        star["temperature_k"], star["radius_km"], distance_au, albedo
    )
    locked = pg.is_tidally_locked(distance_au, mass, radius, star["mass_kg"], AGE_YEARS)
    orbit_days = pg.calculate_orbital_period_days(distance_au, star["mass_kg"])
    return {
        "name": name,
        "source": "procgen",
        "kind": "planet",
        "type_code": planet_type,
        "host": host_of(star),
        "mass_kg": mass,
        "radius_km": radius,
        "density_kg_m3": density,
        "orbital_distance_au": distance_au,
        "albedo": albedo,
        "equilibrium_temperature_k": teq,
        "is_tidally_locked": locked,
        "rotation_period_hours": orbit_days * 24 if locked else rng.lognormvariate(math.log(20), 0.8),
        "axial_tilt_deg": 0.0 if locked else min(90.0, abs(rng.gauss(0, 22))),
        "composition": composition,
        "atmosphere": _atmo(atmosphere),
        "filler": ["axial_tilt_deg"] + ([] if locked else ["rotation_period_hours"]),
    }


def make_moon(rng, parent, star, name):
    moon = pg.generate_moon_properties(
        rng,
        parent_type=parent["type_code"],
        parent_mass_kg=parent["mass_kg"],
        parent_radius_km=parent["radius_km"],
        orbital_distance_au=rng.uniform(0.002, 0.01),
        star_temperature_k=star["temperature_k"],
        star_radius_km=star["radius_km"],
        system_age_years=AGE_YEARS,
        is_orbiting_star=False,
    )
    # solar's moon generator hardcodes 150 K for planet-orbiting moons; use the parent's orbit.
    teq = pg.calculate_equilibrium_temperature(
        star["temperature_k"], star["radius_km"], parent["orbital_distance_au"], moon["albedo"]
    )
    return {
        "name": name,
        "source": "procgen",
        "kind": "moon",
        "type_code": moon["variety"],
        "parent": parent["name"],
        "host": host_of(star),
        "mass_kg": moon["mass_kg"],
        "radius_km": moon["radius_km"],
        "density_kg_m3": moon["density_kg_m3"],
        "orbital_distance_au": parent["orbital_distance_au"],
        "albedo": moon["albedo"],
        "equilibrium_temperature_k": teq,
        "is_tidally_locked": True,
        "rotation_period_hours": rng.uniform(20, 400),
        "axial_tilt_deg": rng.uniform(0, 3),
        "composition": moon["composition"],
        "atmosphere": _atmo(moon["atmosphere"] or ATMO_NONE),
        "filler": ["axial_tilt_deg", "rotation_period_hours", "equilibrium_temperature_k (parent orbit)"],
    }


def _atmo(atmosphere):
    return {
        "has_atmosphere": atmosphere["has_atmosphere"],
        "atmosphere_type": atmosphere["atmosphere_type"],
        "surface_pressure_bar": atmosphere["surface_pressure_bar"],
        "atmosphere_height_km": atmosphere["atmosphere_height_km"],
    }


# --- Sol anchors -----------------------------------------------------------------

SOL_PLANETS = ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
SOL_MOONS = ["Luna", "Io", "Europa", "Ganymede", "Callisto", "Titan", "Enceladus", "Triton"]
MOON_TYPE_GUESS = {"Io": "R", "Europa": "I", "Ganymede": "I", "Callisto": "I",
                   "Titan": "O", "Enceladus": "I", "Triton": "I", "Luna": "R"}


def _f(node, tag, default=0.0):
    text = node.findtext(tag)
    return float(text) if text not in (None, "") else default


def _composition(node):
    comp = node.find("composition")
    out = {}
    for child in comp if comp is not None else []:
        text = (child.text or "").strip().lower()
        out[child.tag] = (text == "true") if text in ("true", "false") else float(text)
    return out


def _xml_atmo(node):
    atmo = node.find("atmosphere")
    if atmo is None:
        return dict(ATMO_NONE)
    kind = atmo.findtext("atmosphere_type") or "NONE"
    return {
        "has_atmosphere": kind != "NONE",
        "atmosphere_type": kind,
        "surface_pressure_bar": _f(atmo, "surface_pressure_bar"),
        "atmosphere_height_km": _f(atmo, "atmosphere_height_km"),
    }


def sol_anchors():
    root = ET.parse(SOL_XML).getroot()
    bodies = [{
        "name": "Sol", "source": "sol-xml", "kind": "star", "type_code": "G",
        "star_type": "G", "temperature_k": SOL["temperature_k"], "mass_kg": M_SUN,
        "radius_km": SOL["radius_km"], "luminosity_solar": 1.0,
    }]
    planets = {p.findtext("name"): p for p in root.iter("planet")}
    for name in SOL_PLANETS:
        p = planets[name]
        albedo = _f(p, "albedo", 0.3)
        distance = _f(p, "orbital_distance_au")
        bodies.append({
            "name": name, "source": "sol-xml", "kind": "planet", "type_code": p.findtext("type"),
            "host": dict(SOL), "mass_kg": _f(p, "mass_kg"), "radius_km": _f(p, "radius_km"),
            "density_kg_m3": _f(p, "density_kg_m3"), "orbital_distance_au": distance,
            "albedo": albedo,
            "equilibrium_temperature_k": pg.calculate_equilibrium_temperature(
                SOL["temperature_k"], SOL["radius_km"], distance, albedo),
            "is_tidally_locked": p.findtext("is_tidally_locked") == "true",
            "rotation_period_hours": _f(p, "rotation_period_hours", 24),
            "axial_tilt_deg": _f(p, "axial_tilt_deg"),
            "composition": _composition(p), "atmosphere": _xml_atmo(p), "filler": [],
        })
    for planet_name, p in planets.items():
        for m in p.iter("moon"):
            name = m.findtext("name")
            if name not in SOL_MOONS:
                continue
            albedo = _f(m, "albedo", 0.2)
            distance = _f(p, "orbital_distance_au")
            bodies.append({
                "name": name, "source": "sol-xml", "kind": "moon",
                "type_code": m.findtext("moon_type") or MOON_TYPE_GUESS[name],
                "parent": planet_name, "host": dict(SOL),
                "mass_kg": _f(m, "mass_kg"), "radius_km": _f(m, "radius_km"),
                "density_kg_m3": _f(m, "density_kg_m3"), "orbital_distance_au": distance,
                "albedo": albedo,
                "equilibrium_temperature_k": pg.calculate_equilibrium_temperature(
                    SOL["temperature_k"], SOL["radius_km"], distance, albedo),
                "is_tidally_locked": m.findtext("is_tidally_locked") == "true",
                "rotation_period_hours": _f(m, "rotation_period_hours", 100),
                "axial_tilt_deg": _f(m, "axial_tilt_deg"),
                "composition": _composition(m), "atmosphere": _xml_atmo(m),
                "filler": [] if m.findtext("moon_type") else ["type_code (guessed)"],
            })
    return bodies


# --- Procedural buffet -----------------------------------------------------------

# (planet type, orbital distance AU, host star type): hot and cold variants per type.
PLANET_SAMPLES = [
    ("SI", 0.04, "K"), ("SI", 1.6, "G"),
    ("TE", 0.25, "M"), ("TE", 1.0, "G"), ("TE", 1.3, "G"), ("TE", 2.4, "K"),
    ("SE", 0.3, "G"), ("SE", 1.1, "K"), ("SE", 6.0, "G"),
    ("CT", 0.03, "G"), ("CT", 0.08, "K"),
    ("IG", 0.4, "K"), ("IG", 20.0, "G"),
    ("GG", 0.05, "F"), ("GG", 1.2, "G"), ("GG", 5.2, "G"), ("GG", 12.0, "K"),
]


def procgen_bodies():
    bodies = []
    stars = {}
    for star_type in ["O", "B", "A", "F", "G", "K", "M"]:
        rng = pg.SeededRandom(UNIVERSE_SEED, f"star-{star_type}")
        stars[star_type] = make_star(rng, star_type, f"PG-{star_type} primary")
        bodies.append(stars[star_type])
    for index, (planet_type, distance, star_type) in enumerate(PLANET_SAMPLES):
        rng = pg.SeededRandom(UNIVERSE_SEED, f"planet-{index}")
        star = stars[star_type]
        name = f"PG-{star_type} {planet_type} @{distance:g}AU"
        planet = make_planet(rng, planet_type, distance, star, name)
        bodies.append(planet)
        if planet_type == "GG" and distance == 5.2:
            for k in range(6):
                moon_rng = pg.SeededRandom(UNIVERSE_SEED, f"moon-{index}-{k}")
                bodies.append(make_moon(moon_rng, planet, star, f"{name} moon {k + 1}"))
    return bodies


def main():
    bodies = sol_anchors() + procgen_bodies()
    for index, body in enumerate(bodies):
        body["id"] = index
        body["view_seed"] = view_seed(body)
    out = HERE / "buffet.js"
    payload = {"universe_seed": UNIVERSE_SEED, "generator": str(PG_PATH.relative_to(SOLAR.parent)), "bodies": bodies}
    out.write_text("// GENERATED by make_buffet.py — do not edit.\nwindow.BUFFET = "
                   + json.dumps(payload, indent=1) + ";\n", encoding="utf-8")
    print(f"wrote {out} ({len(bodies)} bodies)")
    for b in bodies:
        atmo = b.get("atmosphere", {}).get("atmosphere_type", "-")
        teq = b.get("equilibrium_temperature_k", b.get("temperature_k"))
        print(f"  {b['kind']:6} {b['type_code']:3} {b['name']:28} T={teq:8.0f}K atmo={atmo:9} seed={b['view_seed']:08x}")


if __name__ == "__main__":
    main()
