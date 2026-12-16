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
import zlib
from collections.abc import Callable, Iterable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

from .galaxy import MILKY_WAY, GalaxySpec
from .generate import generate_system_for
from .model import BELT_TYPES, Body, StarSystem
from .population import GRID_DIR, GRID_FILES
from .radiation import TABLE_DIR, TABLE_FILES
from .stellar_history import TRACKS, WHITE_DWARF_TRACKS
from .stars import M_SUN_KG, StarLike, sector_stars, sectors_by_distance, sun_position_pc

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
BODY_SCHEMA = """(
    system_code TEXT NOT NULL, name TEXT NOT NULL, kind TEXT NOT NULL, parent TEXT,
    type_code TEXT NOT NULL, atmosphere TEXT NOT NULL, gravity_g REAL NOT NULL,
    temperature_k REAL NOT NULL, ocean_fraction REAL NOT NULL, ice_fraction REAL NOT NULL,
    biosphere INTEGER NOT NULL, has_rings INTEGER NOT NULL, PRIMARY KEY (system_code, name))"""

BODY_INDEX_VERSION = "biosphere-v1"

SCHEMA = f"""
CREATE TABLE IF NOT EXISTS systems (
    code TEXT PRIMARY KEY, x REAL, y REAL, z REAL, star_class TEXT, temperature_k REAL,
    mass_solar REAL, age_gyr REAL, metallicity_dex REAL, bodies TEXT NOT NULL, model BLOB,
    name TEXT, age_years REAL, model_version TEXT, replaced_by TEXT);
CREATE TABLE IF NOT EXISTS feature_counts (feature TEXT PRIMARY KEY, count INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS bodies {BODY_SCHEMA};
CREATE TABLE IF NOT EXISTS biosphere_bodies {BODY_SCHEMA};
CREATE INDEX IF NOT EXISTS bodies_gravity ON bodies(gravity_g);
CREATE INDEX IF NOT EXISTS bodies_atmosphere ON bodies(atmosphere);
CREATE INDEX IF NOT EXISTS bodies_temperature ON bodies(temperature_k);
CREATE INDEX IF NOT EXISTS bodies_water ON bodies(ocean_fraction, ice_fraction);
-- Given names (galactic.names). Never written by generation or rebuilds; rows outlive model changes.
CREATE TABLE IF NOT EXISTS names (
    system_code TEXT NOT NULL, body TEXT NOT NULL, name TEXT NOT NULL,
    source TEXT NOT NULL CHECK (source IN ('user', 'procedural')), updated_at TEXT NOT NULL,
    PRIMARY KEY (system_code, body));
"""

INSERT_BODIES = """INSERT INTO {table}
    (system_code, name, kind, parent, type_code, atmosphere, gravity_g, temperature_k,
     ocean_fraction, ice_fraction, biosphere, has_rings) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)"""


def _compact(value):
    if isinstance(value, float):
        return float(format(value, ".7g"))
    if isinstance(value, dict):
        return {k: _compact(v) for k, v in value.items() if k != "profile_deg"}
    if isinstance(value, (list, tuple)):
        return [_compact(v) for v in value]
    return value


def encode_model(system: object) -> bytes:
    """Canonical, compact on-disk representation of a generated model."""
    payload = _compact(asdict(system) if not isinstance(system, dict) else system)
    return zlib.compress(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode(), 6)


def decode_model(blob) -> dict:
    """Decode both compressed BLOBs and pre-compression legacy JSON rows."""
    if isinstance(blob, memoryview):
        blob = blob.tobytes()
    if isinstance(blob, bytes):
        try:
            blob = zlib.decompress(blob)
        except zlib.error:
            pass
    if isinstance(blob, bytes):
        blob = blob.decode()
    payload = json.loads(blob)
    for planet in payload.get("planets", []):
        for body in (planet, *planet.get("moons", [])):
            climate = body.get("climate")
            if climate is not None and "profile_deg" not in climate:
                n = len(climate.get("profile_k", ()))
                endpoint = 180.0 if climate.get("profile_axis") == "stellar_angle" else 90.0
                climate["profile_deg"] = [endpoint * i / (n - 1) for i in range(n)] if n > 1 else ([0.0] if n else [])
    return payload


