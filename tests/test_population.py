import math

import pytest

from galactic.galaxy import MILKY_WAY, setting_at
from galactic.generate import M_EARTH, PLANET_LETTERS, R_EARTH_KM, generate_planet, generate_system_around
from galactic.population import (
    cold_m_dwarfs, draw, epos_first_period, inner_planet_count, kepler_eccentricity, rv_eccentricity, temperate_survey,
)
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
                           known={'mass_kg': 0.08 * M_EARTH, 'radius_km': 0.4 * R_EARTH_KM, 'eccentricity': 0.927},
                           with_moons=False)
    assert (body.mass_kg, body.radius_km) == (0.08 * M_EARTH, 0.4 * R_EARTH_KM)
    assert 'mass_kg' not in body.estimated
    assert 'radius_km' not in body.estimated
    assert body.orbit.eccentricity == 0.927 and 'eccentricity' not in body.estimated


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
    empty = cold_only = broad_tail = False
    for seed in range(64):
        bodies = [p for p in generate_system_around(seed, 'Survey', star, age_years=1e9, galaxy=setting).planets
                  if p.belt is None]
        empty |= not bodies
        cold = [p for p in bodies if p.heliocentric_distance_au >= 2.0]
        cold_only |= bool(cold) and len(cold) == len(bodies)
        broad_tail |= any(p.orbit.eccentricity > 0.3 for p in cold)
        for p in bodies:
            assert p.orbit.semi_major_axis_km * (1 - p.orbit.eccentricity) > star.radius_km + p.radius_km
            if p.heliocentric_distance_au >= 2.0:
                assert p.type_code == 'GG'
                assert 30 <= p.mass_kg / M_EARTH <= 6000
                assert p.heliocentric_distance_au < 32
            elif p.orbit.period_days >= 400:
                assert p.type_code in {"TE", "SE"}
                assert 0.5 <= p.radius_km / R_EARTH_KM < 1.5
            else:
                assert 0.78 <= p.orbit.period_days
        assert list(bodies) == sorted(bodies, key=lambda p: p.heliocentric_distance_au)
        if empty and cold_only and broad_tail:
            break
    assert empty and cold_only and broad_tail


@pytest.mark.parametrize(("mass_solar", "min_radius", "lower_flux", "upper_flux", "rate"), [
    (0.4, 1.0, 0.20, 0.95, 0.16),
    (1.0, 0.5, 0.33, 1.14, 0.38),
])
def test_temperate_population_rate_and_orbit_clearance(mass_solar, min_radius, lower_flux, upper_flux, rate):
    star = main_sequence_star("Survey", mass_solar)
    survey = temperate_survey(star.temperature_k)
    assert survey is not None
    setting = setting_at(MILKY_WAY.sun_radius_kpc, 0, MILKY_WAY.sun_height_pc)
    total = 0
    lone_beyond_grid = False
    multiple = False
    for seed in range(240):
        system = generate_system_around(seed, "Survey", star, age_years=1e9, galaxy=setting)
        bodies = [p for p in system.planets if p.belt is None]
        assert [p.name for p in bodies] == [f"Survey {letter}" for letter in PLANET_LETTERS[:len(bodies)]]
        temperate = [p for p in bodies if min_radius <= p.radius_km / R_EARTH_KM < 1.5
                     and survey.outer_flux <= star.luminosity_solar / p.heliocentric_distance_au**2 <= survey.inner_flux]
        total += len(temperate)
        multiple |= len(temperate) > 1
        lone_beyond_grid |= (len(bodies) == len(temperate) == 1 and bodies[0].orbit.period_days > 400)
        for p in temperate:
            assert p.type_code in {"TE", "SE"}
            assert lower_flux < p.illumination.insolation_earth < upper_flux
            a = p.heliocentric_distance_au
            for q in bodies:
                if q is p:
                    continue
                b = q.heliocentric_distance_au
                hill = (a + b) / 2 * ((p.mass_kg + q.mass_kg) / (3 * star.mass_kg)) ** (1 / 3)
                assert abs(a - b) >= 10 * hill
    assert total / 240 == pytest.approx(rate, abs=0.09)
    assert multiple
    if mass_solar == 1.0:
        assert lone_beyond_grid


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
        bodies = [p for p in generate_system_around(seed, "HARPS", star, age_years=1e9, galaxy=setting).planets
                  if p.belt is None]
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


@pytest.mark.parametrize(("radius", "mean"), [(0.8, 0.050), (1.3, 0.040), (2.5, 0.068),
                                               (5.0, 0.144), (10.0, 0.181)])
def test_kepler_eccentricity_changes_with_size(radius: float, mean: float):
    rng = SeededRandom(76, "Kepler")
    samples = [kepler_eccentricity(rng, radius, 10, 1) for _ in range(4000)]
    assert sum(samples) / len(samples) == pytest.approx(mean, abs=0.01)


def test_tightly_conditioned_kepler_draw_has_no_cap_pileup():
    rng = SeededRandom(76, "Tight")
    samples = [kepler_eccentricity(rng, 0.8, 10, 0.002) for _ in range(2000)]
    assert all(0 <= e < 0.002 for e in samples)
    assert sum(samples) / len(samples) == pytest.approx(0.00159, abs=0.00005)


@pytest.mark.parametrize(("cap", "threshold", "fraction"), [(1.0, 0.6, 0.070), (0.45, 0.2, 0.31)])
def test_rv_mixture_tail_is_conditioned_on_the_impact_limit(cap: float, threshold: float, fraction: float):
    rng = SeededRandom(76, "RV")
    samples = [rv_eccentricity(rng, cap) for _ in range(10_000)]
    assert all(0 <= e < cap for e in samples)
    assert sum(e > threshold for e in samples) / len(samples) == pytest.approx(fraction, abs=0.015)


@pytest.mark.parametrize(("host_mass", "distance_au"), [(0.4, 0.04), (1.0, 1.0)])
def test_uncovered_inner_orbits_keep_the_previous_draw(host_mass: float, distance_au: float):
    star = main_sequence_star("Uncovered", host_mass)

    def planet(system_eccentricity: bool):
        return generate_planet(SeededRandom(17, "Uncovered b"), star, distance_au, "Uncovered b",
                               age_years=1e9, with_moons=False, system_eccentricity=system_eccentricity)

    assert planet(True) == planet(False)


def test_epos_first_period_uses_probability_per_log_period():
    rng = SeededRandom(3, "EPOS")
    periods = [epos_first_period(rng, 2, 400) for _ in range(8000)]
    assert all(2 <= period < 400 for period in periods)
    below_break = sum(period < 12 for period in periods) / len(periods)
    assert below_break == pytest.approx(0.357, abs=0.02)


@pytest.mark.parametrize(("first", "last"), [(2.0, 8.0), (24.0, 100.0)])
def test_epos_first_period_can_be_restricted_to_one_side_of_the_break(first, last):
    rng = SeededRandom(3, "Restricted EPOS")
    assert all(first <= epos_first_period(rng, first, last) < last for _ in range(128))
