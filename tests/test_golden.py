"""Golden systems: refactors must not change what single-star systems generate.

Each fixture's full payload (`asdict(StarSystem)`) is stored gzipped in tests/golden/. The test
regenerates it and compares: strings, integers, booleans, list lengths and keys exactly (names, types,
counts and every random-stream outcome); floats to 1e-9 relative, so a rewrite that reorders arithmetic
passes while any change of physics fails. Re-record only when physics changes on purpose:

    python tests/test_golden.py --record
"""

from __future__ import annotations

import gzip
import json
import math
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable

import pytest

GOLDEN_DIR = Path(__file__).parent / "golden"
REL_TOL, ABS_TOL = 1e-9, 1e-12


def _catalog(name: str) -> Callable[[], Any]:
    def build():
        from galactic.catalog import load_catalog
        return next(system for system in load_catalog() if system.name == name)
    return build


def _procedural(seed: int, spectral_class: str) -> Callable[[], Any]:
    def build():
        from galactic.generate import generate_system
        return generate_system(seed, f"Golden {spectral_class}", spectral_class=spectral_class)
    return build


def _record(code: str) -> Callable[[], Any]:
    def build():
        from galactic.find import star_by_code
        from galactic.generate import generate_system_for
        return generate_system_for(star_by_code(code))
    return build


FIXTURES: dict[str, Callable[[], Any]] = {
    "sol": _catalog("Sol System"),
    "catalog-trappist-1": _catalog("TRAPPIST-1 System"),
    **{f"procedural-{cls.lower()}": _procedural(seed, cls)
       for seed, cls in ((101, "M"), (102, "K"), (103, "G"), (104, "F"), (105, "A"))},
    "sector-gx-829-3+1-55": _record("GX 829-3+1-55"),
    "proxima-centauri": _record("HIP 70890"),
    "sirius-a": _record("HIP 32349"),
    "sirius-b-white-dwarf": _record("Gaia DR3 2947050466531873024"),
    "epsilon-indi-b-brown-dwarf": _record("Gaia DR3 6412596012146801152"),
    "arcturus-giant": _record("HIP 69673"),
    "trappist-1": _record("Gaia DR3 2635476908753563008"),
    "gj-1221-white-dwarf": _record("Gaia DR3 1638979384378696704"),
    "gj-820-a": _record("HIP 104214"),
    "keid": _record("HIP 19849"),
}


def payload(system: Any) -> Any:
    return json.loads(json.dumps(asdict(system)))


def _path(fixture: str) -> Path:
    return GOLDEN_DIR / f"{fixture}.json.gz"


def differences(old: Any, new: Any, path: str = "$", ignore: frozenset[str] = frozenset(),
                limit: int = 20) -> list[str]:
    """Where `new` departs from `old`: keys and lengths exactly, floats within tolerance."""
    found: list[str] = []

    def walk(a: Any, b: Any, where: str) -> None:
        if len(found) >= limit:
            return
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(set(a) | set(b)):
                if key in ignore:
                    continue
                if key not in a or key not in b:
                    found.append(f"{where}.{key}: {'added' if key not in a else 'removed'}")
                else:
                    walk(a[key], b[key], f"{where}.{key}")
        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                found.append(f"{where}: length {len(a)} -> {len(b)}")
            for index, (x, y) in enumerate(zip(a, b)):
                walk(x, y, f"{where}[{index}]")
        elif isinstance(a, float) and isinstance(b, float):
            same = (math.isnan(a) and math.isnan(b)) or math.isclose(a, b, rel_tol=REL_TOL, abs_tol=ABS_TOL)
            if not same:
                found.append(f"{where}: {a!r} -> {b!r}")
        elif type(a) is not type(b) or a != b:
            found.append(f"{where}: {a!r} -> {b!r}")

    walk(old, new, path)
    return found


@pytest.mark.parametrize("fixture", sorted(FIXTURES))
def test_single_star_systems_regenerate_unchanged(fixture: str):
    expected = json.loads(gzip.decompress(_path(fixture).read_bytes()))
    changed = differences(expected, payload(FIXTURES[fixture]()))
    assert not changed, f"{fixture} changed:\n" + "\n".join(changed)


@pytest.mark.parametrize("fixture", sorted(FIXTURES))
def test_body_ids_are_unique_within_each_system(fixture: str):
    bodies = [body for planet in FIXTURES[fixture]().planets for body in (planet, *planet.moons)]
    ids = [body.id for body in bodies]
    assert all(ids) and len(set(ids)) == len(ids), sorted(ids)


def record() -> None:
    GOLDEN_DIR.mkdir(exist_ok=True)
    for fixture, build in sorted(FIXTURES.items()):
        text = json.dumps(payload(build()), sort_keys=True, separators=(",", ":"))
        _path(fixture).write_bytes(gzip.compress(text.encode(), mtime=0))
        print(f"recorded {fixture}")


if __name__ == "__main__":
    if sys.argv[1:] != ["--record"]:
        raise SystemExit(__doc__)
    record()