def body_rows(system: dict, system_code: str | None = None) -> tuple[list[tuple], list[tuple]]:
    """Derive base finder rows and sparse biosphere replacements from a saved system."""
    code = system_code or system.get("code") or system["name"]
    rows, biospheres = [], []
    for planet in system.get("planets", []):
        for body in (planet, *planet.get("moons", [])):
            if body["type_code"] in BELT_TYPES:  # belt placeholder, not a world
                continue
            rows.append(_body_row(code, body, body))
            if body is planet and (living := planet.get("with_life")) is not None:
                biospheres.append(_body_row(code, planet, living))
    return rows, biospheres


def _body_row(code: str, body: dict, state: dict) -> tuple:
    atmosphere = state.get("atmosphere") or {}
    climate = state.get("climate") or {}
    surface = state.get("surface") or {}
    return (
        code, body["name"], body["kind"], body.get("parent"),
        state["type_code"], atmosphere.get("kind", "NONE"),
        state["surface_gravity_m_s2"] / 9.80665,
        climate.get("surface_temperature_k", state.get("equilibrium_temperature_k", 0.0)),
        climate.get("ocean_fraction", 0.0), climate.get("ice_cover_fraction", 0.0),
        int(bool(surface.get("biosphere", False))),
        int(body.get("rings") is not None),  # rings belong to the planet in both views
    )

def default_path(spec: GalaxySpec = MILKY_WAY) -> Path:
    slug = re.sub(r"[^a-z0-9]+", "-", spec.name.lower()).strip("-")
    return DATA_DIR / f"atlas-{slug}-{spec.seed}.sqlite"


def model_inputs() -> list[Path]:
    """Files whose bytes determine generated physical models: generator code, occurrence grids and
    catalog tables."""
    package = Path(__file__).parent
    code = ("generate.py", "procgen.py", "atmospheres.py", "belts.py", "bombardment.py", "climate.py",
            "galaxy.py", "history.py", "model.py", "orbits.py", "stars.py", "surface.py", "population.py",
            "volatiles.py", "energy_balance.py", "radiation.py", "reflectance.py", "stellar_history.py")
    return ([package / name for name in code] + [GRID_DIR / name for name in GRID_FILES]
            + [TABLE_DIR / name for name in TABLE_FILES] + [TRACKS, WHITE_DWARF_TRACKS]
            + [DATA_DIR / name for name in ("real-stars.csv", "real-planets.csv")])


def model_version() -> str:
    """Hash the model inputs; any change makes every stored system stale."""
    digest = hashlib.sha1()
    for path in model_inputs():
        digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


MODEL_VERSION = model_version()


