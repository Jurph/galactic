"""The real-planet exam: catalog-value propagation, aggregation, reporting and the CLI entry point.

Exercises `_check` against real catalog planets (fast: one planet at a time, never the full
4800+ host catalog that `examine()` walks) plus deliberately corrupted bodies to hit every
failure branch; `examine()`'s aggregation and `report()`/`main()` are tested against small,
constructed inputs so the suite stays fast and deterministic.
"""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest

import galactic.real_exam as real_exam
from galactic.generate import M_EARTH, R_EARTH_KM
from galactic.real_exam import ExamResult, _check, _same, examine, main, report
from galactic.stars import KnownPlanet, real_star_by_key


def _real_planet(code: str, name: str):
    star = real_star_by_key(code)
    assert star is not None
    planet = next(p for p in star.known_planets if p.name == name)
    return star, planet


@pytest.fixture(scope="module")
def eps_eri():
    return _real_planet("HIP 16537", "eps Eri b")


@pytest.fixture(scope="module")
def proxima_b():
    return _real_planet("HIP 70890", "Proxima Cen b")


@pytest.fixture(scope="module")
def toi_1634_c():
    return _real_planet("Gaia DR3 223158499179138432", "TOI-1634 c")


def _body_for(star, planet):
    from galactic.galaxy import MILKY_WAY, setting_at
    from galactic.generate import _known_planet

    setting = setting_at(star.radius_kpc, star.azimuth_deg, star.z_pc, MILKY_WAY)
    return _known_planet(star, planet, setting, with_moons=False)


@pytest.mark.parametrize(("actual", "expected", "close"), [
    (1.0, 1.0, True),
    (1.0, 1.0 + 1e-11, True),
    (1.0, 1.01, False),
    (0.0, 1e-13, True),
])
def test__same_uses_tight_tolerances(actual, expected, close):
    assert _same(actual, expected) is close


def test_check_passes_a_fully_measured_non_msini_planet(eps_eri):
    star, planet = eps_eri
    failures, changed = _check(star, planet)
    assert failures == [] and changed is False


def test_check_passes_and_does_not_reclassify_an_msini_planet_kept_in_class(proxima_b):
    star, planet = proxima_b
    failures, changed = _check(star, planet)
    # Proxima b's isotropic inclination draw pushes it past the "TE" cutoff into "SE".
    assert failures == [] and changed is True


def test_check_passes_planet_with_no_measured_mass_radius_or_distance(toi_1634_c):
    star, planet = toi_1634_c
    failures, changed = _check(star, planet)
    assert failures == [] and changed is False


def test_check_flags_a_procgen_source(eps_eri, monkeypatch):
    star, planet = eps_eri
    body = replace(_body_for(star, planet), source="procgen")
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["HIP 16537 / eps Eri b: source is 'procgen', not catalog"]


def test_check_flags_a_changed_semi_major_axis(eps_eri, monkeypatch):
    star, planet = eps_eri
    body = replace(_body_for(star, planet), heliocentric_distance_au=planet.semi_major_axis_au * 2)
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["HIP 16537 / eps Eri b: semi-major axis changed"]


def test_check_flags_a_changed_period(eps_eri, monkeypatch):
    star, planet = eps_eri
    base = _body_for(star, planet)
    body = replace(base, orbit=replace(base.orbit, period_days=planet.period_days * 2))
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["HIP 16537 / eps Eri b: period changed"]


def test_check_flags_a_changed_eccentricity(eps_eri, monkeypatch):
    star, planet = eps_eri
    base = _body_for(star, planet)
    assert planet.eccentricity not in (None, 0.0)
    body = replace(base, orbit=replace(base.orbit, eccentricity=planet.eccentricity + 0.5))
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["HIP 16537 / eps Eri b: eccentricity changed"]


def test_check_flags_a_changed_radius(eps_eri, monkeypatch):
    star, planet = eps_eri
    body = replace(_body_for(star, planet), radius_km=planet.radius_earth * R_EARTH_KM * 2)
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["HIP 16537 / eps Eri b: radius changed"]


def test_check_flags_a_changed_measured_mass(eps_eri, monkeypatch):
    star, planet = eps_eri
    body = replace(_body_for(star, planet), mass_kg=planet.mass_earth * M_EARTH * 2)
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["HIP 16537 / eps Eri b: mass changed"]


def test_check_flags_an_invalid_minimum_mass_correction_ratio(proxima_b, monkeypatch):
    star, planet = proxima_b
    body = replace(_body_for(star, planet), mass_kg=planet.mass_earth * M_EARTH * 10)
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["HIP 70890 / Proxima Cen b: minimum-mass correction is invalid"]


def test_check_flags_a_missing_minimum_mass_estimate_marker(proxima_b, monkeypatch):
    star, planet = proxima_b
    base = _body_for(star, planet)
    body = replace(base, estimated=tuple(f for f in base.estimated if f != "mass_kg (M sin i / sin i)"))
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["HIP 70890 / Proxima Cen b: minimum-mass correction is invalid"]


def test_check_flags_an_unmarked_missing_mass(toi_1634_c, monkeypatch):
    star, planet = toi_1634_c
    base = _body_for(star, planet)
    body = replace(base, estimated=tuple(f for f in base.estimated if f != "mass_kg"))
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["Gaia DR3 223158499179138432 / TOI-1634 c: missing mass is not marked estimated"]


