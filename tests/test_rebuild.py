"""Regression tests for rebuilding an atlas without changing its discovered set."""

import gc
import json
import sqlite3

from galactic.atlas import MODEL_VERSION, Atlas, ensure_built, nearby_sectors
from galactic.galaxy import MILKY_WAY
from galactic.generate import generate_system_for
from galactic.migrations import register
from galactic.rebuild import check, rebuild
from galactic.stars import (
    _procedural_sector_stars, replacement_for, sector_of, sector_stars, sun_position_pc,
)


def test_rebuild_preserves_codes_refreshes_version_and_bodies(tmp_path):
    path = tmp_path / "atlas.sqlite"
    atlas = Atlas(path)
    records = [
        record
        for _, stars in nearby_sectors(sun_position_pc(), 4, MILKY_WAY)
        for _, record in stars
        if not record.remnant
    ][:3]
    codes = {record.code for record in records}
    ensure_built(atlas, records)
    atlas.db.execute("INSERT INTO feature_counts VALUES ('stale-feature', 99)")
    atlas.db.execute("UPDATE meta SET value = 'stale' WHERE key = 'model_version'")
    atlas.db.commit()
    atlas.db.close()
    del atlas
    gc.collect()

    assert rebuild(path, workers=1) == (len(codes), 0)
    with sqlite3.connect(path) as db:
        assert {row[0] for row in db.execute("SELECT code FROM systems")} == codes
        assert db.execute("SELECT value FROM meta WHERE key = 'model_version'").fetchone()[0] == MODEL_VERSION
        assert db.execute("SELECT COUNT(*) FROM bodies").fetchone()[0] > 0
        assert db.execute("SELECT COUNT(*) FROM feature_counts").fetchone()[0] == 0


def _built(tmp_path):
    path = tmp_path / "compact.sqlite"
    atlas = Atlas(path)
    record = next(record for _, stars in nearby_sectors(sun_position_pc(), 4, MILKY_WAY)
                  for _, record in stars if not record.remnant)
    ensure_built(atlas, [record])
    return path, record


def test_compact_roundtrip_and_legacy_model_read(tmp_path):
    path, record = _built(tmp_path)
    with Atlas(path) as atlas:
        expected = atlas.model(record.code)
        blob = atlas.db.execute("SELECT model FROM systems WHERE code=?", (record.code,)).fetchone()[0]
        atlas.db.execute("UPDATE systems SET model=? WHERE code=?", (json.dumps(expected), record.code))
        atlas.db.commit()
        assert atlas.model(record.code) == expected
        assert isinstance(blob, bytes)


def test_version_change_keeps_rows_and_check_stamps_or_refuses(tmp_path):
    path, record = _built(tmp_path)
    with Atlas(path) as atlas:
        atlas.db.execute("UPDATE systems SET model_version=NULL")
        atlas.db.commit()
    assert check(path, 1)
    with Atlas(path) as atlas:
        atlas.db.execute("UPDATE systems SET model_version=NULL, model=?",
                         (json.dumps({"name": "changed"}),))
        atlas.db.commit()
    assert not check(path, 1)
    with sqlite3.connect(path) as db:
        assert db.execute("SELECT model_version FROM systems").fetchone()[0] is None


def test_migrate_applies_and_rolls_back_on_mismatch(tmp_path):
    path, record = _built(tmp_path)

    @register("identity-test")
    def identity(model):
        return model

    with Atlas(path) as atlas:
        atlas.db.execute("UPDATE systems SET model_version=NULL")
        atlas.db.commit()
    assert check(path, 1, "identity-test")
    with Atlas(path) as atlas:
        assert atlas.db.execute("SELECT model_version FROM systems").fetchone()[0] == MODEL_VERSION
        atlas.db.execute("UPDATE systems SET model_version=NULL")
        before = atlas.db.execute("SELECT model FROM systems").fetchone()[0]
        atlas.db.commit()

    @register("mismatch-test")
    def mismatch(model):
        model["name"] = "not generated"
        return model

    assert not check(path, 1, "mismatch-test")
    with sqlite3.connect(path) as db:
        assert db.execute("SELECT model_version FROM systems").fetchone()[0] is None
        assert db.execute("SELECT model FROM systems").fetchone()[0] == before


