"""Regression tests for bounded, persisted discovery jobs."""

import json
import threading
import time
from dataclasses import replace

import pytest

import galactic.serve as serve
from galactic.atlas import Atlas, BodySummary, MODEL_VERSION, nearby_sectors
from galactic.model import BELT_TYPES
from galactic.galaxy import MILKY_WAY
from galactic.generate import generate_system_for
from galactic.serve import GalaxyServer
from galactic.stars import StarRecord, sun_position_pc

@pytest.fixture
def isolated_atlas(monkeypatch, tmp_path):
    monkeypatch.setattr(serve, "Atlas", lambda: Atlas(tmp_path / "server.sqlite"))


def _worlds(planets: list[dict]) -> list[dict]:
    """A system payload's planets without its belts, which the library does not count."""
    return [p for p in planets if p["type_code"] not in BELT_TYPES]


def _record(*, has_planets: bool | None = None):
    return next(record for _, stars in nearby_sectors(sun_position_pc(), 4, MILKY_WAY)
                for _, record in stars
                if has_planets is None
                or any(p.belt is None for p in generate_system_for(record).planets) == has_planets)


@pytest.fixture(scope="module")
def template():
    return generate_system_for(_record())


@pytest.fixture
def network(monkeypatch, isolated_atlas, template):
    """Real SQLite/models, controlled generation; overlapping sector distance ranges."""
    records = [StarRecord(f"test-{i}", (0, 0, 0), float(i), 0, 0, 1, 4, 0, i)
               for i in range(1, 21)]
    monkeypatch.setattr(serve, "nearby_sectors", lambda *args: iter([
        (0, [(r.x_pc, r) for r in records[::2]]),
        (2, [(r.x_pc, r) for r in records[1::2]]),
    ]))
    body = BodySummary("molten world", "planet", None, "TE", "N2", 1, 1800,
                       0, 0.5, False, 0, 3000, 0.5, None, False)
    monkeypatch.setattr(serve, "summarize", lambda system: [body])
    calls = []
    def generate(record):
        calls.append(record.code)
        return replace(template, name=record.code, seed=record.seed)
    monkeypatch.setattr(serve, "generate_system_for", generate)
    return records, calls, generate


def _wait(server, job_id):
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        job = server.job(job_id)
        if job["status"] in {"completed", "failed", "cancelled"}:
            return job
        time.sleep(0.01)
    raise AssertionError("job did not finish")


def _close(server):
    server.stop()  # a leftover refresher thread would pick up the next test's patched atlas
    server.jobs.shutdown(wait=True, cancel_futures=True)
    server.focus_jobs.shutdown(wait=True, cancel_futures=True)
    if server.pool:
        server.pool.shutdown(cancel_futures=True)


def test_discovery_failure_is_reported(monkeypatch, network):
    def fail(record):
        raise RuntimeError("generation failed")
    monkeypatch.setattr(serve, "generate_system_for", fail)
    server = GalaxyServer(1)
    try:
        job = _wait(server, server.submit_discover("magma", 30, (0, 0, 0)))
        assert job["status"] == "failed"
        assert job["error"] == "generation failed"
    finally:
        _close(server)


def test_partial_results_are_visible_before_completion(monkeypatch, network):
    records, calls, generate = network
    entered, release = threading.Event(), threading.Event()
    def blocked_second(record):
        if record == records[1]:
            entered.set()
            assert release.wait(5)
        return generate(record)
    monkeypatch.setattr(serve, "generate_system_for", blocked_second)
    server = GalaxyServer(1)
    try:
        job_id = server.submit_discover("magma", 30, (0, 0, 0))
        assert entered.wait(5), "second generation never started"
        partial = server.job(job_id)
        assert partial["status"] == "running"
        assert [row["code"] for row in partial["matches"]] == [records[0].code]
        partial["matches"].clear()
        assert server.job(job_id)["matches"], "response mutation changed the live job"
        assert server.discoveries("magma", (0, 0, 0), 30)["matches"][0]["code"] == records[0].code
        server.cancel_job(job_id)
    finally:
        release.set()
        _close(server)


def test_generation_budget_continues_across_overlapping_sectors(network):
    records, calls, _ = network
    server = GalaxyServer(1)
    try:
        first = _wait(server, server.submit_discover("magma", 30, (0, 0, 0)))
        assert first["status"] == "completed"
        assert calls == [r.code for r in records[:16]]
        assert not first["exhausted"]
        second = _wait(server, server.submit_discover("magma", 30, (0, 0, 0), first["cursor"]))
        assert second["status"] == "completed"
        assert second["exhausted"]
        assert calls == [r.code for r in records]
        assert [r["code"] for r in first["matches"] + second["matches"]] == calls
        cached = _wait(server, server.submit_discover("magma", 30, (0, 0, 0)))
        assert cached["exhausted"] and len(cached["matches"]) == 20
        assert calls == [r.code for r in records], "cache reads consumed generation or regenerated worlds"
    finally:
        _close(server)


