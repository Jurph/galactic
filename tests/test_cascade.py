"""Contracts for the generation cascade: physics in, the world's whole character out."""

import math
from dataclasses import replace

import pytest

from galactic.catalog import find_body, load_catalog
from galactic.climate import (
    _SEASONS, daily_insolation, temperature_profiles, water_boiling_point_k,
)
from galactic.generate import generate_system
from galactic.orbits import AU_KM, star_angular_diameter_deg, terminator_width_deg


@pytest.fixture(scope="module")
def catalog():
    return load_catalog()


def test_sol_has_measured_orbits_and_its_dwarf_planets(catalog):
    sol = next(s for s in catalog if s.name == "Sol System")
    names = [p.name for p in sol.planets if p.belt is None]
    assert names.index("Ceres") == names.index("Mars") + 1 and names[-1] == "Pluto"  # in orbital order
    belts = {p.name: (p.type_code, p.belt.inner_au, p.belt.outer_au) for p in sol.planets if p.belt}
    assert belts == {"Asteroid Belt": ("AB", pytest.approx(2.064, abs=1e-3), pytest.approx(3.277, abs=1e-3)),
                     "Kuiper Belt": ("KB", 30.0, 50.0)}
    pluto = find_body(catalog, "Pluto")
    assert pluto.type_code == "DW" and [m.name for m in pluto.moons] == ["Charon"]
    assert pluto.orbit.eccentricity == pytest.approx(0.249, abs=1e-3) and pluto.orbit.inclination_deg > 17
    assert pluto.climate.surface_temperature_k == pytest.approx(40, abs=8)
    mercury = find_body(catalog, "Mercury")
    assert not {"eccentricity", "inclination_deg", "longitude_at_epoch_deg"} & set(mercury.estimated)
    assert mercury.spin.spin_orbit_ratio == 1.5 and mercury.spin.tidal_lock == "none"
    assert mercury.climate.profile_axis == "latitude"


def test_earth_has_temperate_oceans_polar_ice_and_life(catalog):
    earth = find_body(catalog, "Earth")
    assert earth.climate.surface_temperature_k == pytest.approx(288, abs=3)
    assert earth.climate.water_phase == "liquid+ice"
    assert 0.5 < earth.climate.ocean_fraction <= 0.71
    assert 0.05 < earth.climate.ice_cover_fraction < 0.2
    assert earth.surface.biosphere
    assert earth.sky.cloud_type == "water"


def test_venus_greenhouse_boils_off_water_under_sulfuric_overcast(catalog):
    venus = find_body(catalog, "Venus")
    assert venus.climate.surface_temperature_k == pytest.approx(735, abs=30)
    assert venus.climate.ocean_fraction == 0
    assert (venus.sky.cloud_type, venus.sky.cloud_coverage) == ("sulfuric_acid", 1.0)
    assert venus.surface.crater_density < 0.05  # 92 bar erases craters


def test_mars_is_below_water_triple_point_with_seasonal_co2_caps(catalog):
    mars = find_body(catalog, "Mars")
    assert mars.climate.water_boiling_point_k is None
    assert 0.05 < mars.climate.co2_frost_fraction < 0.35
    assert mars.surface.oxidizing and "hematite" in mars.surface.materials


def test_moon_locked_to_parent_rotates_once_per_orbit_around_the_parent(catalog):
    luna = find_body(catalog, "Luna")
    assert luna.spin.tidal_lock == "parent"
    assert luna.spin.rotation_period_hours == pytest.approx(luna.orbit.period_days * 24, rel=0.01)
    assert luna.illumination.planetshine_ratio > 0


def test_io_volcanism_follows_from_its_orbit(catalog):
    io, callisto = find_body(catalog, "Io"), find_body(catalog, "Callisto")
    assert io.surface.tidal_heating_io == pytest.approx(1.0, rel=0.05)
    assert max(io.surface.materials, key=io.surface.materials.get) == "sulfur"
    assert io.surface.crater_density < 0.05
    assert callisto.surface.tidal_heating_io < 0.01
    assert callisto.surface.crater_density > 0.5


def test_titan_is_a_cold_tholin_world_under_organic_haze(catalog):
    titan = find_body(catalog, "Titan")
    assert titan.climate.surface_temperature_k == pytest.approx(94, abs=8)
    assert (titan.sky.cloud_type, titan.sky.cloud_coverage) == ("organic_haze", 1.0)
    assert "tholins" in titan.surface.materials


def test_giants_follow_sudarsky_classes_and_cold_methane_turns_blue(catalog):
    jupiter, saturn, neptune = (find_body(catalog, n) for n in ("Jupiter", "Saturn", "Neptune"))
    assert jupiter.giant.sudarsky_class == "I" and jupiter.surface is None
    assert neptune.giant.methane_absorption > 0.8 > saturn.giant.methane_absorption


def test_water_boils_at_373_k_at_one_atmosphere_and_not_at_all_below_the_triple_point():
    assert water_boiling_point_k(1.01325) == pytest.approx(373.15, abs=0.1)
    assert water_boiling_point_k(0.005) is None


@pytest.mark.parametrize("tilt", [0.0, 23.4, 97.8])
@pytest.mark.parametrize("redistribution", [0.0, 0.5])
def test_rotator_profile_conserves_emitted_power(tilt, redistribution):
    """Moving heat around cannot change total emission: the area-and-season mean of T⁴ is Ts⁴."""
    angles, _, _, weights = temperature_profiles(250.0, redistribution, False, tilt, 0.5)
    obliquity = min(tilt, 180 - tilt)
    total = 0.0
    for k in range(_SEASONS):
        dec = math.degrees(math.asin(math.sin(math.radians(obliquity)) * math.sin(2 * math.pi * k / _SEASONS)))
        total += sum(w * (250.0 * 4**0.25) ** 4 * ((1 - redistribution) * daily_insolation(a, dec) + redistribution / 4)
                     for a, w in zip(angles, weights)) / sum(weights)
    assert (total / _SEASONS) ** 0.25 == pytest.approx(250.0, rel=0.02)


def test_systems_are_deterministic_per_seed_and_differ_across_seeds():
    assert generate_system(7, "Det") == generate_system(7, "Det")
    assert generate_system(7, "Det") != generate_system(8, "Det")


def test_catalog_values_are_kept_and_only_gaps_are_estimated(catalog):
    earth = find_body(catalog, "Earth")
    assert earth.mass_kg == pytest.approx(5.972e24)
    assert "mass_kg" not in earth.estimated and "pole_longitude_deg" in earth.estimated
    assert earth.source == "catalog"


def test_nearby_stellar_disc_uses_the_tangent_to_the_sphere(catalog):
    sun = next(s.primary for s in catalog if s.name == "Sol System")
    assert star_angular_diameter_deg(sun, 2 * sun.radius_km / AU_KM) == pytest.approx(60)


def test_twilight_depends_on_horizon_dip_not_planar_approximation(catalog):
    airless = find_body(catalog, "Luna").atmosphere
    air = find_body(catalog, "Earth").atmosphere
    thick = replace(air, surface_pressure_bar=100, scale_height_km=100)
    # At the pressure cap, the scattering layer is 600 km up over a 600 km radius.
    assert terminator_width_deg(2, thick, 600) == pytest.approx(61)
    assert terminator_width_deg(2, airless, 600) == pytest.approx(1)
