import math

import pytest

from galactic.galaxy import MILKY_WAY, setting_at
from galactic.generate import M_EARTH, R_EARTH_KM, generate_planet, generate_system_around
from galactic.population import cold_m_dwarfs, draw, inner_planet_count
from galactic.procgen import SeededRandom
from galactic.stars import main_sequence_star


@pytest.mark.parametrize(('temperature', 'first', 'last', 'max_radius'), [
    (3899, 0.5, 256.0, 4.0),
    (3900, 0.78, 400.0, 16.0),
    (5300, 0.78, 400.0, 16.0),
    (6000, 0.78, 400.0, 16.0),
])
def test_survey_period_domain(temperature, first, last, max_radius):
    def planet(period):
        return draw(SeededRandom(0, 'planet'), temperature_k=temperature, period_days=period,
                    insolation_earth=100.0)

    assert planet(math.nextafter(first, 0.0)) is None
    assert planet(last) is None
    for period in (first, 8.0, math.nextafter(last, 0.0)):
        sample = planet(period)
        assert sample is not None
        assert 0.5 <= sample.radius_earth <= max_radius
        if sample.radius_earth >= 8.0:
            assert sample.type_code == 'GG'
            assert 95.0 < sample.mass_earth <= 3178.3
        elif sample.radius_earth < 1.86:
            assert sample.type_code == ('TE' if sample.mass_earth < 2.0 else 'SE')
        else:
            assert sample.type_code == 'IG'


def test_catalog_measurements_win_inside_survey_domain():
    star = main_sequence_star('Sol', 1.0)
    body = generate_planet(SeededRandom(0, 'catalog'), star, 0.1, 'Catalog b', age_years=1e9,
                           known={'mass_kg': 0.08 * M_EARTH, 'radius_km': 0.4 * R_EARTH_KM},
                           with_moons=False)
    assert (body.mass_kg, body.radius_km) == (0.08 * M_EARTH, 0.4 * R_EARTH_KM)
    assert 'mass_kg' not in body.estimated
    assert 'radius_km' not in body.estimated


def test_incidence_and_positive_multiplicity_decline_for_hot_hosts():
    for temperature, incidence, mean in ((4000, 0.73, 2.81), (7000, 0.30, 2.23)):
        rng = SeededRandom(3, 'incidence')
        counts = [inner_planet_count(rng, temperature) for _ in range(4096)]
        assert all(count is not None and 0 <= count <= 10 for count in counts)
        hosts = [count for count in counts if count]
        assert len(hosts) / len(counts) == pytest.approx(incidence, abs=0.03)
        assert sum(hosts) / len(hosts) == pytest.approx(mean, abs=0.12)
    for temperature in (2999, 7501):
        assert inner_planet_count(SeededRandom(3), temperature) is None


def test_cold_giants_can_exist_without_an_inner_system():
    star = main_sequence_star('Sol', 1.0)
    setting = setting_at(MILKY_WAY.sun_radius_kpc, 0, MILKY_WAY.sun_height_pc)
    empty = cold_only = False
    for seed in range(64):
        bodies = generate_system_around(seed, 'Survey', star, age_years=1e9, galaxy=setting).planets
        empty |= not bodies
        cold = [p for p in bodies if p.heliocentric_distance_au >= 2.0]
        cold_only |= bool(cold) and len(cold) == len(bodies)
        for p in bodies:
            if p.heliocentric_distance_au >= 2.0:
                assert p.type_code == 'GG'
                assert 30 <= p.mass_kg / M_EARTH <= 6000
                assert p.heliocentric_distance_au < 32
            else:
                assert 0.78 <= p.orbit.period_days < 400
        assert list(bodies) == sorted(bodies, key=lambda p: p.heliocentric_distance_au)
        if empty and cold_only:
            break
    assert empty and cold_only


@pytest.mark.parametrize(("host_mass", "expected"), [(0.35, (0.089, 0, 0)), (0.45, (0.118, 0.012, 0.06))])
def test_harps_rates_only_cover_periods_beyond_the_inner_grid(host_mass, expected):
    rng = SeededRandom(87, "HARPS")
    samples = 12_000
    counts = [0, 0, 0]
    for _ in range(samples):
        worlds = cold_m_dwarfs(rng, host_mass, 256, 500)
        assert worlds == sorted(worlds)
        for distance, mass in worlds:
            period = 500 * distance**1.5
            assert 256 <= period < 10_000
            assert 3.2 <= mass < 3162
            if period >= 1000:
                assert mass >= 100
                counts[2] += 1
            else:
                counts[int(mass >= 100)] += 1
    for count, target in zip(counts, expected):
        if target:
            assert count / samples == pytest.approx(target, abs=0.008)
        else:
            assert count == 0
    assert cold_m_dwarfs(rng, 0.09, 256, 500) == []
    assert cold_m_dwarfs(rng, 0.76, 256, 500) == []
    assert cold_m_dwarfs(rng, host_mass, 10_000, 500) == []


def test_a_cold_m_dwarf_planet_is_realized_outside_the_inner_system():
    star = main_sequence_star("M dwarf", 0.40)
    setting = setting_at(MILKY_WAY.sun_radius_kpc, 0, MILKY_WAY.sun_height_pc)
    for seed in range(64):
        bodies = generate_system_around(seed, "HARPS", star, age_years=1e9, galaxy=setting).planets
        periods = [p.orbit.period_days for p in bodies]
        assert periods == sorted(periods)
        for p in bodies:
            if p.orbit.period_days >= 256:
                assert p.orbit.period_days < 10_000
                assert p.type_code in {"IG", "GG"}
                assert 3.2 <= p.mass_kg / M_EARTH < 3162
                assert p.radius_km > 0 and p.source == "procgen"
                return
    pytest.fail("No cold planet generated around the M dwarf")
