"""Contracts for encounter histories: events rewrite satellite systems, captures keep their source."""

from dataclasses import replace

import pytest

from galactic.bombardment import (
    MASSIVE_CAPTURE_MIN_KG, Target, _binary_capture_orbit, _primordial_hill_passes, sample_primordial_exchanges,
)
from galactic.catalog import find_body, load_catalog
from galactic.find import star_by_code
from galactic.generate import (
    _rename_generated_planet, generate_moon, generate_planet, generate_system, generate_system_for, realize_moons,
)
from galactic.history import apply_impacts_to_spin, plan_satellites, roll_events
from galactic.model import CaptureOrbit, Event
from galactic.procgen import SeededRandom
from galactic.stars import main_sequence_star

NEPTUNE = dict(planet_type="IG", mass_kg=1.024e26, radius_km=24_764.0, density_kg_m3=1638.0,
               hill_radius_km=1.16e8, age_years=4.6e9, equilibrium_temperature_k=47.0)
SATURN = dict(planet_type="GG", mass_kg=5.683e26, radius_km=60_268.0, density_kg_m3=687.0,
              hill_radius_km=6.5e7, age_years=4.6e9, equilibrium_temperature_k=81.0)


@pytest.fixture(scope="module")
def sol():
    return next(s for s in load_catalog() if s.name == "Sol System")


def test_binary_capture_needs_a_safe_pass_and_an_energy_exchange():
    mu, approach, inner, outer = 1.267e8, 200_000, 150_000, 25_000_000
    braking = (0.0, -0.6, 0.0)
    assert _binary_capture_orbit(mu, inner - 10, 0.1, braking, inner, outer) is None  # impact/disruption
    assert _binary_capture_orbit(mu, approach, 0.1, (0, 0, 0), inner, outer) is None  # slow flyby
    assert _binary_capture_orbit(mu, approach, 12, braking, inner, outer) is None  # fast flyby
    assert _binary_capture_orbit(mu, approach, 2, (0, -15, 0), inner, outer) is None  # struck on return
    assert _binary_capture_orbit(mu, approach, 2, (0, -0.07, 0), inner, outer) is None  # bound but too wide
    orbit = _binary_capture_orbit(mu, approach, 2, braking, inner, outer)
    assert orbit is not None
    assert 0 < orbit.eccentricity < 1
    assert orbit.semi_major_axis_km * (1 - orbit.eccentricity) == pytest.approx(approach)
    assert orbit.semi_major_axis_km * (1 + orbit.eccentricity) < outer


def test_sampled_capture_events_carry_the_bound_trajectory():
    # Enrich only the source reservoir so this rare-event test stays deterministic and cheap.
    target = Target(1.898e27, 69_911, 1_326, 6.2, 25, 4.6e9, 1.0, reservoir_scale=10_000)
    hill = 250_000_000
    events = roll_events(SeededRandom(878, "binary exchange"), planet_type="GG", target=target, hill_radius_km=hill)
    captures = [event for event in events if event.kind == "capture"]
    assert captures
    for event in captures:
        assert event.mass_kg < MASSIVE_CAPTURE_MIN_KG and not event.primordial_exchange
        orbit = event.capture_orbit
        assert orbit is not None
        assert orbit.semi_major_axis_km * (1 - orbit.eccentricity) > target.radius_km
        assert orbit.semi_major_axis_km * (1 + orbit.eccentricity) < 0.4 * hill


def test_primordial_exchange_requires_an_early_cold_ice_giant_disk():
    target = Target(NEPTUNE["mass_kg"], NEPTUNE["radius_km"], NEPTUNE["density_kg_m3"],
                    5.4, 30, 40e6, 1.0)
    hill = NEPTUNE["hill_radius_km"]

    def captures(kind, environment):
        rng = SeededRandom(17, "primordial eligibility")
        return [event for _ in range(128)
                for event in roll_events(rng, planet_type=kind, target=environment, hill_radius_km=hill)
                if event.primordial_exchange]

    early = captures("IG", target)
    assert early
    assert all(e.kind == "capture" and e.capture_orbit is not None
               and MASSIVE_CAPTURE_MIN_KG <= e.mass_kg <= 3e22 and 0 <= e.time_myr <= 40 for e in early)
    assert not captures("GG", target)
    assert not captures("IG", replace(target, insolation_equivalent_au=2.5))
    assert not captures("IG", replace(target, inside_disk=False))
    assert not captures("IG", replace(target, age_years=0))
    assert all(e.time_myr <= 100 for e in captures("IG", replace(target, age_years=4.6e9)))