class Atlas:
    """Summaries of every system built so far, keyed by star code."""

    def __init__(self, path: Path | str | None = None, spec: GalaxySpec = MILKY_WAY):
        self.spec = spec
        self.path = Path(path) if path else default_path(spec)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, timeout=30)
        self.db.execute("PRAGMA busy_timeout=30000")
        self.db.executescript(SCHEMA)
        columns = {row[1] for row in self.db.execute("PRAGMA table_info(systems)")}
        for name, definition in (
            ("model", "BLOB"), ("name", "TEXT"), ("age_years", "REAL"),
            ("model_version", "TEXT"), ("replaced_by", "TEXT"),
        ):
            if name not in columns:
                self.db.execute(f"ALTER TABLE systems ADD COLUMN {name} {definition}")
        if self._body_index_needs_rebuild():
            # Extend the finder index from saved models, without rerunning generation.
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                if self._body_index_needs_rebuild():
                    if not self._body_index_has_rings():
                        self.db.execute("ALTER TABLE bodies ADD COLUMN has_rings INTEGER NOT NULL DEFAULT 0")
                    self.reindex_bodies()
        stored = self.db.execute("SELECT value FROM meta WHERE key='model_version'").fetchone()
        if stored != (MODEL_VERSION,):
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                stored = self.db.execute("SELECT value FROM meta WHERE key='model_version'").fetchone()
                if stored != (MODEL_VERSION,):
                    if stored:
                        self.db.execute("UPDATE systems SET model_version=NULL")
                    self.db.execute("INSERT OR REPLACE INTO meta VALUES ('model_version', ?)", (MODEL_VERSION,))

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.db.close()
    def _body_index_has_rings(self) -> bool:
        return any(row[1] == "has_rings" for row in self.db.execute("PRAGMA table_info(bodies)"))

    def _body_index_needs_rebuild(self) -> bool:
        version = self.db.execute("SELECT value FROM meta WHERE key='body_index_version'").fetchone()
        return version != (BODY_INDEX_VERSION,) or not self._body_index_has_rings()

    def _insert_body_rows(self, bodies: list[tuple], biospheres: list[tuple]) -> None:
        self.db.executemany(INSERT_BODIES.format(table="bodies"), bodies)
        if biospheres:
            self.db.executemany(INSERT_BODIES.format(table="biosphere_bodies"), biospheres)

    def _delete_body_rows(self, code: str) -> None:
        self.db.execute("DELETE FROM bodies WHERE system_code = ?", (code,))
        self.db.execute("DELETE FROM biosphere_bodies WHERE system_code = ?", (code,))

    def reindex_bodies(self) -> int:
        """Rebuild the body finder index from cached model JSON."""
        self.db.execute("DELETE FROM bodies")
        self.db.execute("DELETE FROM biosphere_bodies")
        total = 0
        for code, payload in self.db.execute("SELECT code, model FROM systems WHERE model IS NOT NULL"):
            rows, biospheres = body_rows(decode_model(payload), code)
            self._insert_body_rows(rows, biospheres)
            total += len(rows)
        self.db.execute("INSERT OR REPLACE INTO meta VALUES ('body_index_version', ?)", (BODY_INDEX_VERSION,))
        self.db.commit()
        return total

    def is_stale(self, code: str) -> bool:
        row = self.db.execute("SELECT model_version FROM systems WHERE code = ?", (code,)).fetchone()
        return row is not None and row[0] != MODEL_VERSION

    def stale_codes(self) -> list[str]:
        return [r[0] for r in self.db.execute(
            "SELECT code FROM systems WHERE model_version IS NULL OR model_version != ? ORDER BY code", (MODEL_VERSION,))]

    def model(self, code: str) -> dict | None:
        row = self.db.execute("SELECT model FROM systems WHERE code = ?", (code,)).fetchone()
        return decode_model(row[0]) if row and row[0] else None

    def replacement(self, code: str) -> str | None:
        row = self.db.execute("SELECT replaced_by FROM systems WHERE code = ?", (code,)).fetchone()
        return row[0] if row else None

    def mark_replaced(self, code: str, replacement: str) -> None:
        """Retire a generated atlas row while retaining its code and user-given names."""
        self.db.execute(
            """UPDATE systems SET bodies='[]', model=NULL, model_version=?, replaced_by=?
               WHERE code=?""",
            (MODEL_VERSION, replacement, code),
        )
        self._delete_body_rows(code)

    def mark_retired(self, code: str) -> None:
        """Retire a cached system whose star is no longer eligible for planetary generation."""
        self.db.execute(
            """UPDATE systems SET bodies='[]', model=NULL, model_version=?, replaced_by=NULL
               WHERE code=?""",
            (MODEL_VERSION, code),
        )
        self._delete_body_rows(code)

    def systems(self) -> list[dict]:
        """Compact library metadata derived from persisted body summaries.

        Keep this endpoint independent of the full model JSON: the browser only
        needs sorting/filtering facts, and listing systems must never deserialize
        or fetch a complete generated model.
        """
        rows = []
        sun = sun_position_pc(self.spec)
        for code, name, display_name, spectral_class, age_years, metallicity_dex, x, y, z, bodies_json in self.db.execute(
            """SELECT s.code, COALESCE(s.name, json_extract(s.model, '$.name')), n.name, s.star_class,
                      COALESCE(s.age_years, json_extract(s.model, '$.age_years')), s.metallicity_dex, s.x, s.y, s.z, s.bodies
               FROM systems s LEFT JOIN names n
                 ON n.system_code = s.code AND n.body = COALESCE(s.name, s.code)
               WHERE s.model IS NOT NULL ORDER BY s.code"""
        ):
            bodies = [BodySummary(**body) for body in json.loads(bodies_json or "[]")]
            counted = [body for body in bodies if body.type_code not in BELT_TYPES]
            solid = [body for body in counted if body.solid]
            habitable = sum(PRESETS["habitable"].match(body) for body in solid)
            asteroid_belt = any(body.type_code == "AB" for body in bodies)  # inner, asteroid-type belts only
            opaque_rings = any(body.ring_optical_depth >= 0.1 for body in counted)
            captured_moons = any(body.kind == "moon" and body.origin == "captured" for body in counted)
            molten_worlds = any(body.melt_fraction > 0.05 for body in counted)
            rows.append({
                "code": code, "name": name, "display_name": display_name or name, "spectral_class": spectral_class,
                "planet_count": sum(body.kind == "planet" for body in counted),
                "total_bodies": len(counted), "variety": len({body.type_code for body in counted}),
                "habitable_worlds": habitable, "asteroid_belt": asteroid_belt,
                "opaque_rings": opaque_rings, "captured_moons": captured_moons,
                "molten_worlds": molten_worlds, "age_years": age_years,
                "metallicity_dex": metallicity_dex, "distance_pc": math.dist((x, y, z), sun),
            })
        return rows

    def store_model(self, record: StarLike, system: object, bodies: list[BodySummary] | None = None) -> None:
        self.store(record, bodies if bodies is not None else summarize(system), system=system)

    def summary(self, code: str) -> list[BodySummary] | None:
        row = self.db.execute("SELECT bodies FROM systems WHERE code = ?", (code,)).fetchone()
        return [BodySummary(**b) for b in json.loads(row[0])] if row else None

    def cached_records(self, center: tuple[float, float, float], radius: float) -> list[dict]:
        """Metadata for already-built systems in a bounded radius, without generation."""
        rows = []
        cx, cy, cz = center
        for code, name, x, y, z, star_class, temperature, mass, age, feh in self.db.execute(
            "SELECT code,COALESCE(name,code),x,y,z,star_class,temperature_k,mass_solar,age_gyr,metallicity_dex "
            "FROM systems WHERE model IS NOT NULL AND x BETWEEN ? AND ? AND y BETWEEN ? AND ? "
            "AND z BETWEEN ? AND ?",
            (cx - radius, cx + radius, cy - radius, cy + radius, cz - radius, cz + radius),
        ):
            distance = math.dist((x, y, z), center)
            if distance <= radius:
                rows.append({"code": code, "name": name, "x": x, "y": y, "z": z, "distance_pc": distance,
                             "class": star_class, "teff": round(temperature), "mass": mass,
                             "age": age, "feh": feh})
        return rows

    def store(self, record: StarLike, bodies: list[BodySummary], system: object | None = None) -> None:
        self.insert(prepare(record, bodies, system))

    def insert(self, prepared: Prepared) -> None:
        """Write a prepared system (built and encoded elsewhere, e.g. in a pool worker)."""
        self.db.execute(
            """INSERT OR REPLACE INTO systems
               (code,x,y,z,star_class,temperature_k,mass_solar,age_gyr,metallicity_dex,bodies,model,name,
                age_years,model_version,replaced_by)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL)""", prepared.row)
        self._delete_body_rows(prepared.code)
        self._insert_body_rows(prepared.body_rows, prepared.biosphere_rows)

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

    def given_names(self, system_code: str) -> dict[str, tuple[str, str]]:
        """Given names in one system: generated body name -> (name, source)."""
        return {body: (name, source) for body, name, source in self.db.execute(
            "SELECT body, name, source FROM names WHERE system_code = ?", (system_code,))}

    def put_name(self, system_code: str, body: str, name: str, source: str) -> None:
        self.db.execute("INSERT OR REPLACE INTO names VALUES (?, ?, ?, ?, datetime('now'))",
                        (system_code, body, name, source))

    def clear_name(self, system_code: str, body: str) -> None:
        self.db.execute("DELETE FROM names WHERE system_code = ? AND body = ?", (system_code, body))

    def star_names(self, codes: list[str]) -> dict[str, str]:
        """Given names of the stars among `codes`, including catalog stars whose name differs from the code."""
        out = {}
        for start in range(0, len(codes), 500):
            chunk = codes[start:start + 500]
            out.update(self.db.execute(
                f"""SELECT n.system_code, n.name FROM names n
                    JOIN systems s ON s.code = n.system_code
                    WHERE n.body = COALESCE(s.name, s.code)
                    AND n.system_code IN ({','.join('?' * len(chunk))})""",
                chunk,
            ).fetchall())
        return out


