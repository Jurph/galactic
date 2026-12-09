"""Contracts for the bombardment: Sol-calibrated basin sizes, resets, fills, galactic dependence."""

import math
import statistics
from dataclasses import replace

import pytest

from galactic.bombardment import Target, is_global_reset, max_basin_km, sample_impacts
from galactic.catalog import find_body, load_catalog
from galactic.procgen import SeededRandom

G = 6.674e-11
MOON = Target(7.342e22, 1737.4, 3344.0, 29.78, 1.0, 4.5e9, 1.0, parent_escape_km_s=1.44)


@pytest.fixture(scope="module")
def sol():
    return next(s for s in load_catalog() if s.name == "Sol System")


def _largest_surviving(target: Target, seed: int) -> float:
    impacts = sample_impacts(SeededRandom(seed, "test"), target)
    resets = [i.time_myr for i in impacts if is_global_reset(i, target)]
    start = max(resets, default=0.0)
    return max((i.crater_km for i in impacts if i.time_myr >= start and not is_global_reset(i, target)), default=0.0)


def test_the_moons_largest_basin_matches_south_pole_aitken():
    fractions = [_largest_surviving(MOON, seed) / (2 * MOON.radius_km) for seed in range(200)]
    assert 0.45 < statistics.median(fractions) < 1.0  # SPA: 2500 km on a 3475 km Moon (0.72)
    assert max(fractions) * 2 * MOON.radius_km < max_basin_km(MOON.radius_km)  # nothing survives past a hemisphere


def test_small_bodies_shatter_before_they_crater_past_their_size():
    phobos = Target(1.07e16, 11.1, 1876.0, 24.1, 1.52, 4.5e9, 1.0,
                    parent_escape_km_s=math.sqrt(2 * G * 6.42e23 / 9.376e6) / 1000)
    fractions = [_largest_surviving(phobos, seed) / (2 * phobos.radius_km) for seed in range(100)]
    # Stickney is 0.4 of Phobos; strength and shattering stop craters near the body's own size,
    # far short of the hemisphere arc (1.57 diameters) that caps large bodies.
    assert max(fractions) < 1.1 and statistics.median(fractions) < 0.8


def test_dense_star_fields_add_late_comets_not_early_basins():
    def late_comets(density: float) -> int:
        dense = Target(MOON.mass_kg, MOON.radius_km, MOON.density_kg_m3, 29.78, 1.0, 4.5e9, density, 1.44)
        return sum(i.source == "comet" for seed in range(100) for i in sample_impacts(SeededRandom(seed, "c"), dense))
    assert late_comets(10.0) > 3 * max(1, late_comets(1.0))


def test_late_local_and_comet_impacts_follow_the_systems_belts():
    def late(source: str, **supply: float) -> int:
        target = replace(MOON, **supply)
        return sum(i.source == source for seed in range(100) for i in sample_impacts(SeededRandom(seed, "b"), target))
    assert late("reservoir", local_supply=0.0) == 0 and late("comet", comet_supply=0.0) == 0
    assert late("reservoir") > 0 and late("comet", comet_supply=30.0) > 3 * max(1, late("comet"))


def test_sol_records_follow_resurfacing_and_resets(sol):
    earth, luna, ganymede, triton = (find_body((sol,), n) for n in ("Earth", "Luna", "Ganymede", "Triton"))
    assert earth.surface.last_global_reset_myr is not None  # Theia
    assert all(b.age_myr < earth.surface.last_global_reset_myr for b in earth.surface.basins)
    assert luna.surface.basins and luna.surface.crater_density > 0.7
    assert all(b.relaxed for b in ganymede.surface.basins if b.age_myr > 4000)  # warm early ice: palimpsests
    assert triton.surface.last_global_reset_myr <= 100 and not any(b.diameter_km > 500 for b in triton.surface.basins)


def test_basins_fill_with_what_the_body_has(sol):
    luna, europa = find_body((sol,), "Luna"), find_body((sol,), "Europa")
    assert {b.fill for b in luna.surface.basins} <= {"magma", "none"}
    assert {b.fill for b in europa.surface.basins} <= {"ice"}
