"""The Sol exam as a regression gate: from-scratch procgen must keep bracketing the real bodies."""

import pytest

from galactic.catalog import find_body, load_catalog
from galactic.exam import exam_moon, exam_planet

DRAWS = 60


@pytest.fixture(scope="module")
def sol():
    return next(s for s in load_catalog() if s.name == "Sol System")


@pytest.mark.parametrize("name", ["Venus", "Mars", "Jupiter", "Uranus"])
def test_planet_made_from_star_distance_and_type_brackets_the_real_one(sol, name):
    real = find_body((sol,), name)
    result = exam_planet(real, sol.star, sol.age_years, DRAWS, closed_book=False)
    assert [g.prop for g in result.grades if g.verdict == "miss"] == []
    assert result.likeness > 0


@pytest.mark.parametrize("name", ["Io", "Triton"])
def test_moon_made_from_parent_and_orbit_brackets_the_real_one(sol, name):
    real = find_body((sol,), name)
    parent = find_body((sol,), real.parent)
    result = exam_moon(real, parent, sol.star, sol.age_years, DRAWS, closed_book=False)
    assert [g.prop for g in result.grades if g.verdict == "miss"] == []
