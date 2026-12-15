import math
from dataclasses import replace

import pytest

from galactic.atlas import decode_model, encode_model
from galactic.belts import SOL_BELTS, outer_belt, plan_dwarfs
from galactic.galaxy import setting_at
from galactic.generate import generate_system_around
from galactic.orbits import orbital_period_days
from galactic.procgen import SeededRandom
from galactic.stars import main_sequence_star


def test_dwarf_budget_excludes_light_debris_and_blocked_belts():
    star = main_sequence_star('Sol', 1)
    belt = SOL_BELTS[1]
    light = replace(belt, mass_kg=1e20)
    debris = replace(belt, origin='impact_debris')
    blocking = [(40.0, 0.5, 1.9e27)]
    for seed in range(16):
        assert not plan_dwarfs(SeededRandom(seed), light, star.mass_kg, [])
        assert not plan_dwarfs(SeededRandom(seed), debris, star.mass_kg, [])
        assert not plan_dwarfs(SeededRandom(seed), belt, star.mass_kg, blocking)


def test_rich_outer_belts_keep_a_wider_dwarf_count_tail():
    star = main_sequence_star('Sol', 1)
    belt = SOL_BELTS[1]
    rich = replace(belt, mass_kg=30 * belt.mass_kg)
    inner, outer = SOL_BELTS
    inner_count, normal_count, rich_count = [], [], []
    for seed in range(128):
        for source, counts in ((inner, inner_count), (outer, normal_count), (rich, rich_count)):
            dwarfs = plan_dwarfs(SeededRandom(seed, 'dwarf audit'), source, star.mass_kg, [])
            counts.append(len(dwarfs))
            assert sum(p.mass_kg for p in dwarfs) <= 0.5 * source.mass_kg
            assert all(p.radius_km >= (400 if source.origin == 'inner' else 500) for p in dwarfs)
    assert 0 in inner_count and 1 in inner_count
    assert sum(rich_count) > sum(normal_count)
    assert max(rich_count) > max(normal_count)


def test_generated_dwarfs_are_saved_worlds_and_debit_the_belt():
    star = main_sequence_star('Survey', 1)
    setting = setting_at(8.2, 0, 0)
    for seed in range(64):
        budget = outer_belt(SeededRandom(seed, 'Survey/belts'), star.luminosity_solar)
        if len(plan_dwarfs(SeededRandom(seed, 'Survey/dwarfs/outer'), budget, star.mass_kg, [])) >= 2:
            break
    else:
        pytest.fail("No seeded belt with multiple dwarf candidates")
    system = generate_system_around(seed, 'Survey', star, age_years=1e9, galaxy=setting)
    [belt] = [p.belt for p in system.planets if p.type_code == 'KB']
    assert belt is not None
    outer = [p for p in system.planets if p.type_code == 'DW' and belt.inner_au <= p.heliocentric_distance_au <= belt.outer_au]
    assert outer
    assert belt.mass_kg + sum(p.mass_kg for p in outer) == pytest.approx(budget.mass_kg)
    assert belt.fractional_luminosity == budget.fractional_luminosity
    for p in outer:
        a, e = p.heliocentric_distance_au, p.orbit.eccentricity
        assert belt.inner_au <= a * (1 - e) <= a * (1 + e) <= belt.outer_au
        assert p.kind == 'planet' and p.parent is None and p.source == 'procgen' and not p.estimated
        assert p.orbit.period_days == pytest.approx(orbital_period_days(p.orbit.semi_major_axis_km, star.mass_kg))
        assert p.mass_kg == pytest.approx((4 * math.pi / 3) * (p.radius_km * 1000)**3 * p.density_kg_m3)
        for q in system.planets:
            if p is q or q.belt is not None:
                continue
            inner, exterior = sorted((p, q), key=lambda b: b.heliocentric_distance_au)
            x, y = inner.heliocentric_distance_au, exterior.heliocentric_distance_au
            hill = (x + y) / 2 * ((p.mass_kg + q.mass_kg) / (3 * star.mass_kg))**(1 / 3)
            assert y * (1 - exterior.orbit.eccentricity) - x * (1 + inner.orbit.eccentricity) >= 2 * math.sqrt(3) * hill
    saved = decode_model(encode_model(system))
    assert [p['name'] for p in saved['planets'] if p['type_code'] == 'DW' and
            belt.inner_au <= p['heliocentric_distance_au'] <= belt.outer_au] == [p.name for p in outer]
