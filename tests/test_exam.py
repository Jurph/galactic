"""The Sol exam as a regression gate: from-scratch procgen must keep bracketing the real bodies."""

from dataclasses import replace

import pytest

from galactic.catalog import find_body, load_catalog
from galactic.exam import exam_moon, exam_planet, resembles, run

DRAWS = 60


@pytest.fixture(scope="module")
def sol():
    return next(s for s in load_catalog() if s.name == "Sol System")


@pytest.mark.parametrize("name", ["Venus", "Mars", "Jupiter", "Uranus"])
def test_planet_made_from_star_distance_and_type_brackets_non_albedo_properties(sol, name):
    real = find_body((sol,), name)
    result = exam_planet(real, sol.star, sol.age_years, DRAWS, closed_book=False)
    assert [g.prop for g in result.grades if g.verdict == "miss" and g.prop != "bond_albedo"] == []
    assert any(g.prop == "surface_temp_k" for g in result.grades)
    if name == "Uranus":
        assert next(g for g in result.grades if g.prop == "bond_albedo").real == "0.3"
    assert result.likeness > 0


def test_io_made_from_parent_and_orbit_brackets_the_real_one(sol):
    real = find_body((sol,), "Io")
    parent = find_body((sol,), real.parent)
    result = exam_moon(real, parent, sol.star, sol.age_years, DRAWS, closed_book=False)
    assert all(g.prop != "surface_temp_k" for g in result.grades)
    assert [g.prop for g in result.grades if g.verdict == "miss"] == []


def test_temperature_affects_planet_likeness_but_not_moon_likeness(sol):
    for name, expected in [("Earth", False), ("Luna", True)]:
        body = find_body((sol,), name)
        hotter = replace(body, climate=replace(body.climate, surface_temperature_k=1000))
        assert resembles(body, hotter, closed_book=True) is expected


def test_moon_albedo_grades_use_bond_measurements(sol):
    real = find_body((sol,), "Ganymede")
    parent = find_body((sol,), real.parent)
    grades = exam_moon(real, parent, sol.star, sol.age_years, 2, closed_book=False).grades
    assert [g.real for g in grades if g.prop.endswith("albedo")] == ["0.32"]


def test_exam_skips_triton_without_dropping_neptunes_satellite_grade():
    results = run(draws=2)
    assert all(result.body != "Triton" for result in results)
    assert {result.closed_book for result in results if result.body == "Neptune"
            and any(g.prop == "retrograde_major_moon" for g in result.grades)} == {False, True}
