"""Regression tests for rebuilding an atlas without changing its discovered set."""

import gc
import sqlite3

from galactic.atlas import MODEL_VERSION, Atlas, ensure_built, nearby_sectors
from galactic.galaxy import MILKY_WAY
from galactic.rebuild import rebuild
from galactic.stars import sun_position_pc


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