@dataclass(frozen=True, slots=True)
class Prepared:
    """One system ready to write: generation, JSON and compression already done (in a worker)."""

    code: str
    bodies: list[BodySummary]
    row: tuple
    body_rows: list[tuple]
    biosphere_rows: list[tuple]


def prepare(record: StarLike, bodies: list[BodySummary], system: object | None = None) -> Prepared:
    star = record.star()
    payload = asdict(system) if system is not None and not isinstance(system, dict) else system
    model_blob = encode_model(payload) if payload is not None else None
    row = (record.code, record.x_pc, record.y_pc, record.z_pc, star.spectral_class, star.temperature_k,
           star.mass_kg / M_SUN_KG, record.age_gyr, record.metallicity_dex, json.dumps([asdict(b) for b in bodies]),
           model_blob, payload.get("name") if payload else None, payload.get("age_years") if payload else None,
           MODEL_VERSION if model_blob is not None else None)
    rows, biospheres = body_rows(payload, record.code) if payload is not None else ([], [])
    return Prepared(record.code, bodies, row, rows, biospheres)


def _build(record: StarLike) -> Prepared:
    """Worker: one system through the full cascade, encoded for storage (top level for a process pool)."""
    system = generate_system_for(record)
    return prepare(record, summarize(system), system)