def test_primordial_exposure_counts_large_binary_systems_and_not_lunar_crater_flux():
    # The reference disk contains about 17 systems in the matching *total* mass interval
    # before applying the observed binary fraction and including repeat Hill entries.
    assert _primordial_hill_passes(1e22, 3e22) == pytest.approx(600, rel=0.10)
    target = Target(NEPTUNE["mass_kg"], NEPTUNE["radius_km"], NEPTUNE["density_kg_m3"], 5.4, 30, 4.6e9, 1.0)
    hill = NEPTUNE["hill_radius_km"]

    def histories(environment):
        rng = SeededRandom(9, "primordial flux")
        return [list(sample_primordial_exchanges(rng, environment, hill_radius_km=hill)) for _ in range(128)]

    baseline = histories(target)
    assert any(baseline)
    assert baseline == histories(replace(target, reservoir_scale=10, local_supply=40, comet_supply=30))


def test_triton_scale_capture_wrecks_native_moons_and_leaves_a_retrograde_captive():
    ordinary = Event("capture", 20.0, "reservoir", 6e19, "I", "", capture_orbit=CaptureOrbit(12e6, 0.5))
    capture = Event("capture", 50.0, "native", 2.1e22, "I", "cold binary exchange", primordial_exchange=True)
    outcomes = [plan_satellites(SeededRandom(seed, "triton"), events=(ordinary, capture), **NEPTUNE)
                for seed in range(30)]
    disruptive = [p for p in outcomes if p.events[-1].kind == "disruptive_capture"]
    assert disruptive, "a capture outweighing the native moons should usually be disruptive"
    for plan in disruptive:
        captured = {m.formation_myr: m for m in plan.moons if m.origin == "captured"}
        assert set(captured) == {20, 50}
        assert captured[50].inclination_deg > 90 and captured[50].tidal_melt_myr is not None
        assert captured[20].mass_kg == ordinary.mass_kg and captured[20].eccentricity == 0.5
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


def test_tilted_ice_giants_debris_moons_warp_from_equator_to_orbital_plane():
    code = "GX 826-2+4-69"
    system = generate_system_for(star_by_code(code))
    planet = find_body((system,), f"{code} e")
    inner, middle, outer = planet.moons
    assert all(moon.origin == "impact_debris" for moon in planet.moons)
    assert inner.orbit.inclination_deg == pytest.approx(planet.spin.axial_tilt_deg, abs=10)
    assert outer.orbit.inclination_deg == pytest.approx(planet.orbit.inclination_deg, abs=5)
    assert 15 < middle.orbit.inclination_deg < inner.orbit.inclination_deg - 10
    expected_node = planet.spin.pole_longitude_deg + 90
    assert (inner.orbit.ascending_node_deg - expected_node + 180) % 360 - 180 == pytest.approx(0, abs=5)


