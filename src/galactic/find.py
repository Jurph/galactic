"""Find systems in the galaxy: the nearest matches for a preset, built on demand and cached in the atlas.

    uv run python -m galactic.find earth-like
    uv run python -m galactic.find magma --count 10 --radius-pc 60
    uv run python -m galactic.find interesting --radius-pc 30 --export prototypes/found.js
    uv run python -m galactic.find --list

Distances are from the Sun unless --near gives a star code ("GX 828+0+2-17") or galactocentric x,y,z in pc.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from .atlas import PRESETS, Atlas, Match, find
from .export import to_js
from .real_multiples import real_families
from .stars import ReplacedStar, StarLike, star_by_key

LY_PER_PC = 3.26156


def star_by_code(code: str) -> StarLike:
    try:
        record = star_by_key(code)
        if (family := real_families().get(record.code)) is not None and record.code != family.primary.code:
            raise ReplacedStar(record.code, family.primary)
        return record
    except (ValueError, IndexError) as error:
        raise SystemExit(str(error)) from error


def parse_near(text: str | None) -> tuple[float, float, float] | None:
    if not text or text.lower() == "sol":
        return None
    if "," not in text:
        try:
            r = star_by_code(text)
        except ReplacedStar as error:
            r = error.replacement
        return (r.x_pc, r.y_pc, r.z_pc)
    x, y, z = (float(v) for v in text.split(","))
    return (x, y, z)


def describe(match: Match, rank: int, ranked: bool) -> str:
    r, star = match.record, match.record.star()
    label = r.code if r.display_name == r.code else f"{r.display_name} [{r.code}]"
    head = (f"{rank:>2}. {label:<36} {match.distance_pc:6.1f} pc ({match.distance_pc * LY_PER_PC:5.0f} ly)  "
            f"{star.spectral_class} {star.temperature_k:5.0f} K, {r.age_gyr:4.1f} Gyr, [Fe/H] {r.metallicity_dex:+.2f}"
            + (f"  surprise {match.score:5.1f}" if ranked else ""))
    lines = [head]
    if match.notable:
        lines.append("      notable: " + ", ".join(match.notable))
    bodies = match.bodies[:3]  # ranked presets list the most surprising first
    for b in bodies:
        air = "airless" if b.atmosphere == "NONE" else f"{b.atmosphere} {b.pressure_bar:.3g} bar"
        extra = [f"ocean {b.ocean_fraction:.0%}" if b.ocean_fraction > 0.01 else "",
                 f"magma {b.melt_fraction:.0%}" if b.melt_fraction > 0.05 else "",
                 "rings" if b.ring_optical_depth >= 0.1 else "", b.origin or "" if b.kind == "moon" else ""]
        lines.append(f"      {b.name:<26} {b.kind} {b.type_code:<3} {b.radius_km:7.0f} km  {b.temperature_k:5.0f} K  {air}"
                     + "".join(f", {e}" for e in extra if e))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="galactic.find", description="Find systems in the galaxy.")
    parser.add_argument("preset", nargs="?", help="what to find (see --list)")
    parser.add_argument("--list", action="store_true", help="list the presets")
    parser.add_argument("--count", type=int, default=5)
    parser.add_argument("--radius-pc", type=float, default=None, help="search radius (default 100 pc; 30 for ranked)")
    parser.add_argument("--near", help="Sol (default), a star code, or galactocentric x,y,z in pc")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--atlas", type=Path, help="atlas file (default data/atlas-<galaxy>-<seed>.sqlite)")
    parser.add_argument("--export", type=Path, help="write the found systems as a viewer data file (like bodies.js)")
    args = parser.parse_args(argv)
    if args.list or not args.preset:
        for p in PRESETS.values():
            print(f"{p.name:<14} {p.description}")
        return
    if args.preset not in PRESETS:
        raise SystemExit(f"unknown preset {args.preset!r}; try --list")
    preset = PRESETS[args.preset]
    radius = args.radius_pc or (30.0 if preset.ranked else 100.0)
    atlas = Atlas(args.atlas)
    start, before = time.perf_counter(), atlas.count()
    with ProcessPoolExecutor(max_workers=args.workers) if args.workers > 1 else _NoPool() as pool:
        matches = find(preset, near=parse_near(args.near), count=args.count, radius_pc=radius, atlas=atlas,
                       pool=pool, progress=lambda s: print(f"\r  {s}", end="", file=sys.stderr, flush=True))
    print(file=sys.stderr)
    print(f"{preset.name}: {preset.description}")
    if not matches:
        print(f"  none within {radius:g} pc")
    for i, m in enumerate(matches, 1):
        print(describe(m, i, preset.ranked))
    built = atlas.count() - before
    print(f"({time.perf_counter() - start:.1f} s; {built} systems built, atlas holds {atlas.count()} at {atlas.path})")
    if args.export and matches:
        systems = tuple(generate_system_for(m.record) for m in matches)
        args.export.write_text(to_js(systems), encoding="utf-8")
        print(f"wrote {args.export}: {len(systems)} systems")


class _NoPool:
    """Stands in for a process pool when running single-process."""

    def __enter__(self) -> None:
        return None

    def __exit__(self, *exc: object) -> None:
        return None


if __name__ == "__main__":
    main()
