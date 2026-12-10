"""Regenerate the systems already discovered in an atlas."""

from __future__ import annotations

import argparse
import os
import sqlite3
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from .atlas import Atlas, _build, default_path
from .generate import generate_system_for
from .find import star_by_code
from .stars import ReplacedStar

def _read_atlas(path: Path) -> list[str]:
    with sqlite3.connect(path) as db:
        return [row[0] for row in db.execute("SELECT code FROM systems ORDER BY code")]


def _records(path: Path):
    records = []
    replacements = []
    retired = []
    for code in _read_atlas(path):
        try:
            record = star_by_code(code)
            if record.remnant:
                retired.append(code)
            else:
                records.append(record)
        except ReplacedStar as exc:
            replacements.append((code, exc.replacement.code))
        except (SystemExit, ValueError, IndexError) as exc:
            retired.append(code)
            print(f"retiring {code}: {exc}", file=sys.stderr)
    return records, replacements, retired


def rebuild(path: Path, workers: int | None = None, all_systems: bool = False, vacuum: bool = False) -> tuple[int, int]:
    """Refresh stale rows in place, preserving the discovered code set."""
    path = Path(path)
    with Atlas(path) as atlas:
        atlas.merge_catalogue_aliases()
    records, replacements, retired = _records(path)
    with Atlas(path) as atlas:
        for code, replacement in replacements:
            atlas.mark_replaced(code, replacement)
        for code in retired:
            atlas.mark_retired(code)
        atlas.db.commit()
        stale = set(atlas.stale_codes())
    records = [r for r in records if all_systems or r.code in stale]
    if not records:
        if vacuum:
            _vacuum(path)
        return 0, len(replacements) + len(retired)
    completed = 0
    with Atlas(path) as atlas:
        pool_workers = workers or max(1, (os.cpu_count() or 1) - 1)
        pool = ProcessPoolExecutor(max_workers=pool_workers) if pool_workers > 1 else None
        try:
            built = pool.map(_build, records, chunksize=4) if pool else map(_build, records)
            started = time.monotonic()
            for prepared in built:
                atlas.insert(prepared)
                completed += 1
                if completed % 50 == 0 or completed == len(records):
                    rate = completed / max(time.monotonic() - started, 1e-9)
                    eta = (len(records) - completed) / rate
                    atlas.db.commit()
                    print(f"rebuilt {completed}/{len(records)} ({rate:.1f}/s, ETA {eta:.0f}s)", flush=True)
            atlas.db.execute("DELETE FROM feature_counts")
            atlas.db.commit()
        finally:
            if pool:
                pool.shutdown()
    if vacuum:
        _vacuum(path)
    return completed, len(_read_atlas(path)) - len(records)


def _vacuum(path: Path) -> None:
    """Return freed pages to the disk (needs free space about the size of the compacted file)."""
    before = path.stat().st_size
    with sqlite3.connect(path) as db:
        db.execute("VACUUM")
    print(f"vacuum: {before / 2**20:.1f} MB -> {path.stat().st_size / 2**20:.1f} MB", flush=True)


def _first_difference(old, new, path: str = "") -> str | None:
    """Path of the first field that differs between two decoded models."""
    if isinstance(old, dict) and isinstance(new, dict):
        for key in sorted(old.keys() | new.keys()):
            if key not in old or key not in new:
                return f"{path}.{key}"
            if (found := _first_difference(old[key], new[key], f"{path}.{key}")) is not None:
                return found
        return None
    if isinstance(old, list) and isinstance(new, list):
        if len(old) != len(new):
            return f"{path}[len]"
        for i, (a, b) in enumerate(zip(old, new)):
            if (found := _first_difference(a, b, f"{path}[{i}]")) is not None:
                return found
        return None
    return None if old == new else path


def check(path: Path, sample: int = 200, migration=None) -> bool:
    import random
    from .atlas import MODEL_VERSION, decode_model, encode_model
    from .migrations import MIGRATIONS
    with Atlas(path) as atlas:
        stale = atlas.stale_codes()
        chosen = random.Random(0).sample(stale, min(sample, len(stale)))
        differences = []
        for code in chosen:
            record = star_by_code(code)
            generated = generate_system_for(record)
            old = atlas.db.execute("SELECT model FROM systems WHERE code=?", (code,)).fetchone()[0]
            old_model = decode_model(old) if old else None
            if migration:
                old_model = MIGRATIONS[migration](old_model) if old_model is not None else None
            if old_model is not None and encode_model(old_model) != encode_model(generated):
                differences.append((code, _first_difference(decode_model(encode_model(old_model)),
                                                             decode_model(encode_model(generated)))))
        if differences:
            print(f"{len(differences)} of {len(chosen)} sampled systems differ; nothing changed. First differing fields:")
            for code, field in differences[:5]:
                print(f"  {code}: {field}")
            return False
        if migration:
            for code in stale:
                row = atlas.db.execute("SELECT model FROM systems WHERE code=?", (code,)).fetchone()
                if row and row[0]:
                    model = MIGRATIONS[migration](decode_model(row[0]))
                    atlas.db.execute("UPDATE systems SET model=?, model_version=? WHERE code=?",
                                     (encode_model(model), MODEL_VERSION, code))
            atlas.db.commit()
        else:
            atlas.db.executemany("UPDATE systems SET model_version=? WHERE code=?", ((MODEL_VERSION, c) for c in stale))
            atlas.db.commit()
        print(f"all {len(chosen)} sampled systems identical; stamped {len(stale)} stale rows")
        return True


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="galactic.rebuild")
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--atlas", type=Path, default=default_path())
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--vacuum", action="store_true")
    parser.add_argument("--check", nargs="?", type=int, const=200)
    parser.add_argument("--migrate", metavar="NAME")
    args = parser.parse_args(argv)
    if args.check is not None or args.migrate:
        if not check(args.atlas, args.check or 200, args.migrate):
            raise SystemExit(1)
    else:
        rebuild(args.atlas, args.workers, args.all, args.vacuum)




if __name__ == "__main__":
    main()