def ensure_built(atlas: Atlas, records: list[StarLike], pool: ProcessPoolExecutor | None = None) -> dict[str, list[BodySummary]]:
    """Summaries for these stars, building (in the pool, if given) only the ones the atlas hasn't seen."""
    out = {r.code: s for r in records if (s := atlas.summary(r.code)) is not None}
    missing = [r for r in records if r.code not in out]
    if missing:
        built = list(pool.map(_build, missing)) if pool and len(missing) > 1 else [_build(r) for r in missing]
        for prepared in built:
            atlas.insert(prepared)
            out[prepared.code] = prepared.bodies
        atlas.db.commit()
    return out


def nearby_sectors(center: tuple[float, float, float], radius_pc: float,
                   spec: GalaxySpec) -> Iterable[tuple[float, list[tuple[float, StarLike]]]]:
    """Each sector's nearest distance and its stars within the search radius, nearest sectors first."""
    for sector_distance, sector in sectors_by_distance(center, radius_pc):
        stars = [(r.distance_pc(center), r) for r in sector_stars(sector, spec)]
        yield sector_distance, [(d, r) for d, r in stars if d <= radius_pc]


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
    star_ok: Callable[[StarLike], bool] = lambda r: True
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
    record: StarLike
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
    heap: list[tuple[float, str, StarLike]] = []
    sectors = iter(nearby_sectors(center, radius_pc, atlas.spec))
    next_sector: tuple[float, list[tuple[float, StarLike]]] | None = next(sectors, None)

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
