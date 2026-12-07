import math

import pytest

from galactic.generate import M_EARTH, R_EARTH_KM, generate_planet
from galactic.population import draw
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
