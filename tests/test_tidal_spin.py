import math
from dataclasses import replace

import pytest

from galactic import generate, history
from galactic.catalog import find_body, load_catalog
from galactic.generate import generate_planet, realize_moons
from galactic.history import MoonPlan, SatellitePlan
from galactic.model import Atmosphere, Event, Orbit, Spin
from galactic.orbits import AU_KM, G, TidalSpinBudget
from galactic.procgen import SeededRandom
from galactic.stellar import Host


@pytest.fixture(scope="module")
def sol():
    return next(s for s in load_catalog() if s.name == "Sol System")


def test_budget_scales_with_distance_mass_and_radius():
    orbit = Orbit(AU_KM, 365.25, 0, 0, 0, 0, 0)

    def budget(axis=AU_KM, mass=5.972e24, radius=6371, primary=1.989e30):
        return TidalSpinBudget.for_orbit(replace(orbit, semi_major_axis_km=axis),
                                        mass, radius, primary, target="star").damping_per_year

    assert budget() == pytest.approx(2.0e-12, rel=0.02)
    assert budget(axis=2 * AU_KM) == pytest.approx(budget() / 64)
    assert budget(primary=2 * 1.989e30) == pytest.approx(4 * budget())
    assert budget(mass=2 * 5.972e24, radius=2 * 6371) == pytest.approx(4 * budget())


@pytest.mark.parametrize("start_hours", [24, 480])
def test_partial_budget_moves_spin_toward_synchronism_from_either_side(start_hours):
    budget = TidalSpinBudget(240, 1, "star", 1, 0.01)
    initial = Spin(start_hours, 0, 15, "none")
    assert budget.evolve(initial, 0) == initial
    partial = budget.evolve(initial, math.log(2))
    assert partial.rotation_period_hours == pytest.approx(2 / (1 / start_hours + 1 / 240))
    assert partial.tidal_lock == "none"
    assert budget.evolve(partial, 10) == Spin(240, 0, 15, "star")


def test_eccentric_tide_reaches_asynchronous_equilibrium():
    orbit = Orbit(0.1 * AU_KM, 11.55, 0.2, 0, 0, 0, 0)
    budget = TidalSpinBudget.for_orbit(orbit, 5.972e24, 6371, 1.989e30, target="star")
    spin = budget.evolve(Spin(24, 15, 0, "none"), 5e9)
    assert spin.tidal_lock == "none"
    assert orbit.period_days * 24 / spin.rotation_period_hours == pytest.approx(1.2419, rel=1e-4)


@pytest.mark.parametrize(("eccentricity", "ratio"), [(0.2, 1.5), (0.5, 4.0)])
def test_crossed_higher_resonance_can_capture_a_solid(eccentricity, ratio, monkeypatch):
    orbit = Orbit(0.1 * AU_KM, 11.55, eccentricity, 0, 0, 0, 0)
    budget = TidalSpinBudget.for_orbit(orbit, 5.972e24, 6371, 1.989e30, target="star")
    initial = Spin(orbit.period_days * 24 / (ratio + 0.1), 5, 0, "none")
    rng = SeededRandom(7)
    monkeypatch.setattr(rng, "uniform", lambda *args: 0.0)
    assert budget.evolve(initial, 1.0, resonance_rng=rng).spin_orbit_ratio is None
    captured = budget.evolve(initial, 5e9, resonance_rng=rng)
    assert captured.spin_orbit_ratio == ratio
    assert captured.rotation_period_hours == orbit.period_days * 24 / ratio
    assert captured.tidal_lock == "none"
    assert budget.evolve(captured, 5e9, resonance_rng=rng) == captured
    impact = Event("giant_impact", 100, "native", 2e23, "R", "")
    assert history.apply_impacts_to_spin(SeededRandom(7), captured, (impact,), 5.972e24, 6371,
                                         giant=False).spin_orbit_ratio is None


def test_failed_capture_does_not_prevent_a_lower_resonance(monkeypatch):
    orbit = Orbit(0.1 * AU_KM, 11.55, 0.2, 0, 0, 0, 0)
    budget = TidalSpinBudget.for_orbit(orbit, 5.972e24, 6371, 1.989e30, target="star")
    initial = Spin(orbit.period_days * 24 / 2.1, 0, 0, "none")
    rng = SeededRandom(7)
    monkeypatch.setattr(rng, "uniform", lambda *args: 0.0)
    assert budget.evolve(initial, 5e9, resonance_rng=rng).spin_orbit_ratio == 2
    draws = iter((0.99, 0.0))
    monkeypatch.setattr(rng, "uniform", lambda *args: next(draws))
    assert budget.evolve(initial, 5e9, resonance_rng=rng).spin_orbit_ratio == 1.5


