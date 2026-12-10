"""Contracts for encounter histories: events rewrite satellite systems, captures keep their source."""

from dataclasses import replace

import pytest

from galactic.catalog import find_body, load_catalog
from galactic.generate import generate_moon, generate_system
from galactic.history import apply_impacts_to_spin, plan_satellites
from galactic.model import Event
from galactic.procgen import SeededRandom
from galactic.stellar import Host

NEPTUNE = dict(planet_type="IG", mass_kg=1.024e26, radius_km=24_764.0, density_kg_m3=1638.0,
               hill_radius_km=1.16e8, age_years=4.6e9, equilibrium_temperature_k=47.0)
SATURN = dict(planet_type="GG", mass_kg=5.683e26, radius_km=60_268.0, density_kg_m3=687.0,
              hill_radius_km=6.5e7, age_years=4.6e9, equilibrium_temperature_k=81.0)


@pytest.fixture(scope="module")
def sol():
    return next(s for s in load_catalog() if s.name == "Sol System")


def test_triton_scale_capture_wrecks_native_moons_and_leaves_a_retrograde_captive():
    capture = Event("capture", 200.0, "reservoir", 2.1e22, "I", "from the outer reservoir")
    outcomes = [plan_satellites(SeededRandom(seed, "triton"), events=(capture,), **NEPTUNE) for seed in range(30)]
    disruptive = [p for p in outcomes if p.events[0].kind == "disruptive_capture"]
    assert disruptive, "a capture outweighing the native moons should usually be disruptive"
    for plan in disruptive:
        captured = [m for m in plan.moons if m.origin == "captured"]
        assert len(captured) == 1 and captured[0].inclination_deg > 90
        assert {m.origin for m in plan.moons} <= {"captured", "reaccreted"}
        assert plan.rings is not None and plan.rings.origin == "capture_debris"


def test_saturn_style_loss_leaves_one_dominant_moon_and_icy_rings():
    loss = Event("moon_loss", 5.0, "internal", 0.0, "I", "")
    for seed in range(10):
        plan = plan_satellites(SeededRandom(seed, "saturn"), events=(loss,), **SATURN)
        masses = [m.mass_kg for m in plan.moons]
        assert max(masses) / sum(masses) > 0.8
        assert plan.rings is not None and plan.rings.composition == "ice"
        assert plan.rings.outer_radius_planet_radii == pytest.approx(2.44 * (687 / 920) ** (1 / 3))


def test_a_warm_giant_cannot_keep_ice_rings():
    loss = Event("moon_loss", 5.0, "internal", 0.0, "I", "")
    warm = {**SATURN, "equilibrium_temperature_k": 345.0}
    plan = plan_satellites(SeededRandom(0, "warm"), events=(loss,), **warm)
    assert plan.rings is not None and plan.rings.composition == "rock"


def test_captured_vagrants_keep_their_reservoirs_composition_not_their_parents(sol):
    earth = find_body((sol,), "Earth")
    metallic = generate_moon(SeededRandom(1, "m"), earth, Host.single(sol.primary), 1.5e6, "Vagrant M", body_id="test", age_years=4.6e9,
                             mass_kg=5e20, variety="M", origin="captured")
    icy = generate_moon(SeededRandom(2, "i"), earth, Host.single(sol.primary), 1.5e6, "Vagrant I", body_id="test", age_years=4.6e9,
                        mass_kg=5e20, variety="I", origin="captured")
    assert max(metallic.surface.materials, key=metallic.surface.materials.get) == "metal"
    assert metallic.density_kg_m3 > 5000
    assert icy.composition.ice >= 0.4 and icy.density_kg_m3 < 2500  # an ice ball no Earth disk could make
    assert icy.origin == metallic.origin == "captured"


def test_large_giant_impacts_tip_the_pole(sol):
    uranus, jupiter = find_body((sol,), "Uranus"), find_body((sol,), "Jupiter")
    upright = replace(uranus.spin, axial_tilt_deg=0.0)
    impact = Event("giant_impact", 50.0, "native", 0.15 * uranus.mass_kg, "R", "")
    tilts = [apply_impacts_to_spin(SeededRandom(seed, "kick"), upright, (impact,), uranus.mass_kg, uranus.radius_km,
                                   giant=True).axial_tilt_deg for seed in range(50)]
    assert max(tilts) > 60
    assert apply_impacts_to_spin(SeededRandom(0, "kick"), upright, (), uranus.mass_kg, uranus.radius_km,
                                 giant=True).axial_tilt_deg == 0.0
    # Angular momentum, not mass ratio alone: an Earth mass barely tips Jupiter.
    earth_mass = Event("giant_impact", 50.0, "native", 5.97e24, "R", "")
    jupiter_upright = replace(jupiter.spin, axial_tilt_deg=0.0)
    assert max(apply_impacts_to_spin(SeededRandom(seed, "kick"), jupiter_upright, (earth_mass,), jupiter.mass_kg,
                                     jupiter.radius_km, giant=True).axial_tilt_deg for seed in range(50)) < 5


def test_catalog_records_published_moon_origins_and_rings(sol):
    assert find_body((sol,), "Luna").origin == "impact_debris"
    assert find_body((sol,), "Triton").origin == "captured"
    assert find_body((sol,), "Io").origin == "native"
    assert find_body((sol,), "Saturn").rings.optical_depth >= 0.1
    assert find_body((sol,), "Earth").rings is None


@pytest.mark.parametrize("spectral_class", ["B", "G", "M"])
def test_one_reservoir_keeps_encounters_sane_around_any_star(spectral_class):
    # Luminous stars' planets sit far out with huge Hill spheres, M dwarfs' close in with dense disks; the
    # reservoir follows disk surface density and ends at the disk edge, so encounters stay tens at most
    # (they ran to hundreds and thousands when it didn't).
    for seed in range(4):
        system = generate_system(seed, f"T{seed}", spectral_class=spectral_class)
        for planet in system.planets:
            kinds = [e.kind for e in planet.history]
            assert kinds.count("capture") <= 10 and kinds.count("partial_capture") <= 60, (planet.name, kinds)
            assert len([m for m in planet.moons if m.origin == "disruption_debris"]) <= 2
