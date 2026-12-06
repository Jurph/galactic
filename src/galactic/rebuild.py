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
from .find import star_by_code


def _read_atlas(path: Path) -> list[str]:
    """Read discovered codes without opening Atlas."""
    with sqlite3.connect(path) as db:
        return [row[0] for row in db.execute("SELECT code FROM systems ORDER BY code")]


def rebuild(path: Path, workers: int | None = None) -> tuple[int, int]:
    """Rebuild *path* into a replacement file, returning (rebuilt, skipped)."""
    path = Path(path)
    if workers is not None and workers < 1:
        raise ValueError("workers must be positive")
    codes = _read_atlas(path)
    records = []
    skipped = 0
    for code in codes:
        try:
            records.append(star_by_code(code))
        except (SystemExit, ValueError, IndexError) as exc:
            skipped += 1
            print(f"skipping {code}: {exc}", file=sys.stderr)
    record_by_code = {record.code: record for record in records}

    temporary = path.with_name(path.name + ".rebuild")
    backup = path.with_name(path.name + ".bak")
    if temporary.exists():
        temporary.unlink()
    new_atlas = Atlas(temporary)
    try:
        new_atlas.db.commit()
        total = len(records)
        started = time.monotonic()
        completed = 0
        pool_workers = workers or max(1, (os.cpu_count() or 1) - 1)
        with ProcessPoolExecutor(max_workers=pool_workers) as pool:
            for code, bodies, system in pool.map(_build, records, chunksize=1):
                record = record_by_code[code]
                new_atlas.store_model(record, system, bodies)
                completed += 1
                if completed % 500 == 0 or completed == total:
                    elapsed = max(time.monotonic() - started, 1e-9)
                    rate = completed / elapsed
                    eta = (total - completed) / rate if rate else 0.0
                    print(f"rebuilt {completed}/{total} ({rate:.1f}/s, ETA {eta:.0f}s)", flush=True)
        new_atlas.db.commit()
    except BaseException:
        new_atlas.db.close()
        if temporary.exists():
            temporary.unlink()
        raise
    else:
        new_atlas.db.close()

    moved_old = False
    try:
        if backup.exists():
            backup.unlink()
        os.replace(path, backup)
        moved_old = True
        os.replace(temporary, path)
    except BaseException:
        if moved_old and not path.exists():
            os.replace(backup, path)
        # The rebuilt atlas is complete: keep it so a retry only has to swap files.
        print(f"swap failed; rebuilt atlas kept at {temporary}", file=sys.stderr)
        raise
    print(f"rebuild complete: {len(records)} systems ({skipped} skipped); backup: {backup}")
    return len(records), skipped


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="galactic.rebuild", description="Regenerate systems already in an atlas.")
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--atlas", type=Path, default=default_path())
    args = parser.parse_args(argv)
    rebuild(args.atlas, args.workers)


if __name__ == "__main__":
    main()
