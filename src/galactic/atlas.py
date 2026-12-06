"""The atlas: what has been found in the galaxy so far, and how to look for more.

Search is nearest-first. Sectors are visited in order of distance from a point; the cheap star layer
(stars.py) filters candidates; only those get the full cascade (~100 ms each, in parallel). Every system
built is summarized into a SQLite index, so nothing is built twice. The index is a cache: it can be deleted
and rebuilt from the galaxy seed.

Presets name what to look for. "interesting" ranks by surprise: each body's notable features (its kind of
world, its atmosphere, oceans, magma, rings, a moon's origin) score −log₂ of how often they occur among
bodies near the Sun, so rare combinations rise to the top.
"""

from __future__ import annotations

import hashlib
import heapq
import json
import math
import re
import sqlite3
from collections.abc import Callable, Iterable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

from .galaxy import MILKY_WAY, GalaxySpec
from .generate import generate_system_for
from .model import Body, StarSystem
from .stars import StarRecord, sector_stars, sectors_by_distance, sun_position_pc

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
BASELINE_SYSTEMS = 300  # systems nearest the Sun that set how common each feature is
BASELINE_RADIUS_PC = 25.0  # holds well over 300 main-sequence stars
NOTABLE_BELOW = 0.2  # features rarer than this count toward surprise
TOP_FEATURES = 5  # a system's surprise sums its rarest few distinct features
BATCH = 32


@dataclass(frozen=True, slots=True)
class BodySummary:
    """The searchable facts of one body."""

    name: str
    kind: str  # planet, moon
    parent: str | None
    type_code: str
    atmosphere: str
    pressure_bar: float
    temperature_k: float
    ocean_fraction: float
    melt_fraction: float
    biosphere: bool
    ring_optical_depth: float
    radius_km: float
    mass_earth: float
    origin: str | None
    retrograde: bool

    @property
    def solid(self) -> bool:
        return self.type_code not in ("GG", "IG")


def summarize_body(body: Body) -> BodySummary:
    return BodySummary(
        name=body.name, kind=body.kind, parent=body.parent, type_code=body.type_code,
        atmosphere=body.atmosphere.kind, pressure_bar=body.atmosphere.surface_pressure_bar,
        temperature_k=body.climate.surface_temperature_k, ocean_fraction=body.climate.ocean_fraction,
        melt_fraction=body.climate.melt_fraction, biosphere=bool(body.surface and body.surface.biosphere),
        ring_optical_depth=body.rings.optical_depth if body.rings else 0.0, radius_km=body.radius_km,
        mass_earth=body.mass_kg / 5.972e24, origin=body.origin, retrograde=body.orbit.inclination_deg > 90)


def summarize(system: StarSystem) -> list[BodySummary]:
    return [summarize_body(b) for p in system.planets for b in (p, *p.moons)]


def features(b: BodySummary) -> list[str]:
    """What makes a body notable, as tokens whose frequencies the baseline counts."""
    tokens = [f"{b.kind}:{b.type_code}:{b.atmosphere}"]
    if b.ocean_fraction > 0.01:
        tokens.append(f"ocean:{b.kind}")
    if b.melt_fraction > 0.05:
        tokens.append(f"magma:{b.kind}")
    if b.ring_optical_depth >= 0.1:
        tokens.append("massive_rings")
    if b.biosphere:
        tokens.append("biosphere")
    if b.kind == "moon":
        tokens.append(f"moon_origin:{b.origin}")
        if b.origin == "captured" and b.radius_km >= 600:
            tokens.append("captured_major_moon")
        if b.retrograde:
            tokens.append("retrograde_moon")
    return tokens


# ============================================================================
# The index
# ============================================================================
SCHEMA = """
CREATE TABLE IF NOT EXISTS systems (
    code TEXT PRIMARY KEY, x REAL, y REAL, z REAL, star_class TEXT, temperature_k REAL,
    mass_solar REAL, age_gyr REAL, metallicity_dex REAL, bodies TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS feature_counts (feature TEXT PRIMARY KEY, count INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""


def default_path(spec: GalaxySpec = MILKY_WAY) -> Path:
    slug = re.sub(r"[^a-z0-9]+", "-", spec.name.lower()).strip("-")
    return DATA_DIR / f"atlas-{slug}-{spec.seed}.sqlite"


def model_version() -> str:
    """A hash of the generator's source: any change to the physics invalidates cached summaries."""
    digest = hashlib.sha1()
    for source in sorted(Path(__file__).parent.glob("*.py")):
        digest.update(source.read_bytes())
    return digest.hexdigest()[:16]