def test_cancelled_discovery_starts_no_next_generation(monkeypatch, network):
    records, calls, generate = network
    entered, release = threading.Event(), threading.Event()
    def blocked(record):
        entered.set()
        assert release.wait(5)
        return generate(record)
    monkeypatch.setattr(serve, "generate_system_for", blocked)
    server = GalaxyServer(1)
    try:
        job_id = server.submit_discover("magma", 30, (0, 0, 0))
        assert entered.wait(5)
        assert server.cancel_job(job_id)["status"] == "cancelled"
        release.set()
        server.jobs.shutdown(wait=True)
        assert calls == [records[0].code]
        assert server.job(job_id)["status"] == "cancelled"
        assert server.discoveries("magma", (0, 0, 0), 30)["matches"][0]["code"] == records[0].code
    finally:
        release.set()
        _close(server)


def test_known_discoveries_reload_without_generation(monkeypatch, network):
    server = GalaxyServer(1)
    try:
        completed = _wait(server, server.submit_discover("magma", 30, (0, 0, 0)))
        expected = completed["matches"]
        assert expected
    finally:
        _close(server)
    def unexpected_generation(record):
        raise AssertionError("loading known discoveries generated another system")
    monkeypatch.setattr(serve, "generate_system_for", unexpected_generation)
    reopened = GalaxyServer(1)
    try:
        restored = reopened.discoveries("magma", (0, 0, 0), 30)["matches"]
        assert restored == expected
        assert reopened.discoveries("oxygen-desert", (0, 0, 0), 30)["matches"] == []
    finally:
        _close(reopened)


@pytest.mark.parametrize("has_planets", [False, True])
@pytest.mark.slow
def test_full_model_is_reused_and_listed(monkeypatch, isolated_atlas, has_planets):
    record = _record(has_planets=has_planets)
    server = GalaxyServer(1)
    try:
        model = server.system(record.code)
        assert bool(_worlds(model["planets"])) == has_planets
        def unexpected_generation(record):
            raise AssertionError("cached system was regenerated")
        monkeypatch.setattr(serve, "generate_system_for", unexpected_generation)
        assert server.system(record.code) == json.loads(json.dumps(model))
        listed = server.systems()["systems"]
        assert listed[0]["code"] == record.code
        assert listed[0]["planet_count"] == len(_worlds(model["planets"]))
        assert "planets" not in listed[0]
    finally:
        _close(server)

def test_system_library_metadata_comes_from_body_summaries(monkeypatch, isolated_atlas, template):
    record = _record()
    wet = BodySummary("ocean", "planet", None, "TE", "N2", 1, 280,
                      0.5, 0, False, 0, 6000, 1, None, False)
    summaries = [
        wet,
        replace(wet, name="wet captive", kind="moon", parent="ocean", type_code="I", origin="captured"),
        replace(wet, name="lava", type_code="SI", ocean_fraction=0, melt_fraction=0.8, ring_optical_depth=0.2),
        replace(wet, name="belt", type_code="AB", ocean_fraction=0),
    ]
    atlas = serve.Atlas()
    try:
        atlas.store_model(record, template, summaries)
        atlas.db.commit()
    finally:
        atlas.db.close()
    def unexpected_generation(record):
        raise AssertionError("listing metadata must not generate a system")
    monkeypatch.setattr(serve, "generate_system_for", unexpected_generation)
    server = GalaxyServer(1)
    try:
        listed = server.systems()["systems"][0]
        assert listed["total_bodies"] == 3
        assert listed["variety"] == 3
        assert listed["habitable_worlds"] == 2
        assert listed["asteroid_belt"]
        assert listed["opaque_rings"]
        assert listed["captured_moons"]
        assert listed["molten_worlds"]
        assert "planets" not in listed
    finally:
        _close(server)


