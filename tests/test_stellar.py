import math
from dataclasses import replace

import pytest

from galactic.galaxy import MILKY_WAY, setting_at
from galactic.generate import generate_system_around
from galactic.multiplicity import component_count, draw_environment
from galactic.orbits import AU_KM, EARTH_IRRADIANCE_W_M2, SOLAR_LUMINOSITY_W
from galactic.stars import main_sequence_star
from galactic.stellar import Host, Pair, PairOrbit, StellarEnvironment, _p_critical, _s_critical

SETTING = setting_at(8.2, 0.0, 0.0, MILKY_WAY)


def twins():
    return (replace(main_sequence_star("A", 1.0), component="A"),
            replace(main_sequence_star("B", 1.0), component="B"))


def test_holman_wiegert_hand_values():
    assert _s_critical(0.5, 0) == pytest.approx(0.274)
    assert _p_critical(0.5, 0) == pytest.approx(2.3875)


def test_binary_hosts_and_tight_window():
    a, b = twins()
    env = StellarEnvironment(Pair(a, b, PairOrbit(20, 0.3)))
    assert [host.label for host in env.hosts] == ["AB", "A", "B"]
    assert env.hosts[1].outer_au == pytest.approx(0.5 * _s_critical(0.5, 0.3) * 20)
    tight = StellarEnvironment(Pair(replace(a, radius_km=4 * a.radius_km), replace(b, radius_km=4 * b.radius_km),
                                    PairOrbit(0.1, 0)))
    assert [host.label for host in tight.hosts] == ["AB"]
    values = []
    for separation in (1, 10, 20, 200):
        hosts = StellarEnvironment(Pair(a, b, PairOrbit(separation, 0))).hosts
        values.append(next(host.occurrence for host in hosts if host.label == "A"))
    assert values == pytest.approx((0, 0.15, values[2], 1))
    assert 0 < values[2] < 1


def test_light_adds_the_companions_orbit_averaged_flux():
    a, b = twins()
    host = StellarEnvironment(Pair(a, b, PairOrbit(20, 0.6))).hosts[1]
    light, alone = host.light(1), Host.single(a).light(1)
    companion = b.luminosity_solar * SOLAR_LUMINOSITY_W / (4 * math.pi * (20 * AU_KM * 1000) ** 2) / math.sqrt(1 - 0.36)
    assert light.irradiance_w_m2 == pytest.approx(alone.irradiance_w_m2 + companion, rel=1e-12)
    assert [source.star for source in light.sources] == ["A", "B"]
    assert light.insolation_equivalent_au == pytest.approx(1 / math.sqrt(light.luminosity_solar))
    assert light.luminosity_solar == pytest.approx(light.irradiance_w_m2 / EARTH_IRRADIANCE_W_M2, rel=1e-3)


def test_hierarchical_triple():
    a, b = twins()
    c = replace(main_sequence_star("C", 0.8), component="C")
    env = StellarEnvironment(Pair(c, Pair(a, b, PairOrbit(1, 0.1)), PairOrbit(100, 0.2)))
    hosts = {host.label: host for host in env.hosts}
    assert [host.label for host in env.hosts] == ["(AB)C", "AB", "A", "B", "C"]
    assert hosts["A"].outer_au <= hosts["AB"].outer_au < math.inf and hosts["(AB)C"].outer_au == math.inf
    assert hosts["AB"].inner_au == pytest.approx(_p_critical(0.5, 0.1) * 1)
    assert {(comp.star.component, comp.distance_au) for comp in hosts["C"].companions} == {("A", 100), ("B", 100)}
    assert {(comp.star.component, comp.distance_au) for comp in hosts["A"].companions} == {("B", 1), ("C", 100)}
    assert [star.component for star in env.stars] == ["A", "B", "C"]


def test_pair_host_reads_its_most_massive_star():
    small = [replace(main_sequence_star(name, 0.6), component=name) for name in "AB"]
    c = replace(main_sequence_star("C", 1.0), component="C")
    env = StellarEnvironment(Pair(Pair(small[0], small[1], PairOrbit(1, 0)), c, PairOrbit(50, 0)))
    assert env.hosts[0].label == "(AB)C" and env.hosts[0].star.component == "C"


def test_single_host_is_unchanged():
    (a, _) = twins()
    env = StellarEnvironment.single(a)
    assert env.hosts == (Host.single(a),)
    for distance in (0.5, 1, 3):
        assert env.hosts[0].light(distance) == Host.single(a).light(distance)


def _binary(separation_au: float) -> StellarEnvironment:
    a = replace(main_sequence_star("Twin A", 1.0), component="A")
    b = replace(main_sequence_star("Twin B", 0.8), component="B")
    return StellarEnvironment(Pair(a, b, PairOrbit(separation_au, 0.3)))


def test_binary_bodies_stay_inside_their_hosts_windows():
    env = _binary(40)
    system = generate_system_around(7, "Twin", env, age_years=4e9, galaxy=SETTING)
    windows = {host.label: (host.inner_au, host.outer_au) for host in env.hosts}
    assert [star.component for star in system.stars] == ["A", "B"] and [p.label for p in system.pairs] == ["AB"]
    assert {body.host for body in system.planets} <= set(windows) and system.planets
    for body in system.planets:
        inner, outer = windows[body.host]
        assert inner < body.heliocentric_distance_au < outer, body.id
        if not body.belt:
            axis, e = body.heliocentric_distance_au, body.orbit.eccentricity
            assert axis * (1 - e) >= inner * (1 - 1e-12)
            assert axis * (1 + e) <= outer * (1 + 1e-12)
        sources = body.illumination.sources
        assert {source.component for source in sources} == {"A", "B"}
        assert sum(source.irradiance_w_m2 for source in sources) == pytest.approx(body.illumination.irradiance_w_m2)
        prefix = "" if body.host == "A" else f"{body.host}/"
        assert body.id.startswith(prefix) and body.id[len(prefix):].startswith(("p", "belt/")), body.id
        assert body.name.startswith(f"Twin {body.host} ")
    assert len({body.id for body in system.planets}) == len(system.planets)
    assert generate_system_around(7, "Twin", env, age_years=4e9, galaxy=SETTING) == system


def test_a_close_companion_leaves_only_circumbinary_bodies():
    system = generate_system_around(7, "Twin", _binary(0.8), age_years=4e9, galaxy=SETTING)
    assert {body.host for body in system.planets} <= {"AB"}


@pytest.mark.parametrize(("mass", "orders"), [(0.3, {1, 2, 3}), (1.0, {1, 2, 3, 4}), (2.0, {1})])
def test_procedural_stellar_families(mass, orders):
    primary = main_sequence_star("Test system", mass)
    seen = set()
    for seed in range(256):
        env = draw_environment(seed, "Test system", primary)
        count = len(env.stars)
        seen.add(count)
        assert count == component_count(seed, "Test system", primary)
        assert [star.component for star in env.stars] == list("ABCD"[:count])
        assert env.stars[0].mass_kg == primary.mass_kg
        if count == 1:
            assert env.stars == (primary,)
        for outer, inner in zip(env.pairs, env.pairs[1:]):
            peri = outer.semi_major_axis_au * (1 - outer.eccentricity)
            apo = inner.semi_major_axis_au * (1 + inner.eccentricity)
            assert peri >= 5 * apo * (1 - 1e-12)
    assert seen == orders