class Atlas:
    """Summaries of every system built so far, keyed by star code."""

    def __init__(self, path: Path | str | None = None, spec: GalaxySpec = MILKY_WAY):
        self.spec = spec
        self.path = Path(path) if path else default_path(spec)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.executescript(SCHEMA)
        version = model_version()
        stored = self.db.execute("SELECT value FROM meta WHERE key = 'model_version'").fetchone()
        if not stored or stored[0] != version:  # built by different physics: start over
            self.db.executescript("DELETE FROM systems; DELETE FROM feature_counts; DELETE FROM meta;")
            self.db.execute("INSERT INTO meta VALUES ('model_version', ?)", (version,))
            self.db.commit()

    def summary(self, code: str) -> list[BodySummary] | None:
        row = self.db.execute("SELECT bodies FROM systems WHERE code = ?", (code,)).fetchone()
        return [BodySummary(**b) for b in json.loads(row[0])] if row else None

    def store(self, record: StarRecord, bodies: list[BodySummary]) -> None:
        star = record.star()
        self.db.execute(
            "INSERT OR REPLACE INTO systems VALUES (?,?,?,?,?,?,?,?,?,?)",
            (record.code, record.x_pc, record.y_pc, record.z_pc, star.spectral_class, star.temperature_k,
             record.mass_solar, record.age_gyr, record.metallicity_dex, json.dumps([asdict(b) for b in bodies])))

    def count(self) -> int:
        return self.db.execute("SELECT COUNT(*) FROM systems").fetchone()[0]

    def baseline(self) -> tuple[dict[str, int], int] | None:
        total = self.db.execute("SELECT value FROM meta WHERE key = 'baseline_bodies'").fetchone()
        if not total:
            return None
        return dict(self.db.execute("SELECT feature, count FROM feature_counts")), int(total[0])

    def set_baseline(self, counts: dict[str, int], total: int) -> None:
        self.db.execute("DELETE FROM feature_counts")
        self.db.executemany("INSERT INTO feature_counts VALUES (?, ?)", counts.items())
        self.db.execute("INSERT OR REPLACE INTO meta VALUES ('baseline_bodies', ?)", (str(total),))
        self.db.commit()


def _build(record: StarRecord) -> tuple[str, list[BodySummary]]:
    """Worker: one system through the full cascade (top level so a process pool can run it)."""
    return record.code, summarize(generate_system_for(record))


def ensure_built(atlas: Atlas, records: list[StarRecord], pool: ProcessPoolExecutor | None = None) -> dict[str, list[BodySummary]]:
    """Summaries for these stars, building (in the pool, if given) only the ones the atlas hasn't seen."""
    out = {r.code: s for r in records if (s := atlas.summary(r.code)) is not None}
    missing = [r for r in records if r.code not in out]
    if missing:
        built = list(pool.map(_build, missing)) if pool and len(missing) > 1 else [_build(r) for r in missing]
        by_code = {r.code: r for r in missing}
        for code, bodies in built:
            atlas.store(by_code[code], bodies)
            out[code] = bodies
        atlas.db.commit()
    return out


def nearby_sectors(center: tuple[float, float, float], radius_pc: float,
                   spec: GalaxySpec) -> Iterable[tuple[float, list[tuple[float, StarRecord]]]]:
    """(sector's nearest distance, its main-sequence stars within radius_pc with their distances), nearest
    sectors first."""
    for sector_distance, sector in sectors_by_distance(center, radius_pc):
        stars = [(r.distance_pc(center), r) for r in sector_stars(sector, spec)]
        yield sector_distance, [(d, r) for d, r in stars if d <= radius_pc and not r.remnant]


def ensure_baseline(atlas: Atlas, pool: ProcessPoolExecutor | None = None) -> tuple[dict[str, int], int]:
    """Feature frequencies among the systems nearest the Sun (built once, kept in the atlas)."""
    known = atlas.baseline()
    if known:
        return known
    records = [dr for _, stars in nearby_sectors(sun_position_pc(atlas.spec), BASELINE_RADIUS_PC, atlas.spec)
               for dr in stars]
    records.sort(key=lambda dr: dr[0])
    summaries = ensure_built(atlas, [r for _, r in records[:BASELINE_SYSTEMS]], pool)
    counts: dict[str, int] = {}
    total = 0
    for bodies in summaries.values():
        for b in bodies:
            total += 1
            for token in set(features(b)):
                counts[token] = counts.get(token, 0) + 1
    atlas.set_baseline(counts, total)
    return counts, total


def token_surprise(token: str, baseline: tuple[dict[str, int], int]) -> float:
    """−log₂ of how often a feature occurs, for rare features only (common ones say nothing)."""
    counts, total = baseline
    p = (counts.get(token, 0) + 1) / (total + 2)
    return -math.log2(p) if p < NOTABLE_BELOW else 0.0


def surprise(b: BodySummary, baseline: tuple[dict[str, int], int]) -> float:
    return sum(token_surprise(t, baseline) for t in features(b))


def notable(bodies: list[BodySummary], baseline: tuple[dict[str, int], int]) -> list[tuple[str, float]]:
    """The system's rarest distinct features, rarest first."""
    scored = [(t, token_surprise(t, baseline)) for t in {t for b in bodies for t in features(b)}]
    return sorted((ts for ts in scored if ts[1] > 0), key=lambda ts: -ts[1])[:TOP_FEATURES]


