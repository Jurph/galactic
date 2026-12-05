"""Contracts for galactic settings and ring resonance gaps."""

from dataclasses import replace

import pytest

from galactic.catalog import find_body, load_catalog
from galactic.galaxy import setting_at
from galactic.history import with_resonance_gaps


def test_sol_sky_is_the_reference_and_position_changes_it():
    sol = next(s for s in load_catalog() if s.name == "Sol System")
    assert sol.galaxy.stellar_density == pytest.approx(1.0)
    assert sol.galaxy.starfield_density == pytest.approx(1.0)
    inner = setting_at(4.0, 30.0, 20.0)
    halo = setting_at(8.3, 0.0, 1500.0)
    assert inner.stellar_density > 3 and inner.nebula_strength > sol.galaxy.nebula_strength
    assert halo.starfield_density < 0.3 and halo.nebula_strength < 0.01


def test_a_mimas_like_moon_opens_the_cassini_division():
    saturn = find_body(load_catalog(), "Saturn")
    bare = replace(saturn.rings, gaps=())
    mimas = (185_539 / 58_232, 3.75e19)  # semi-major axis in Saturn radii, mass
    rings = with_resonance_gaps(bare, [mimas], saturn.mass_kg)
    radius, width, depth = rings.gaps[0]
    assert radius == pytest.approx(1.99, abs=0.06) and depth == 1.0
    assert width == pytest.approx(0.08, rel=0.3)
