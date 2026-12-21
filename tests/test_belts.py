"""Contracts for planetesimal belts: Sol's measured belts, the giant-and-gap rule, the surveyed outer belts."""

import statistics
from dataclasses import replace

import pytest

from galactic.belts import (
    GIANT_IMPACT_EJECTA_KG, KUIPER_BELT_LUMINOSITY, SOL_BELTS, BeltSupply, impact_debris, inner_belt, outer_belt,
)
from galactic import bombardment
from galactic.galaxy import MILKY_WAY, setting_at
from galactic.generate import M_EARTH, R_EARTH_KM, belt_bodies, generate_planet, generate_system_around
from galactic.model import Belt, Event
from galactic.procgen import SeededRandom
from galactic.stars import main_sequence_star

JUPITER = (5.2026, "GG")


def test_sols_belts_are_the_unit_of_supply():
    assert BeltSupply.of(SOL_BELTS) == BeltSupply(1.0, 1.0)
    assert BeltSupply.of(SOL_BELTS[1:]) == BeltSupply(0.0, 1.0)


def test_an_inner_belt_needs_a_cold_giant_with_an_empty_resonance_zone():
    belt = inner_belt([(1.0, "TE"), (1.52, "TE"), JUPITER, (9.54, "GG")], 1.0)
    assert (belt.inner_au, belt.outer_au) == (pytest.approx(2.064, abs=1e-3), pytest.approx(3.277, abs=1e-3))
    assert inner_belt([(1.0, "TE"), (2.8, "SE"), JUPITER], 1.0) is None  # a planet formed in the gap instead
    assert inner_belt([(1.0, "TE"), (2.5, "GG")], 1.0) is None  # the giant sits inside the snow line
    assert inner_belt([(1.0, "TE"), (8.0, "IG")], 1.0) is None  # no gas giant
    dim = inner_belt([(2.0, "GG")], 0.1)  # the snow line moves in with the light: 3√0.1 ≈ 0.95 au
    assert dim is not None and dim.inner_au == pytest.approx(2.0 * 4 ** (-2 / 3))


def test_outer_belts_match_the_surveyed_population():
    rng = SeededRandom(5, "belts")
    belts = [outer_belt(rng, 1.0) for _ in range(4000)]
    assert statistics.median((b.inner_au + b.outer_au) / 2 for b in belts) == pytest.approx(73, rel=0.03)
    detected = sum(b.fractional_luminosity > 10 * KUIPER_BELT_LUMINOSITY for b in belts) / len(belts)
    assert detected == pytest.approx(0.17, abs=0.03)  # DEBRIS: 17% of FGK stars show a belt
    dim = [outer_belt(rng, 0.01) for _ in range(2000)]
    assert statistics.median((b.inner_au + b.outer_au) / 2 for b in dim) == pytest.approx(73 * 0.01**0.19, rel=0.04)


def test_recent_giant_impacts_leave_one_ring_per_planet():
    sun = main_sequence_star("Sol", 1.0)
    earth = generate_planet(SeededRandom(5), sun, 1, "Earth", age_years=4.6e9, planet_type="SI",
                            known={"mass_kg": M_EARTH, "radius_km": R_EARTH_KM}, with_moons=False)
    events = tuple(Event("giant_impact", time, "native", mass, "", "") for time, mass in
                   ((100, 1e24), (4590, 2e23), (4595, 2e23)))
    impacted = replace(earth, history=events)
    [(planet, ring)] = impact_debris([impacted], 4600)
    assert planet.name == "Earth" and ring.origin == "impact_debris" and ring.age_myr == 5
    assert ring.mass_kg == pytest.approx(GIANT_IMPACT_EJECTA_KG * 4e23 / 1.4e24)
    assert ring.inner_au < 1 < ring.outer_au
    assert impact_debris([replace(earth, history=events)], 4700) == []
    [debris] = belt_bodies((), [impacted], {}, seed=5, name=sun.name, star=sun, age_years=4.6e9,
                           stellar_density=0.1, supply=BeltSupply())
    assert debris.belt == ring
    assert debris.composition == earth.composition


def test_massive_belt_remains_a_reservoir_not_a_moon_capture_target(monkeypatch):
    poisson = bombardment._poisson

    def reject_runaway_encounters(rng, mean):
        assert mean < 1_000_000, "attempting to allocate a planet-sized encounter history for a belt"
        return poisson(rng, mean)

    monkeypatch.setattr(bombardment, "_poisson", reject_runaway_encounters)
    star = main_sequence_star("Survey", 1.0)
    belt = Belt("outer", 60, 100, 100 * M_EARTH)
    [outer] = belt_bodies((belt,), [], {"outer": "Survey Outer Belt"}, seed=5, name=star.name, star=star,
                          age_years=4.6e9, stellar_density=1, supply=BeltSupply.of((belt,)))
    assert outer.type_code == "KB" and outer.belt == belt
    assert outer.history == () and outer.moons == ()


@pytest.mark.slow
def test_every_system_has_one_outer_belt_and_belts_take_no_planet_letters():
    star = main_sequence_star("Sol", 1.0)
    setting = setting_at(MILKY_WAY.sun_radius_kpc, 0, MILKY_WAY.sun_height_pc)
    for seed in range(16):
        system = generate_system_around(seed, "Survey", star, age_years=4e9, galaxy=setting)
        assert [b.name for b in system.planets if b.type_code == "KB"] == ["Survey Outer Belt"]
        worlds = [b.name for b in system.planets if b.belt is None and b.type_code != "DW"]
        assert worlds == [f"Survey {chr(ord('b') + i)}" for i in range(len(worlds))]
        assert list(system.planets) == sorted(system.planets, key=lambda b: b.heliocentric_distance_au)