def system_surprise(bodies: list[BodySummary], baseline: tuple[dict[str, int], int]) -> float:
    """The sum over the system's few rarest distinct features: peaks of rarity, not breadth (a giant with
    thirty moons would otherwise win on sheer count), and a feature counts once however often it recurs."""
    return sum(s for _, s in notable(bodies, baseline))


# ============================================================================
# Presets
# ============================================================================
@dataclass(frozen=True)
class Preset:
    name: str
    description: str
    match: Callable[[BodySummary], bool]
    star_ok: Callable[[StarRecord], bool] = lambda r: True
    ranked: bool = False  # rank by surprise within the radius instead of stopping at the nearest matches


def _earth_like(b: BodySummary) -> bool:
    return (b.kind == "planet" and b.type_code in ("TE", "SE") and b.atmosphere == "N2_O2"
            and b.ocean_fraction >= 0.1 and 255 <= b.temperature_k <= 320)


PRESETS = {p.name: p for p in (
    Preset("earth-like", "rocky planet with nitrogen–oxygen air, open oceans and a temperate climate",
           _earth_like, star_ok=lambda r: r.age_gyr >= 1.5),
    Preset("habitable", "any planet or moon with liquid water on its surface",
           lambda b: b.solid and b.ocean_fraction > 0.01),
    Preset("magma", "a world with molten rock on its surface", lambda b: b.melt_fraction > 0.05),
    Preset("ringed-giant", "a giant planet with massive (opaque) rings",
           lambda b: b.kind == "planet" and not b.solid and b.ring_optical_depth >= 0.1),
    Preset("triton", "a large moon captured on a retrograde orbit",
           lambda b: b.kind == "moon" and b.origin == "captured" and b.radius_km >= 600 and b.retrograde),
    Preset("oxygen-desert", "a dry world under tens of bars of abiotic oxygen (lost oceans)",
           lambda b: b.atmosphere == "O2"),
    Preset("interesting", "systems ranked by how rare their worlds are", lambda b: True, ranked=True),
)}


@dataclass(frozen=True)
class Match:
    record: StarRecord
    distance_pc: float
    bodies: tuple[BodySummary, ...]  # the bodies that matched (all, for ranked presets)
    score: float
    notable: tuple[str, ...] = ()  # ranked presets: the system's rarest features


def find(preset: Preset, *, near: tuple[float, float, float] | None = None, count: int = 5, radius_pc: float = 100.0,
         atlas: Atlas | None = None, pool: ProcessPoolExecutor | None = None,
         progress: Callable[[str], None] = lambda s: None) -> list[Match]:
    """Nearest systems matching a preset (or, for ranked presets, the most surprising within the radius).
    Pass a process pool to build systems in parallel."""
    atlas = atlas or Atlas()
    center = near or sun_position_pc(atlas.spec)
    baseline = ensure_baseline(atlas, pool) if preset.ranked else None
    matches: list[Match] = []
    examined = 0
    # Stars wait in a heap by distance. One is safe to judge once it's nearer than every unvisited sector,
    # so judging safe stars in heap order visits them nearest-first and the first N matches are the N nearest.
    heap: list[tuple[float, str, StarRecord]] = []
    sectors = iter(nearby_sectors(center, radius_pc, atlas.spec))
    next_sector: tuple[float, list[tuple[float, StarRecord]]] | None = next(sectors, None)

    def safe() -> bool:
        return bool(heap) and (next_sector is None or heap[0][0] <= next_sector[0])

    while heap or next_sector is not None:
        while next_sector is not None and not safe():
            for d, r in next_sector[1]:
                if preset.star_ok(r):
                    heapq.heappush(heap, (d, r.code, r))
            next_sector = next(sectors, None)
        batch = []
        while safe() and len(batch) < BATCH:
            d, _, r = heapq.heappop(heap)
            batch.append((d, r))
        if not batch:
            continue
        summaries = ensure_built(atlas, [r for _, r in batch], pool)
        for distance, record in batch:  # in distance order
            bodies = summaries[record.code]
            hits = tuple(b for b in bodies if preset.match(b))
            if hits:
                score = system_surprise(bodies, baseline) if baseline else 0.0
                notes = tuple(t for t, _ in notable(bodies, baseline)) if baseline else ()
                if baseline:  # show what makes it interesting, rarest first
                    hits = tuple(sorted(hits, key=lambda b: -surprise(b, baseline)))
                matches.append(Match(record, distance, hits, score, notes))
        examined += len(batch)
        progress(f"{examined} systems examined, {len(matches)} matches")
        if not preset.ranked and len(matches) >= count:
            break
    if preset.ranked:
        return sorted(matches, key=lambda m: -m.score)[:count]
    return matches[:count]