@pytest.mark.parametrize(("eccentricity", "giant"), [(0, False), (0.2, True)])
def test_higher_resonance_requires_both_eccentricity_and_a_permanent_figure(eccentricity, giant, monkeypatch):
    orbit = Orbit(0.1 * AU_KM, 11.55, eccentricity, 0, 0, 0, 0)
    budget = TidalSpinBudget.for_orbit(orbit, 5.972e24, 6371, 1.989e30, target="star", giant=giant)
    rng = SeededRandom(7)
    monkeypatch.setattr(rng, "uniform", lambda *args: pytest.fail("no eligible resonance"))
    assert budget.evolve(Spin(24, 0, 0, "none"), 5e9, resonance_rng=rng).spin_orbit_ratio is None


def test_liquid_ocean_can_make_the_difference_between_partial_braking_and_lock():
    orbit = Orbit(0.45 * AU_KM, 110.26, 0, 0, 0, 0, 0)
    dry = TidalSpinBudget.for_orbit(orbit, 5.972e24, 6371, 1.989e30, target="star")
    wet = TidalSpinBudget.for_orbit(orbit, 5.972e24, 6371, 1.989e30, target="star", ocean_fraction=0.71)
    initial = Spin(24, 0, 0, "none")
    assert dry.evolve(initial, 2e9).tidal_lock == "none"
    assert wet.evolve(initial, 2e9).tidal_lock == "star"


def test_thermal_tide_can_balance_braking_on_either_side_of_synchronous_spin():
    orbit = Orbit(0.3 * AU_KM, 60, 0, 0, 0, 0, 0)
    air = Atmosphere("N2", 1, 28, 8, 65)
    budget = TidalSpinBudget.for_orbit(orbit, 5.972e24, 6371, 1.989e30, target="star",
                                      atmosphere=air, stellar_flux=1366)
    prograde = budget.evolve(Spin(24, 0, 0, "none"), 1e12)
    retrograde = budget.evolve(Spin(24, 180, 0, "none"), 1e12)
    assert prograde.tidal_lock == retrograde.tidal_lock == "none"
    assert prograde.axial_tilt_deg == 0 and retrograde.axial_tilt_deg == 180
    n = math.tau / (orbit.period_days * 86400)
    offset = budget.thermal_frequency * math.sqrt(budget.thermal_ratio - 1)
    assert math.tau / (prograde.rotation_period_hours * 3600) == pytest.approx(n + offset)
    assert -math.tau / (retrograde.rotation_period_hours * 3600) == pytest.approx(n - offset)


def test_thermal_torque_respects_elapsed_time_not_just_the_equilibrium():
    n, frequency = math.tau / (240 * 3600), 1e-6
    # For offset=0, ratio=2 the exact solution in y=((omega-n)/frequency)^2 satisfies
    # 2t = log(y/y0) - 2log((1-y)/(1-y0)).
    y0, y1 = 0.25, 0.64
    elapsed = (math.log(y1 / y0) - 2 * math.log((1 - y1) / (1 - y0))) / 2
    initial = Spin(math.tau / ((n + math.sqrt(y0) * frequency) * 3600), 0, 0, "none")
    budget = TidalSpinBudget(240, 1, "star", 1, 1e-6, frequency, 2)
    spin = budget.evolve(initial, elapsed)
    final_offset = (math.tau / (spin.rotation_period_hours * 3600) - n) / frequency
    assert final_offset == pytest.approx(math.sqrt(y1), rel=0.005)


def test_thermal_tide_does_not_override_parent_driven_spin():
    orbit = Orbit(0.3 * AU_KM, 60, 0, 0, 0, 0, 0)
    air = Atmosphere("N2", 1, 28, 8, 65)
    args = (orbit, 5.972e24, 6371, 1.989e30)
    budget = TidalSpinBudget.for_orbit(*args, target="parent", atmosphere=air, stellar_flux=1366)
    assert budget.evolve(Spin(24, 0, 0, "none"), 1e12).tidal_lock == "parent"