def test_finder_filters_oxygen_rings_and_inclusive_celsius_bounds(isolated_atlas):
    record = StarRecord("test-finder", (0, 0, 0), 1.0, 0.0, 0.0, 1.0, 4.0, 0.0, 1)

    def world(name, temperature, rings, atmosphere="O2"):
        return {"kind": "planet", "type_code": "TE", "name": name, "surface_gravity_m_s2": 9.80665,
                "climate": {"surface_temperature_k": temperature}, "atmosphere": {"kind": atmosphere},
                "rings": {"optical_depth": 0.001} if rings else None, "moons": []}

    worlds = [world("Lower bound", 293.15, True), world("Upper bound", 303.15, True),
              world("Ringless", 300, False), world("Cold", 292, True), world("Hot", 304, True),
              world("Nitrogen", 300, True, "N2")]
    atlas_server = GalaxyServer(1, no_refresh=True)
    try:
        with atlas_server._atlas() as atlas:
            atlas.store_model(record, {"name": record.code, "age_years": 4e9, "planets": worlds}, [])
            atlas.db.commit()
        filters = {"atmosphere": "O2", "min_temp_c": 20, "max_temp_c": 30}
        result = atlas_server.bodies(**filters, rings="yes")
        assert [b["name"] for b in result["bodies"]] == ["Lower bound", "Upper bound"]
        assert all(b["has_rings"] for b in result["bodies"])
        assert [b["name"] for b in atlas_server.bodies(**filters, rings="no")["bodies"]] == ["Ringless"]
        # Older atlases have the saved models but no rings column; reopening must backfill it.
        with atlas_server._atlas() as atlas:
            atlas.db.execute("ALTER TABLE bodies DROP COLUMN has_rings")
            atlas.db.commit()
        assert atlas_server.bodies(**filters, rings="yes") == result
        for invalid in ({"rings": "maybe"}, {"min_temp_c": 50, "max_temp_c": 10},
                        {"max_temp_c": "inf"}, {"min_temp_c": -274}):
            with pytest.raises(ValueError):
                atlas_server.bodies(**invalid)
    finally:
        _close(atlas_server)


def test_finder_biosphere_layer_replaces_the_abiotic_row_before_filtering(isolated_atlas):
    record = StarRecord("test-biospheres", (0, 0, 0), 1.0, 0.0, 0.0, 1.0, 4.0, 0.0, 1)
    base = {
        "name": "Brink", "type_code": "TE", "kind": "planet", "surface_gravity_m_s2": 9.80665,
        "atmosphere": {"kind": "N2"}, "climate": {"surface_temperature_k": 250},
        "moons": [], "rings": {"optical_depth": 0.001},
    }
    living = {**base, "atmosphere": {"kind": "N2_O2"}, "surface": {"biosphere": True}, "rings": None,
              "climate": {"surface_temperature_k": 295, "ocean_fraction": 0.4}}
    unchanged = {**base, "name": "Dry twin", "rings": None}
    system = {"name": record.code, "age_years": 4e9, "planets": [{**base, "with_life": living}, unchanged]}
    server = GalaxyServer(1, no_refresh=True)
    try:
        with server._atlas() as atlas:
            atlas.store_model(record, system, [])
            # Simulate an existing atlas whose body index predates biosphere rows.
            atlas.db.execute("DELETE FROM biosphere_bodies")
            atlas.db.execute("DELETE FROM meta WHERE key='body_index_version'")
            atlas.db.commit()
        assert server.bodies(atmosphere="N2_O2")["total"] == 0
        results = server.bodies(biosphere=True, atmosphere="N2_O2", water="liquid", rings="yes", min_temp_c=20)
        assert results["total"] == 1
        assert [(b["name"], b["biosphere"], b["temperature_k"]) for b in results["bodies"]] == [
            ("Brink", True, 295)]
        assert [b["name"] for b in server.bodies(biosphere=True, atmosphere="N2")["bodies"]] == ["Dry twin"]
        assert server.bodies(biosphere=True)["total"] == 2
        with server._atlas() as atlas:
            atlas.store_model(record, {**system, "planets": [base, unchanged]}, [])
            atlas.db.commit()
        assert server.bodies(biosphere=True, atmosphere="N2_O2")["total"] == 0
    finally:
        _close(server)


def test_stale_system_regenerates_on_request(monkeypatch, isolated_atlas, template):
    record = _record()
    atlas = serve.Atlas()
    atlas.store_model(record, template)
    atlas.db.execute("UPDATE systems SET model_version=NULL WHERE code=?", (record.code,))
    atlas.db.commit()
    atlas.db.close()
    calls = []
    monkeypatch.setattr(serve, "generate_system_for", lambda r: (calls.append(r.code) or template))
    server = GalaxyServer(1, no_refresh=True)
    try:
        server.system(record.code)
        assert calls == [record.code]
    finally:
        _close(server)



