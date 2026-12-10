"""The Sol exam as a regression gate: from-scratch procgen must keep bracketing the real bodies."""

from dataclasses import replace

import pytest

import galactic.exam as exam
from galactic.catalog import find_body, load_catalog
from galactic.exam import exam_moon, exam_planet, resembles, run
from galactic.stellar import Host

DRAWS = 60


@pytest.fixture(scope="module")
def sol():
    return next(s for s in load_catalog() if s.name == "Sol System")


@pytest.mark.parametrize("name", ["Venus", "Mars", "Jupiter", "Uranus"])
def test_planet_made_from_star_distance_and_type_brackets_core_properties(sol, name):
    real = find_body((sol,), name)
    result = exam_planet(real, Host.single(sol.primary), sol.age_years, DRAWS, closed_book=False)
    diagnostics = {"bond_albedo", "intrinsic_heat_flux_w_m2", "median_moon_period_ratio", "median_moon_gap_hill"}
    if name == "Venus":
        diagnostics.update(("rotation_h", "axial_tilt_deg"))  # An axial thermal tide cannot model Venus's tilt.
    assert [g.prop for g in result.grades if g.verdict == "miss" and g.prop not in diagnostics] == []
    assert any(g.prop == "surface_temp_k" for g in result.grades)
    if name == "Uranus":
        assert next(g for g in result.grades if g.prop == "bond_albedo").real == "0.3"
    assert result.likeness > 0


@pytest.mark.parametrize(("planet", "period_ratio", "gap_hill"), [
    ("Jupiter", 2.02, 15.5),
    ("Uranus", 1.71, 16.9),
])
def test_moon_spacing_benchmarks_use_the_major_moon_chain(sol, planet, period_ratio, gap_hill):
    body = find_body((sol,), planet)
    result = exam_planet(body, Host.single(sol.primary), sol.age_years, DRAWS, closed_book=False)
    observed = {g.prop: float(g.real) for g in result.grades if g.prop.startswith("median_moon_")}
    assert observed == pytest.approx({
        "median_moon_period_ratio": period_ratio, "median_moon_gap_hill": gap_hill,
    }, abs=0.02)


def test_moonless_draws_do_not_get_a_zero_spacing_grade(sol, monkeypatch):
    jupiter = find_body((sol,), "Jupiter")
    monkeypatch.setattr(exam, "generate_planet", lambda *args, **kwargs: replace(jupiter, moons=()))
    result = exam_planet(jupiter, Host.single(sol.primary), sol.age_years, 1, closed_book=False)
    assert not any(g.prop.startswith("median_moon_") for g in result.grades)
    assert next(g for g in result.grades if g.prop == "major_moons").generated == "0 – 0"


def test_io_made_from_parent_and_orbit_brackets_the_real_one(sol):
    real = find_body((sol,), "Io")
    parent = find_body((sol,), real.parent)
    result = exam_moon(real, parent, Host.single(sol.primary), sol.age_years, DRAWS, closed_book=False)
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
    grades = exam_moon(real, parent, Host.single(sol.primary), sol.age_years, 2, closed_book=False).grades
    assert [g.real for g in grades if g.prop.endswith("albedo")] == ["0.32"]


def test_exam_skips_triton_without_dropping_neptunes_satellite_grade():
    results = run(draws=2)
    assert all(result.body != "Triton" for result in results)
    assert {result.closed_book for result in results if result.body == "Neptune"
            and any(g.prop == "retrograde_major_moon" for g in result.grades)} == {False, True}


def test_heat_grade_uses_intrinsic_not_total_emitted_flux(sol, monkeypatch):
    jupiter = find_body((sol,), "Jupiter")
    giant = replace(jupiter.giant, internal_temperature_k=100, effective_temperature_k=150)
    monkeypatch.setattr(exam, "generate_planet", lambda *args, **kwargs: replace(jupiter, giant=giant))
    open_book = exam_planet(jupiter, Host.single(sol.primary), sol.age_years, 2, closed_book=False)
    heat = next(g for g in open_book.grades if g.prop == "intrinsic_heat_flux_w_m2")
    assert heat.generated == "5.67 – 5.67"
    assert float(heat.real) == pytest.approx(7.485, abs=.01)
    closed_book = exam_planet(jupiter, Host.single(sol.primary), sol.age_years, 2, closed_book=True)
    assert all(g.prop != heat.prop for g in closed_book.grades)