@pytest.mark.parametrize(("obliquity", "near_i", "far_i"), [(60, 80, 20), (110, 130, 160)])
def test_regular_moon_planes_transition_to_the_planets_orbit(obliquity, near_i, far_i):
    star = main_sequence_star("Sol", 1.0)
    age = 4.6e9
    planet = generate_planet(SeededRandom(7, "plane"), star, 5, "Sol b", age_years=age,
                             planet_type="GG", known={"mass_kg": 1.9e27, "radius_km": 71_000}, with_moons=False)
    planet = replace(planet, orbit=replace(planet.orbit, inclination_deg=20, ascending_node_deg=90),
                     spin=replace(planet.spin, axial_tilt_deg=obliquity, pole_longitude_deg=0,
                                  rotation_period_hours=10))
    near = generate_moon(SeededRandom(21, "near"), planet, star, 4 * planet.radius_km, "Near",
                         age_years=age, origin="native", mass_kg=1e21)
    far = generate_moon(SeededRandom(21, "far"), planet, star, 300 * planet.radius_km, "Far",
                        age_years=age, origin="native", mass_kg=1e21)
    assert near.orbit.inclination_deg == pytest.approx(near_i, abs=3)
    assert far.orbit.inclination_deg == pytest.approx(far_i, abs=3)
    assert near.orbit.ascending_node_deg == pytest.approx(90, abs=3)
    captured = generate_moon(SeededRandom(21, "capture"), planet, star, 4 * planet.radius_km, "Capture",
                             age_years=age, origin="captured", inclination_deg=110, mass_kg=1e21)
    measured = generate_moon(SeededRandom(21, "measured"), planet, star, 4 * planet.radius_km, "Measured",
                             age_years=age, origin="native", mass_kg=1e21,
                             known={"inclination_deg": 8, "ascending_node_deg": 42})
    assert captured.orbit.inclination_deg == 110
    assert (measured.orbit.inclination_deg, measured.orbit.ascending_node_deg) == (8, 42)


@pytest.mark.parametrize(("parent", "events", "origin", "budget_fraction"), [
    (SATURN, (), "native", 3e-4),
    (NEPTUNE, (), "native", 3e-4),
    (NEPTUNE, (Event("giant_impact", 50, "native", 1e25, "I", ""),), "impact_debris", 1.5e-4),
])
def test_giant_satellite_counts_cross_the_old_candidate_ceiling(parent, events, origin, budget_fraction):
    populations = []
    for seed in range(512):
        plan = plan_satellites(SeededRandom(seed, "moon tail"), events=events, **parent)
        moons = [moon for moon in plan.moons if moon.origin == origin]
        assert sum(moon.mass_kg for moon in moons) <= parent["mass_kg"] * budget_fraction
        populations.append(len(moons))
    assert 0 in populations and max(populations) > 5


def test_satellite_plan_keeps_more_than_ten_surviving_captures():
    orbit = CaptureOrbit(6_000_000, 0.8)
    captures = tuple(Event("capture", 200.0 + i, "reservoir", 6e19, "I", "", capture_orbit=orbit) for i in range(24))
    plan = plan_satellites(SeededRandom(7, "many captures"), events=captures, **SATURN)
    captured = [m for m in plan.moons if m.origin == "captured"]
    assert sorted(m.formation_myr for m in captured) == [e.time_myr for e in captures]
    star = main_sequence_star("Sol", 1.0)
    planet = generate_planet(SeededRandom(7, "giant"), star, 9.5, "Sol b", age_years=SATURN["age_years"],
                             planet_type="GG", known={"mass_kg": SATURN["mass_kg"], "radius_km": SATURN["radius_km"]},
                             with_moons=False)
    moons = realize_moons(SeededRandom(7, "moon seeds"), planet, star, SATURN["age_years"], plan, 1.0)
    assert [moons[i].name for i in (0, 9, 10, 23)] == ["Sol b I", "Sol b X", "Sol b XI", "Sol b XXIV"]
    assert all(m.orbit.semi_major_axis_km == pytest.approx(orbit.semi_major_axis_km) for m in moons if m.origin == "captured")
    assert all(m.orbit.eccentricity == orbit.eccentricity for m in moons if m.origin == "captured")
    renamed = _rename_generated_planet(replace(planet, moons=moons), "Sol c")
    assert renamed.moons[23].name == "Sol c XXIV"
    assert renamed.moons[23].parent == "Sol c"


def test_captured_vagrants_keep_their_reservoirs_composition_not_their_parents(sol):
    earth = find_body((sol,), "Earth")
    metallic = generate_moon(SeededRandom(1, "m"), earth, sol.star, 1.5e6, "Vagrant M", age_years=4.6e9,
                             mass_kg=5e20, variety="M", origin="captured")
    icy = generate_moon(SeededRandom(2, "i"), earth, sol.star, 1.5e6, "Vagrant I", age_years=4.6e9,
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
