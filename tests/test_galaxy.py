"""Contracts for galactic settings and ring resonance gaps."""

import math
from dataclasses import replace

from galactic.catalog import find_body, load_catalog
from galactic.galaxy import MILKY_WAY, arm_proximity, gas_portrait, setting_at
from galactic.history import with_resonance_gaps


import pytest


@pytest.mark.slow
def test_sol_sky_is_the_reference_and_position_changes_it():
    sol = next(s for s in load_catalog() if s.name == "Sol System")
    assert sol.galaxy.stellar_density == pytest.approx(1.0)
    assert sol.galaxy.starfield_density == pytest.approx(1.0)
    assert sol.galaxy.gas_density == pytest.approx(1.0)
    inner = setting_at(4.46, -18, 20.0)  # Norma's fitted kink
    halo = setting_at(8.3, 0.0, 1500.0)
    assert inner.stellar_density > 3 and inner.nebula_strength > sol.galaxy.nebula_strength
    assert halo.starfield_density < 0.3 and halo.nebula_strength < 0.01


def test_spiral_fits_use_clockwise_beta_and_stop_at_the_published_end():
    local = next(arm for arm in MILKY_WAY.spiral_arms if arm.name == "Local")
    spec = replace(MILKY_WAY, spiral_arms=(local,))
    assert arm_proximity(8.26, -9, spec) == pytest.approx(1.0)
    assert arm_proximity(8.26, 9, spec) < 0.25
    beyond = 8.26 * math.exp(-math.radians(60 - 9) * math.tan(math.radians(11.4)))
    assert arm_proximity(beyond, -60, spec) == 0


def test_gas_disks_have_holes_and_different_radial_peaks():
    for disk, solar, peak in zip(MILKY_WAY.gas_disks, (10, 2), (5.29, 4.24)):
        assert disk.surface_density(0) == 0
        assert disk.surface_density(8.33) == pytest.approx(solar, rel=0.005)
        assert disk.surface_density(peak) > max(disk.surface_density(peak - .5), disk.surface_density(peak + .5))


def test_gas_portrait_samples_the_same_profile_as_the_local_model():
    spec = MILKY_WAY
    size = 128
    pixels, _ = gas_portrait(spec, size)
    width = 2 * spec.disk_edge_kpc / size
    # Two texels mirrored in y: one near the Local arm, one in the interarm background.
    i, j = 80, 61
    other_j = size - j - 1
    def gas(row):
        x, y = ((k + 0.5) * width - spec.disk_edge_kpc for k in (i, row))
        return setting_at(math.hypot(x, y), math.degrees(math.atan2(y, x)), 0).gas_density

    assert pixels[j * size + i] > pixels[other_j * size + i]
    assert pixels[j * size + i] / pixels[other_j * size + i] == pytest.approx(gas(j) / gas(other_j), rel=.03)

@pytest.mark.slow
def test_a_mimas_like_moon_opens_the_cassini_division():
    saturn = find_body(load_catalog(), "Saturn")
    bare = replace(saturn.rings, gaps=())
    mimas = (185_539 / 58_232, 3.75e19)  # semi-major axis in Saturn radii, mass
    rings = with_resonance_gaps(bare, [mimas], saturn.mass_kg)
    radius, width, depth = rings.gaps[0]
    assert radius == pytest.approx(1.99, abs=0.06) and depth == 1.0
    assert width == pytest.approx(0.08, rel=0.3)