def test_check_flags_an_unmarked_missing_radius(toi_1634_c, monkeypatch):
    star, planet = toi_1634_c
    base = _body_for(star, planet)
    body = replace(base, estimated=tuple(f for f in base.estimated if f != "radius_km"))
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["Gaia DR3 223158499179138432 / TOI-1634 c: missing radius is not marked estimated"]


def test_check_flags_an_unmarked_missing_distance(toi_1634_c, monkeypatch):
    star, planet = toi_1634_c
    base = _body_for(star, planet)
    body = replace(base, estimated=tuple(f for f in base.estimated if f != "orbital_distance_au"))
    monkeypatch.setattr(real_exam, "_known_planet", lambda *a, **k: body)
    failures, _ = _check(star, planet)
    assert failures == ["Gaia DR3 223158499179138432 / TOI-1634 c: missing distance is not marked estimated"]


def _planet(
    name: str, *, mass_earth: float | None = 1.0, mass_provenance: str = "Mass",
    radius_earth: float | None = 1.0, semi_major_axis_au: float | None = 1.0,
    period_days: float | None = 365.0, eccentricity: float | None = 0.0,
) -> KnownPlanet:
    return KnownPlanet(
        name=name, letter="b", mass_earth=mass_earth, mass_provenance=mass_provenance,
        radius_earth=radius_earth, semi_major_axis_au=semi_major_axis_au, period_days=period_days,
        eccentricity=eccentricity, inclination_deg=None, discovery_method="Radial Velocity",
        discovery_year=2000,
    )


def test_examine_skips_hosts_without_known_planets_and_tallies_the_rest(monkeypatch):
    no_planets = SimpleNamespace(known_planets=())
    measured = _planet("Measured", mass_earth=2.0, radius_earth=1.5, semi_major_axis_au=0.5, period_days=100.0,
                        eccentricity=0.1)
    minimum = _planet("Minimum", mass_provenance="Msini", mass_earth=1.0, radius_earth=None,
                       semi_major_axis_au=None, period_days=None, eccentricity=None)
    host_a = SimpleNamespace(known_planets=(measured,))
    host_b = SimpleNamespace(known_planets=(minimum,))
    monkeypatch.setattr(real_exam, "real_stars", lambda: (no_planets, host_a, host_b))

    def fake_check(star, planet):
        if planet.name == "Measured":
            return [], False
        return ["Minimum / problem"], True

    monkeypatch.setattr(real_exam, "_check", fake_check)
    result = examine()

    assert result.hosts == 2  # no_planets is skipped
    assert result.planets == 2
    assert result.measured_masses == 2  # both planets carry a mass_earth value
    assert result.minimum_masses == 1
    assert result.reclassified_minimum_masses == 1
    assert result.measured_radii == 1
    assert result.measured_distances == 1
    assert result.measured_periods == 1
    assert result.measured_eccentricities == 1
    assert result.failures == ("Minimum / problem",)


def test_report_pass_with_no_minimum_masses_avoids_division_by_zero():
    result = ExamResult(hosts=3, planets=5, measured_masses=5, minimum_masses=0,
                         reclassified_minimum_masses=0, measured_radii=5, measured_distances=5,
                         measured_periods=5, measured_eccentricities=5, failures=())
    text = report(result)
    assert "**PASS: 5 planets around 3 stars; 0 failures.**" in text
    assert "0 (0.00%)" in text
    assert "## Failures" not in text


def test_report_fail_lists_every_failure_and_the_reclassified_share():
    result = ExamResult(hosts=2, planets=4, measured_masses=3, minimum_masses=2,
                         reclassified_minimum_masses=1, measured_radii=2, measured_distances=4,
                         measured_periods=4, measured_eccentricities=4,
                         failures=("star / planet: mass changed", "star / planet: radius changed"))
    text = report(result)
    assert "**FAIL: 4 planets around 2 stars; 2 failures.**" in text
    assert "1 (50.00%)" in text
    assert "## Failures" in text
    assert "- star / planet: mass changed" in text
    assert "- star / planet: radius changed" in text


def test_main_writes_the_report_and_does_not_exit_when_everything_passes(monkeypatch, tmp_path, capsys):
    result = ExamResult(hosts=1, planets=1, measured_masses=1, minimum_masses=0,
                         reclassified_minimum_masses=0, measured_radii=1, measured_distances=1,
                         measured_periods=1, measured_eccentricities=1, failures=())
    monkeypatch.setattr(real_exam, "examine", lambda: result)
    out = tmp_path / "nested" / "real-exam.md"
    main(["--out", str(out)])
    assert out.read_text(encoding="utf-8") == report(result)
    assert "1 planets, 0 failures" in capsys.readouterr().out


def test_main_exits_with_status_one_when_the_exam_fails(monkeypatch, tmp_path, capsys):
    result = ExamResult(hosts=1, planets=1, measured_masses=1, minimum_masses=0,
                         reclassified_minimum_masses=0, measured_radii=1, measured_distances=1,
                         measured_periods=1, measured_eccentricities=1, failures=("x: bad",))
    monkeypatch.setattr(real_exam, "examine", lambda: result)
    out = tmp_path / "real-exam.md"
    with pytest.raises(SystemExit) as excinfo:
        main(["--out", str(out)])
    assert excinfo.value.code == 1
    assert out.read_text(encoding="utf-8") == report(result)
    assert "1 planets, 1 failures" in capsys.readouterr().out
