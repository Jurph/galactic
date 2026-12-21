"""Stars past the main sequence: white dwarfs keep their progenitor's surviving planets; supernova remnants
keep none."""

from dataclasses import replace

import pytest

from galactic import volatiles
from galactic.find import star_by_code
from galactic.galaxy import MILKY_WAY, setting_at
from galactic.generate import engulfment_au, generate_system_around, generate_system_for
from galactic.model import Composition
from galactic.procgen import SeededRandom
from galactic.stars import StarRecord, progenitor_host, real_stars, white_dwarf_star


@pytest.mark.parametrize(("mass", "spectral_class"), [(12.0, "NS"), (30.0, "BH")])
def test_core_collapse_system_has_no_generated_planets(mass, spectral_class):
    record = StarRecord("Remnant", (1, 0, 0), 8200.0, 0.0, 0.0, mass, 1.0, 0.0, 1)
    system = generate_system_for(record)
    assert system.star.spectral_class == spectral_class
    assert system.star.mass_kg < mass * 1.989e30
    assert system.planets == ()


@pytest.mark.parametrize(("mass", "age"), [(0.45, 8.0), (0.57, 0.5)])
def test_catalog_white_dwarf_without_viable_progenitor_keeps_its_catalog_star(mass, age):
    real = next(r for r in real_stars() if r.white_dwarf and not r.known_planets)
    record = replace(real, mass_solar=mass, age_gyr=age)
    system = generate_system_for(record)
    assert system.star == record.star()
    assert system.planets == ()


def test_white_dwarf_planets_clear_engulfment_radius_and_expand():
    host = progenitor_host(2.36)
    age = host.main_sequence_years + 2e9
    star = white_dwarf_star("WD", host, age)
    setting = setting_at(8.2, 0.0, 0.0, MILKY_WAY)
    for seed in range(100):
        system = generate_system_around(seed, "WD", star, age_years=age, galaxy=setting, host=host)
        planets = [p for p in system.planets if not p.belt]
        if planets:
            break
    assert planets
    for p in planets:
        reach = engulfment_au(2.36, p.mass_kg / 5.972e24)
        assert p.heliocentric_distance_au > reach * 2.36 / host.remnant_mass_msun


def test_white_dwarf_cools_and_fades():
    host = progenitor_host(2.0)
    young = white_dwarf_star("WD", host, host.main_sequence_years + 1e8)
    old = white_dwarf_star("WD", host, host.main_sequence_years + 5e9)
    assert young.temperature_k > 2 * old.temperature_k
    assert young.luminosity_solar > 100 * old.luminosity_solar


@pytest.mark.slow
def test_white_dwarf_history_uses_progenitor_flux_then_freezes():
    """The history replays the brighter progenitor, at the narrower orbit it had then."""
    host = progenitor_host(2.0)
    main_sequence_au = host.progenitor_luminosity_solar ** 0.5 * 1.1  # just outside the runaway limit
    assert main_sequence_au > engulfment_au(2.0, 1.0)
    age = host.main_sequence_years + 3e9
    star = white_dwarf_star("WD", host, age)
    planet = volatiles.Planet(
        5.97e24, 6371.0, 5510.0, star.temperature_k, star.luminosity_solar, main_sequence_au * host.orbit_expansion,
        0.0, 23.0, False, age, 0.7, host.remnant_mass_msun,
        Composition(iron=0.32, ice=0.0, water_coverage=0.7, carbon=0.0, organic_haze=0.0, sulfur=0.0,
                    has_methane=False), host=host)
    assert volatiles.flux_w_m2(planet, 1e8) > 1000
    assert volatiles.flux_w_m2(planet, age) < 0.1
    snapshot = volatiles.evolve(SeededRandom(1, "wd"), planet, retains_atmosphere=True)
    assert snapshot.climate.surface_temperature_k < 200


@pytest.mark.slow
def test_white_dwarf_exports_temperature_after_co2_freezes_out():
    system = generate_system_for(star_by_code("GX 794+20-5-17"))
    planet = next(p for p in system.planets if p.name.endswith(" b"))
    assert planet.volatiles.co2.cold_trap > 1e21
    assert dict(planet.atmosphere.gases).get("CO2", 0.0) < 1e-6
    assert planet.climate.surface_temperature_k < 65  # not the 137 K of the pre-condensation atmosphere
    assert planet.climate.ocean_fraction == 0