def test_planet_cascade_respects_age_orbit_and_observed_rotation(sol, monkeypatch):
    initial = Spin(24, 0, 0, "none")
    monkeypatch.setattr(generate, "generate_spin", lambda *a, **kw: initial)
    monkeypatch.setattr(generate, "roll_events", lambda *a, **kw: ())
    monkeypatch.setattr(generate, "rayleigh", lambda *args: 0.0)

    def planet(distance, age, known=None):
        return generate_planet(SeededRandom(7), Host.single(sol.primary), distance, "World", body_id="test", age_years=age,
                               planet_type="TE", known=known, with_moons=False)

    young, old, distant = planet(0.1, 1e5), planet(0.1, 5e9), planet(1, 5e9)
    assert 24 < young.spin.rotation_period_hours < old.spin.rotation_period_hours
    assert young.spin.tidal_lock == distant.spin.tidal_lock == "none"
    assert old.spin.tidal_lock == "star"
    assert old.spin.rotation_period_hours == old.orbit.period_days * 24
    assert old.climate.profile_axis == "stellar_angle" and young.climate.profile_axis == "latitude"
    observed = planet(0.1, 5e9, {"rotation_period_hours": 31, "axial_tilt_deg": 20})
    assert observed.spin == Spin(31, 20, 0, "none")


def test_recent_capture_does_not_inherit_the_systems_tidal_age(sol, monkeypatch):
    earth = find_body((sol,), "Earth")
    monkeypatch.setattr(generate, "generate_spin", lambda *a, **kw: Spin(10, 0, 0, "none"))
    spec = MoonPlan(40, "captured", 7e22, "R")

    def moon(formation_myr):
        plan = SatellitePlan((replace(spec, formation_myr=formation_myr),), None, ())
        return realize_moons(SeededRandom(7), earth, Host.single(sol.primary), 5e9, plan, 1.0)[0]

    recent, early = moon(5000), moon(0)
    assert recent.spin.rotation_period_hours == 10 and recent.spin.tidal_lock == "none"
    assert early.spin.tidal_lock == "parent"
    assert early.spin.rotation_period_hours == early.orbit.period_days * 24


def test_late_impact_can_break_synchronism(sol, monkeypatch):
    monkeypatch.setattr(generate, "generate_spin", lambda *a, **kw: Spin(24, 0, 0, "none"))
    monkeypatch.setattr(generate, "rayleigh", lambda *args: 0.0)

    def planet(impact_myr):
        impact = Event("giant_impact", impact_myr, "native", 2e23, "R", "")
        monkeypatch.setattr(generate, "roll_events", lambda *a, **kw: (impact,))
        return generate_planet(SeededRandom(7), Host.single(sol.primary), 0.1, "World", body_id="test", age_years=5e9,
                               planet_type="TE", with_moons=False)

    assert planet(100).spin.tidal_lock == "star"
    late = planet(5000)
    assert late.spin.tidal_lock == "none" and late.spin.axial_tilt_deg > 0
    assert late.spin.rotation_period_hours != pytest.approx(late.orbit.period_days * 24)


def test_impacts_change_spin_magnitude_in_both_directions_and_cannot_exceed_breakup(monkeypatch):
    initial = Spin(24, 0, 0, "none")
    mass, radius = 5.972e24, 6371

    def strike(direction, impact_mass):
        rng = SeededRandom(7)
        draw = iter((1.0, direction, 0.0))
        monkeypatch.setattr(rng, "uniform", lambda *args: next(draw))
        event = Event("giant_impact", 100, "native", impact_mass, "R", "")
        return history.apply_impacts_to_spin(rng, initial, (event,), mass, radius, giant=False)

    assert strike(1, 1e22).rotation_period_hours < 24 < strike(-1, 1e22).rotation_period_hours
    breakup_hours = math.tau * math.sqrt((radius * 1000)**3 / (G * mass)) / 3600
    assert strike(1, 0.3 * mass).rotation_period_hours == pytest.approx(breakup_hours)


def test_young_planet_history_does_not_apply_future_impacts(sol, monkeypatch):
    monkeypatch.setattr(history, "poisson", lambda *args: 1)
    body = generate_planet(SeededRandom(7), Host.single(sol.primary), 0.1, "Young", body_id="test", age_years=1e5,
                           planet_type="TE", with_moons=False)
    assert all(event.time_myr <= 0.1 for event in body.history)
