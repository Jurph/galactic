import math

import pytest

from galactic.belts import BeltSupply
from galactic.find import star_by_code
from galactic.galaxy import MILKY_WAY, setting_at
from galactic.generate import (
    M_EARTH, _Slot, _build_planets, _plan_orbits, _resolve_cold_encounters, belt_bodies,
)
from galactic.stars import main_sequence_star


def assert_clear(planets: list[tuple[float, float, float | None]], star_mass: float) -> None:
    for inner, outer in zip(planets, planets[1:]):
        a, m, e = inner
        b, n, f = outer
        assert e is not None and f is not None
        hill = (a + b) / 2 * ((m + n) / (3 * star_mass)) ** (1 / 3)
        assert b - a >= 2 * math.sqrt(3) * hill
        assert a * (1 + e) <= b * (1 - f)


@pytest.mark.parametrize('kind', ['planetary_scatter', 'planetary_ejection', 'planetary_merger'])
def test_encounter_outcomes_keep_clear_orbits_and_account_for_mass(kind: str):
    star = main_sequence_star('Encounter', 1)
    starting = [(8.0, 250 * M_EARTH), (8.1, 20 * M_EARTH)]
    slots = [_Slot(i, a, None, mass, True) for i, (a, mass) in enumerate(starting)]
    for seed in range(128):
        result = _resolve_cold_encounters(seed, star.name, star, 0, slots, 3)
        if result[0].encounters[-1].kind == kind:
            break
    else:
        pytest.fail(f'{kind} was never realized')

    binding_energy = sum(mass / a for a, mass in starting)
    if kind == 'planetary_scatter':
        assert len(result) == 2
        assert [p.mass_prior_kg for p in result] == [mass for _, mass in starting]
        assert result[0].distance_au < starting[0][0] < starting[1][0] < result[1].distance_au
        orbits = [(p.distance_au, p.mass_prior_kg, p.eccentricity) for p in result if p.mass_prior_kg is not None]
        assert sum(mass / a for a, mass, _ in orbits) == pytest.approx(binding_energy)
        assert_clear(orbits, star.mass_kg)
    elif kind == 'planetary_ejection':
        [survivor] = result
        assert survivor.mass_prior_kg == starting[0][1]
        assert survivor.encounters[-1].mass_kg == starting[1][1]
        assert survivor.mass_prior_kg / survivor.distance_au == pytest.approx(binding_energy)
    else:
        [survivor] = result
        assert survivor.mass_prior_kg is not None
        [event] = survivor.encounters
        assert event.disk_mass_kg > 0 and event.ejecta_mass_kg > 0
        assert survivor.mass_prior_kg + event.disk_mass_kg + event.ejecta_mass_kg == pytest.approx(
            sum(mass for _, mass in starting))
        age = (event.time_myr + 1) * 1e6
        galaxy = setting_at(MILKY_WAY.sun_radius_kpc, 0, MILKY_WAY.sun_height_pc)
        supply = BeltSupply()
        bodies = _build_planets(seed, star.name, star, result, prefix=star.name, age_years=age, galaxy=galaxy,
                                metallicity_dex=0, supply=supply)
        [planet] = bodies
        moons = [m for m in planet.moons if m.origin == 'impact_debris']
        assert 0 < sum(m.mass_kg for m in moons) <= event.disk_mass_kg
        [debris] = belt_bodies((), bodies, {}, seed=seed, name=star.name, star=star, age_years=age,
                              stellar_density=galaxy.stellar_density, supply=supply)
        assert debris.type_code == 'DR'
        assert debris.mass_kg == pytest.approx(event.ejecta_mass_kg)
        assert not belt_bodies((), bodies, {}, seed=seed, name=star.name, star=star, age_years=age + 26e6,
                               stellar_density=galaxy.stellar_density, supply=supply)


@pytest.mark.parametrize('code', ['GX 829-1+3-84', 'GX 829+0-1-86'])
def test_atlas_examples_no_longer_have_intruding_cold_giants(code: str):
    record = star_by_code(code)
    star = record.star()
    slots = _plan_orbits(record.seed, code, star, record.metallicity_dex)
    assert any(slot.encounters for slot in slots)
    cold = sorted((s.distance_au, s.mass_prior_kg, s.eccentricity) for s in slots
                  if s.distance_au >= 3 * math.sqrt(star.luminosity_solar) and s.mass_prior_kg is not None)
    assert_clear(cold, star.mass_kg)