def test_in_place_rebuild_resumes_and_reports_committed_progress(tmp_path, monkeypatch, capsys):
    path = tmp_path / "resume.sqlite"
    atlas = Atlas(path)
    records = [r for _, stars in nearby_sectors(sun_position_pc(), 4, MILKY_WAY)
               for _, r in stars if not r.remnant][:3]
    ensure_built(atlas, records)
    atlas.db.execute("UPDATE systems SET model_version=NULL")
    atlas.db.commit()
    atlas.db.close()
    import galactic.rebuild as rebuild_module
    original = rebuild_module._build
    monkeypatch.setattr(rebuild_module, "_PROGRESS_INTERVAL", 0)
    calls = 0

    def interrupted(record):
        nonlocal calls
        calls += 1
        if calls > 1:
            rebuild_module.main(["--atlas", str(path), "--status"])
            assert "0/3 committed, 1 generated" in capsys.readouterr().out
            raise RuntimeError("interrupt")
        return original(record)

    monkeypatch.setattr(rebuild_module, "_build", interrupted)
    try:
        rebuild(path, workers=1)
    except RuntimeError:
        pass
    rebuild_module.main(["--atlas", str(path), "--status"])
    assert "regenerate: failed — 0/3 — RuntimeError: interrupt" in capsys.readouterr().out
    monkeypatch.setattr(rebuild_module, "_build", original)
    assert rebuild(path, workers=1, vacuum=True) == (len(records), 0)
    rebuild_module.main(["--atlas", str(path), "--status"])
    output = capsys.readouterr().out
    assert "scan: in progress — 3/3" in output
    assert "regenerate: in progress — 3/3" in output
    assert "vacuum: in progress" in output
    assert "finished: complete — 3/3 [checkpoint" in output
    assert not (tmp_path / "resume.sqlite.rebuild").exists()
    assert not (tmp_path / "resume.sqlite.bak").exists()
    with Atlas(path) as atlas:
        assert atlas.count() == len(records)
        assert atlas.db.execute("SELECT COUNT(*) FROM bodies").fetchone()[0] > 0


def test_rebuild_retires_replaced_codes_without_deleting_their_names(tmp_path):
    path = tmp_path / "replaced.sqlite"
    sector = sector_of(sun_position_pc())
    original = next(star for star in _procedural_sector_stars(sector) if not star.remnant)
    replacement = replacement_for(original.code)
    assert replacement is not None
    with Atlas(path) as atlas:
        atlas.store_model(original, generate_system_for(original))
        atlas.put_name(original.code, original.code, "Old Friend", "user")
        atlas.db.execute("UPDATE systems SET model_version=NULL")
        atlas.db.commit()
    assert rebuild(path, workers=1) == (0, 1)
    with Atlas(path) as atlas:
        assert atlas.model(original.code) is None
        assert atlas.replacement(original.code) == replacement.code
        assert atlas.given_names(original.code)[original.code] == ("Old Friend", "user")
        assert atlas.summary(original.code) == []


def test_rebuild_keeps_white_dwarf_systems(tmp_path):
    path = tmp_path / "remnant.sqlite"
    sun = sun_position_pc()
    sector = sector_of((sun[0] + 40, sun[1], sun[2]))
    remnant = next(star for star in sector_stars(sector) if star.remnant_kind == "white_dwarf")
    with Atlas(path) as atlas:
        atlas.store(remnant, [])
        atlas.db.commit()
    assert rebuild(path, workers=1) == (1, 0)
    with Atlas(path) as atlas:
        assert atlas.model(remnant.code)["star"]["spectral_class"] == "D"
        assert not atlas.is_stale(remnant.code)