def test_refresher_waits_for_idle_then_refreshes(monkeypatch, isolated_atlas, template):
    record = _record()
    atlas = serve.Atlas()
    atlas.store_model(record, template)
    atlas.db.execute("UPDATE systems SET model_version=NULL WHERE code=?", (record.code,))
    atlas.db.commit()
    atlas.db.close()
    calls = []
    monkeypatch.setattr(serve, "generate_system_for", lambda r: (calls.append(r.code) or template))
    server = GalaxyServer(1)
    try:
        time.sleep(1.4)
        assert calls == []
        server._last_request = time.monotonic() - 4
        deadline = time.monotonic() + 5
        while not calls and time.monotonic() < deadline:
            time.sleep(0.1)
        assert calls == [record.code]
        with serve.Atlas() as refreshed:
            assert refreshed.db.execute("SELECT model_version FROM systems WHERE code=?",
                                        (record.code,)).fetchone()[0] == MODEL_VERSION
    finally:
        server.stop()
        _close(server)


def test_refresher_retires_unbuildable_stars_and_skips_failures(monkeypatch, isolated_atlas, template):
    records = {code: StarRecord(code, (0, 0, 0), 1.0, 0, 0, 1, 4, 0, i)
               for i, code in enumerate(("test-a-retired", "test-b-fails", "test-c-good"))}
    atlas = serve.Atlas()
    for record in records.values():
        atlas.store_model(record, template)
    atlas.db.execute("UPDATE systems SET model_version=NULL")
    atlas.db.commit()
    atlas.db.close()
    def lookup(code):
        if code == "test-a-retired":
            raise ValueError("left the main sequence")
        return records[code]
    calls = []
    def generate(record):
        if record.code == "test-b-fails":
            raise RuntimeError("generator bug")
        calls.append(record.code)
        return template
    monkeypatch.setattr(serve, "star_by_code", lookup)
    monkeypatch.setattr(serve, "generate_system_for", generate)
    server = GalaxyServer(1)
    server._last_request = time.monotonic() - 4
    try:
        deadline = time.monotonic() + 5
        while not calls and time.monotonic() < deadline:
            time.sleep(0.1)
        time.sleep(1.5)  # another pass must not retry the failed star or rebuild the good one
        assert calls == ["test-c-good"]
        with serve.Atlas() as refreshed:
            state = {code: (model is not None, version) for code, model, version in refreshed.db.execute(
                "SELECT code, model, model_version FROM systems")}
        assert state == {"test-a-retired": (False, MODEL_VERSION), "test-b-fails": (True, None),
                         "test-c-good": (True, MODEL_VERSION)}
    finally:
        _close(server)


@pytest.mark.slow
def test_given_names_reach_every_listing(isolated_atlas):
    record = _record(has_planets=True)
    server = GalaxyServer(1, no_refresh=True)
    try:
        model = server.system(record.code)
        star = model["star"]["name"]
        server.set_name(record.code, {"body": star, "name": "Angeline"})
        assert server.systems()["systems"][0]["display_name"] == "Angeline"
        planets = [row for row in server.bodies()["bodies"] if row["kind"] == "planet"]
        assert planets and all(row["display_name"].startswith("Angeline ") for row in planets)
        assert {row["system_display_name"] for row in planets} == {"Angeline"}
        server.set_name("Sol", {"body": "Earth", "name": "Terra"})
        assert server.names("Sol System")["names"]["Earth"] == {"name": "Terra", "source": "user"}
        assert server.star_names()["names"] == {record.code: "Angeline"}  # planets never title a system
        server.set_name("Sol", {"body": "Sol", "name": "Helios"})
        assert server.star_names()["names"] == {record.code: "Angeline", "Sol System": "Helios"}
        with pytest.raises(ValueError):
            server.set_name(record.code, {"body": star, "name": "Angeline", "set_children": "yes"})
    finally:
        _close(server)


@pytest.mark.slow
def test_real_star_aliases_use_the_permanent_code_for_names(isolated_atlas):
    server = GalaxyServer(1, no_refresh=True)
    try:
        model = server.system("Proxima Centauri")
        assert model["name"] == "Proxima Centauri"
        state = server.names("Proxima Centauri")
        assert state["system"] == "HIP 70890"
        assert state["names"]["Proxima Centauri"]["name"] == "Proxima Centauri"
        server.set_name("Proxima Centauri", {"body": "Proxima Centauri", "name": "Nearest Star"})
        assert server.star_names()["names"]["HIP 70890"] == "Nearest Star"
    finally:
        _close(server)