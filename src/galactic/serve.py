"""A local server for the browser views: the pages, plus the galaxy as JSON on demand.

    uv run python -m galactic.serve            # then open http://127.0.0.1:8765/galaxy-view.html

By default a supervisor (supervise.py) runs the server as a child, restarts it when the generator
changes, and the server rebuilds stale atlas systems in the background whenever the API is idle.
`--no-refresh` serves directly: no watcher, no background rebuild.

The physics stays in Python; pages ask for what they need:
    GET /api/galaxy                        galaxy parameters, fitted arm paths, and gas portrait
    GET /api/stars?x=&y=&z=&r=             main-sequence stars within r pc (≤ 40) with atlas badges
    GET /api/system/<code>                 one system, built on demand (cached in the atlas)
    GET /api/discoveries                   saved matches only; no generation
    POST /api/discover                     bounded exploration; GET /api/jobs/<id> streams matches
    DELETE /api/jobs/<id>                  stop further generation, keeping completed discoveries
    POST /api/focus                       coalesce nearby-system prewarming around a chart position
    GET /api/systems                      metadata library of persisted full models
Everything else is a file from prototypes/. Standard library only.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import math
import heapq
import socket
import sys
import threading
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import asdict
from functools import lru_cache, partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from . import names as naming
from . import supervise
from .atlas import PRESETS, Atlas, Prepared, nearby_sectors, prepare, summarize, default_path, _build
from .catalog import load_catalog
from .find import star_by_code
from .galaxy import MILKY_WAY, arm_paths, gas_portrait, stellar_density
from .generate import generate_real_system, generate_system_for
from .multiplicity import component_count
from .real_multiples import real_families
from .stars import ReplacedStar, StarLike, real_star_by_key, sun_position_pc

PROTOTYPES = Path(__file__).resolve().parents[2] / "prototypes"
MAX_STAR_RADIUS_PC = 40.0
BADGE_PRESETS = ("earth-like", "habitable", "magma", "ringed-giant", "triton", "oxygen-desert")
BADGE_LABELS = {
    "earth-like": "temperate N₂/O₂ ocean world",
    "habitable": "liquid surface water (not evidence of life)",
    "magma": "molten surface",
    "ringed-giant": "opaque rings",
    "triton": "captured retrograde moon",
    "oxygen-desert": "abiotic oxygen",
}
REFRESH_IDLE_S = 3.0  # the background rebuild waits this long after the last API request


@lru_cache(maxsize=1)
def _catalog() -> dict[str, dict]:
    """Catalog systems (Sol, TRAPPIST-1, …) as payloads, by system name. Callers copy before handing out."""
    return {system.name: asdict(system) for system in load_catalog()}


@lru_cache(maxsize=1)
def _galaxy_payload() -> dict:
    size = 512
    gas, scale = gas_portrait(MILKY_WAY, size)
    return {
        "spec": asdict(MILKY_WAY), "sun_pc": sun_position_pc(MILKY_WAY),
        "arm_paths_kpc": arm_paths(MILKY_WAY),
        "gas_portrait": {"size": size, "r8": base64.b64encode(gas).decode("ascii"), "scale": scale},
    }


def _prepare_here(record: StarLike) -> Prepared:
    """`atlas._build` in this process, through this module's names (tests stub generation here)."""
    system = generate_system_for(record)
    return prepare(record, summarize(system), system)


class GalaxyServer:
    def __init__(self, workers: int, atlas_path=None, no_refresh: bool = False):
        self.pool = ProcessPoolExecutor(max_workers=workers) if workers > 1 else None
        self.jobs = ThreadPoolExecutor(max_workers=max(1, min(workers, 4)), thread_name_prefix="galactic-job")
        self.focus_jobs = ThreadPoolExecutor(max_workers=1, thread_name_prefix="galactic-focus")
        self._jobs: dict[str, dict] = {}
        self._jobs_lock = threading.Lock()
        self._db_lock = threading.Lock()
        self._next_job = 0
        self._focus_generation = 0
        self._focus_pending = None
        self._focus_running = False
        self.atlas_path = atlas_path
        self._refresh_batch = 4 * max(1, workers)
        self._last_request = time.monotonic()
        self._refresh_stop = threading.Event()
        with self._atlas() as atlas:
            legacy = naming.legacy_codes(atlas)
        if legacy:  # given names stored by generated name: re-key them before any request reads them
            payloads = {code: self._current_payload(code) for code in legacy}
            with self._db_lock, self._atlas() as atlas:
                naming.migrate_names(atlas, payloads)
        with self._atlas() as atlas:
            atlas.merge_catalogue_aliases()
        if not no_refresh:
            self._refresh_thread = threading.Thread(target=self._refresh_loop, daemon=True)
            self._refresh_thread.start()

    def touch(self):
        """Note API activity; the background rebuild yields to it."""
        self._last_request = time.monotonic()

    def _refresh_loop(self):
        """Keep the atlas on this process's generator: rebuild stale systems in batches while idle."""
        failed: set[str] = set()
        refreshed = 0
        delay = 1.0
        while not self._refresh_stop.wait(delay):
            delay = 1.0
            if time.monotonic() - self._last_request < REFRESH_IDLE_S:
                continue
            with self._atlas() as atlas:
                stale = [code for code in atlas.stale_codes() if code not in failed]
            if not stale:
                if refreshed:
                    with self._db_lock, self._atlas() as atlas:
                        atlas.db.execute("DELETE FROM feature_counts")  # rarity baseline came from old models
                        atlas.db.commit()
                    print(f"galactic: atlas current; refreshed {refreshed} systems", flush=True)
                    refreshed = 0
                continue
            if not refreshed:
                print(f"galactic: refreshing {len(stale)} stale systems in the background", flush=True)
            refreshed += self._refresh(stale[:self._refresh_batch], failed)
            delay = 0.0

    def _refresh(self, codes: list[str], failed: set[str]) -> int:
        """Rebuild these stale codes; retire stars that can no longer be built. Returns systems rebuilt."""
        records = []
        with self._db_lock, self._atlas() as atlas:
            for code in codes:
                try:
                    record = star_by_code(code)
                except ReplacedStar as error:
                    atlas.mark_replaced(code, error.replacement.code)
                    continue
                except (ValueError, IndexError, SystemExit):
                    atlas.mark_retired(code)
                    continue
                if record.remnant:
                    atlas.mark_retired(code)
                else:
                    records.append(record)
            atlas.db.commit()
        pending = [(record.code, self.pool.submit(_build, record).result if self.pool else partial(_prepare_here, record))
                   for record in records]
        built = []
        for code, result in pending:
            try:
                built.append(result())
            except Exception as error:  # one star's generator failure must not stall the rest
                failed.add(code)
                print(f"galactic: cannot refresh {code}: {error}", flush=True)
        with self._db_lock, self._atlas() as atlas:
            for prepared in built:
                atlas.insert(prepared)
            atlas.db.commit()
        return len(built)

    def stop(self):
        self._refresh_stop.set()
        if hasattr(self, "_refresh_thread"):
            self._refresh_thread.join(timeout=2)

    @contextmanager
    def _atlas(self):
        atlas = Atlas(self.atlas_path) if self.atlas_path is not None else Atlas()
        try:
            yield atlas
        finally:
            atlas.db.close()

    def galaxy(self) -> dict:
        return _galaxy_payload()

    def stars(self, center, radius):
        density = stellar_density(math.hypot(*center[:2]) / 1000, center[2])
        radius = min(radius, MAX_STAR_RADIUS_PC, 20 / max(1, density) ** (1 / 3))
        rows = []
        families = real_families()
        for _, stars in nearby_sectors(center, radius, MILKY_WAY):
            for _, r in stars:
                star = r.star()
                family = families.get(r.code)
                if family is not None:
                    star = family.environment.stars[0]
                    count = len(family.environment.stars)
                else:
                    count = 1 if star.source == "catalog" or r.remnant else component_count(r.seed, r.code, star)
                rows.append({"code": r.code, "name": r.display_name, "x": r.x_pc, "y": r.y_pc, "z": r.z_pc,
                             "class": star.spectral_class, "teff": round(star.temperature_k),
                             "lum": star.luminosity_solar, "mass": r.mass_solar, "age": r.age_gyr,
                             "feh": r.metallicity_dex, "rgb": star.chromaticity_rgb, "components": count})
        with self._atlas() as atlas:
            given = atlas.star_names([row["code"] for row in rows])
            for row in rows:
                if row["code"] in given:
                    row["name"] = given[row["code"]]
                summary = atlas.summary(row["code"])
                if summary is not None:
                    row["explored"] = True
                    row["badges"] = [p for p in BADGE_PRESETS if any(PRESETS[p].match(b) for b in summary)]
                    row["reasons"] = [BADGE_LABELS[p] for p in row["badges"]]
        return {"center": center, "radius": radius, "stars": rows}

    def system(self, code, body=None):
        self._last_request = time.monotonic()
        if code == "Sol":
            return deepcopy(_catalog()["Sol System"])
        original = real_star_by_key(code)
        with self._db_lock, self._atlas() as atlas:
            if replacement := atlas.replacement(code):
                code = replacement
            try:
                record = star_by_code(code)
            except ReplacedStar as error:
                atlas.mark_replaced(error.code, error.replacement.code)
                record = error.replacement
            code = record.code
            model = atlas.model(code)
            if model is None or atlas.is_stale(code):
                atlas.store_model(record, generate_system_for(record))
                model = atlas.model(code)
            atlas.db.commit()
        assert model is not None
        model["code"] = code
        if body and original is not None and (family := real_families().get(original.code)) is not None:
            # A URL may predate this merge and still name the body as it was in the standalone system.
            current = naming.entries(model)
            component = family.assignments[original.code]
            mapped = naming.component_key(component, body)
            companion = original.code != code
            entry = next((entry for entry in current if entry.name == body or
                          entry.key == (mapped if companion else body)), None)
            if entry is None and not any(entry.key == body for entry in current):
                legacy = asdict(generate_real_system(original, legacy=True))
                old_key = next((entry.key for entry in naming.entries(legacy) if entry.name == body), body)
                new_key = naming.component_key(component, old_key)
                entry = next((entry for entry in current if entry.key == new_key), None)
            model["requested_body"] = entry.name if entry else None
        return model

    def bodies(self, gravity_g=None, tolerance=0.15, atmosphere=None, water=None):
        if gravity_g is not None:
            gravity_g = float(gravity_g)
            tolerance = float(tolerance)
            if not math.isfinite(gravity_g) or gravity_g <= 0 or not math.isfinite(tolerance) or tolerance < 0:
                raise ValueError("gravity_g must be positive and tolerance must be nonnegative")
        if atmosphere is not None and atmosphere not in {"NONE", "CO2_THIN", "CO2_THICK", "N2_O2", "N2", "H2_HE", "N2_CH4", "SO2", "H2O"}:
            raise ValueError("unknown atmosphere")
        if water not in (None, "none", "liquid", "ice", "liquid_ice"):
            raise ValueError("water must be none, liquid, ice, or liquid_ice")
        clauses, args = [], []
        if gravity_g is not None:
            clauses.append("b.gravity_g BETWEEN ? AND ?")
            args.extend((gravity_g * (1 - tolerance), gravity_g * (1 + tolerance)))
        if atmosphere is not None:
            clauses.append("b.atmosphere = ?")
            args.append(atmosphere)
        if water == "none":
            clauses.append("b.ocean_fraction <= 0.01 AND b.ice_fraction <= 0.01")
        elif water == "liquid":
            clauses.append("b.ocean_fraction > 0.01")
        elif water == "ice":
            clauses.append("b.ice_fraction > 0.01")
        elif water == "liquid_ice":
            clauses.append("b.ocean_fraction > 0.01 AND b.ice_fraction > 0.01")
        where = " AND ".join(clauses) or "1"
        with self._atlas() as atlas:
            total = atlas.db.execute(f"SELECT COUNT(*) FROM bodies b WHERE {where}", args).fetchone()[0]
            sun = sun_position_pc(MILKY_WAY)
            rows = atlas.db.execute(
                f"""SELECT b.system_code,b.name,b.kind,b.parent,b.type_code,b.atmosphere,b.gravity_g,
                           b.temperature_k,b.ocean_fraction,b.ice_fraction,b.biosphere,
                           s.name,s.x,s.y,s.z
                    FROM bodies b JOIN systems s ON s.code=b.system_code
                    WHERE {where}
                    ORDER BY (s.x-?)*(s.x-?)+(s.y-?)*(s.y-?)+(s.z-?)*(s.z-?), b.system_code, b.name
                    LIMIT 250""", [*args, sun[0], sun[0], sun[1], sun[1], sun[2], sun[2]]).fetchall()
            shown = {}  # display names, only for systems someone has named
            for code in {row[0] for row in rows}:
                given = atlas.given_names(code)
                if given:
                    shown[code] = naming.resolve(atlas.model(code), given)
        result = []
        for row in rows:
            result.append(dict(zip(("system_code", "name", "kind", "parent", "type_code", "atmosphere",
                                    "gravity_g", "temperature_k", "ocean_fraction", "ice_fraction",
                                    "biosphere", "system_name", "x", "y", "z"), row)))
            result[-1]["biosphere"] = bool(result[-1]["biosphere"])
            result[-1]["distance_pc"] = math.dist((row[12], row[13], row[14]), sun)
            result[-1].pop("x"); result[-1].pop("y"); result[-1].pop("z")
            names = shown.get(row[0], {})
            result[-1]["display_name"] = names.get(row[1], {}).get("name", row[1])
            result[-1]["system_display_name"] = names.get(row[11], {}).get("name", row[11])
        return {"bodies": result, "total": total}

    def _named_system(self, key):
        """Canonical names key and model payload for catalog systems and star aliases."""
        key = "Sol System" if key == "Sol" else key
        catalog = _catalog()
        if key in catalog:
            return key, deepcopy(catalog[key])
        try:
            record = star_by_code(key)
        except ReplacedStar as error:
            record = error.replacement
        return record.code, self.system(record.code)

    def _current_payload(self, code):
        """The system stored under names key `code` as it generates now; None once `code` names no system
        (its star was replaced, or the code is unknown), so its given names stay orphans."""
        if (real := real_star_by_key(code)) is not None and real.code == code:
            return asdict(generate_real_system(real, legacy=True))
        try:
            key, system = self._named_system(code)
        except (LookupError, ValueError):
            return None
        return system if key == code else None

    def names(self, key):
        key, system = self._named_system(key)
        with self._atlas() as atlas:
            return naming.state(atlas.given_names(key), system, key)

    def set_name(self, key, payload):
        key, system = self._named_system(key)
        body = payload.get("body")
        if not isinstance(body, str):
            raise ValueError("body must be the body's generated name")
        flags = {}
        for flag, default in (("set_children", True), ("overwrite_children", False), ("override_user", False)):
            flags[flag] = payload.get(flag, default)
            if not isinstance(flags[flag], bool):
                raise ValueError(f"{flag} must be true or false")
        with self._db_lock, self._atlas() as atlas:
            return naming.name_body(atlas, key, system, body, payload.get("name"),
                                    source=payload.get("source", "user"), **flags)

    def star_names(self):
        """Given and proper names of each system's primary star, by system key, for system pickers."""
        with self._atlas() as atlas:
            names = {code: name for code, name in atlas.db.execute(
                "SELECT code, COALESCE(name, code) FROM systems WHERE model IS NOT NULL") if name != code}
            names.update(atlas.db.execute("SELECT system_code, name FROM names WHERE body = ?",
                                          (naming.PRIMARY_STAR_KEY,)))
        return {"names": names}

    def systems(self):
        with self._atlas() as atlas:
            return {"systems": atlas.systems()}

    @staticmethod
    def _notable(bodies):
        """Concrete browser labels for physical features, never claims of life."""
        labels = []
        def add(label):
            if label not in labels:
                labels.append(label)
        for body in bodies:
            if PRESETS["habitable"].match(body):
                add(BADGE_LABELS["habitable"])
            if body.origin == "captured" and body.retrograde:
                add("captured retrograde moon")
            if body.retrograde:
                add("retrograde orbit")
            if body.origin == "captured":
                add("captured body")
            if body.ring_optical_depth >= 0.1:
                add("opaque rings")
            if body.melt_fraction > 0.05:
                add("molten surface")
            if body.atmosphere == "O2":
                add("abiotic oxygen")
        return labels

    @classmethod
    def _is_interesting(cls, bodies):
        return bool(cls._notable(bodies))

    @classmethod
    def _reasons(cls, bodies, preset):
        if preset == "interesting":
            return cls._notable(bodies)
        return [BADGE_LABELS[preset]] if any(PRESETS[preset].match(b) for b in bodies) else []

    @staticmethod
    def _row(record, bodies, distance):
        star = record.star()
        return {
            "code": record.code, "name": record.display_name,
            "x": record.x_pc, "y": record.y_pc, "z": record.z_pc,
            "distance_pc": distance, "class": star.spectral_class, "teff": round(star.temperature_k),
            "age": record.age_gyr, "mass": record.mass_solar, "feh": record.metallicity_dex,
            "explored": True, "bodies": [asdict(b) for b in bodies[:3]],
        }

    def discoveries(self, preset, center, radius):
        if preset not in PRESETS:
            raise KeyError(preset)
        rows = []
        with self._atlas() as atlas:
            for item in atlas.cached_records(center, radius):
                bodies = atlas.summary(item["code"]) or []
                matched = ([b for b in bodies if self._is_interesting([b])] if preset == "interesting"
                           else [b for b in bodies if PRESETS[preset].match(b)])
                if matched:
                    row = dict(item)
                    row["notable"] = self._reasons(matched, preset)
                    row["reasons"] = row["notable"]
                    row["category"] = preset
                    row["explored"] = True
                    row["bodies"] = [asdict(b) for b in matched]
                    rows.append(row)
        rows.sort(key=lambda r: (r["distance_pc"], r["code"]))
        return {"preset": preset, "matches": rows}

    def _discover_result(self, preset, radius, center, after, job_id):
        started = time.monotonic()
        cursor = after
        with self._atlas() as atlas:
            generated = 0
            sectors = iter(nearby_sectors(center, radius, MILKY_WAY))
            next_sector = next(sectors, None)
            heap = []
            while heap or next_sector is not None:
                if time.monotonic() - started >= 8.0:
                    with self._jobs_lock:
                        self._jobs[job_id]["cursor"] = cursor
                    return
                while next_sector is not None and (not heap or heap[0][0] >= next_sector[0]):
                    if time.monotonic() - started >= 8.0:
                        with self._jobs_lock:
                            self._jobs[job_id]["cursor"] = cursor
                        return
                    for _, record in next_sector[1]:
                        if PRESETS[preset].star_ok(record):
                            heapq.heappush(heap, (record.distance_pc(center), record.code, record))
                    next_sector = next(sectors, None)
                if not heap:
                    continue
                distance, _, record = heapq.heappop(heap)
                if after and (distance, record.code) <= (after["distance_pc"], after["code"]):
                    continue
                with self._jobs_lock:
                    job = self._jobs.get(job_id)
                    if job is None or job["status"] == "cancelled":
                        return
                if generated >= 16 or time.monotonic() - started >= 8.0:
                    with self._jobs_lock:
                        self._jobs[job_id]["cursor"] = cursor
                    return
                was_cached = atlas.summary(record.code) is not None
                if not was_cached:
                    if self.pool:
                        prepared = self.pool.submit(_build, record).result()
                        atlas.insert(prepared)
                        bodies = prepared.bodies
                    else:
                        system = generate_system_for(record)
                        bodies = summarize(system)
                        atlas.store_model(record, system, bodies)
                    atlas.db.commit()
                    generated += 1
                else:
                    bodies = atlas.summary(record.code) or []
                cursor = {"distance_pc": distance, "code": record.code}
                with self._jobs_lock:
                    self._jobs[job_id]["cursor"] = dict(cursor)
                matched = ([b for b in bodies if self._is_interesting([b])] if preset == "interesting"
                           else [b for b in bodies if PRESETS[preset].match(b)])
                if matched:
                    row = self._row(record, matched, distance)
                    row["notable"] = self._reasons(matched, preset)
                    row["reasons"] = row["notable"]
                    row["category"] = preset
                    with self._jobs_lock:
                        self._jobs[job_id]["matches"].append(deepcopy(row))
            with self._jobs_lock:
                if job_id in self._jobs and self._jobs[job_id]["status"] != "cancelled":
                    self._jobs[job_id]["cursor"] = cursor
                    self._jobs[job_id]["exhausted"] = True

    def submit_discover(self, preset, radius, center, after=None):
        with self._jobs_lock:
            if sum(j["status"] in ("queued", "running") for j in self._jobs.values()) >= 8:
                raise RuntimeError("discovery queue is full")
            self._next_job += 1
            job_id = str(self._next_job)
            self._jobs[job_id] = {"status": "queued", "matches": [], "cursor": after,
                                  "exhausted": False}
            while len(self._jobs) > 64:
                completed = next((key for key, value in self._jobs.items()
                                  if value["status"] not in ("queued", "running")), None)
                if completed is None:
                    break
                del self._jobs[completed]
        def run():
            with self._jobs_lock:
                if self._jobs[job_id]["status"] == "cancelled":
                    return
                self._jobs[job_id]["status"] = "running"
            try:
                self._discover_result(preset, radius, center, after, job_id)
            except Exception as error:
                with self._jobs_lock:
                    if self._jobs[job_id]["status"] != "cancelled":
                        self._jobs[job_id].update(status="failed", error=str(error))
            else:
                with self._jobs_lock:
                    if self._jobs[job_id]["status"] != "cancelled":
                        self._jobs[job_id]["status"] = "completed"
        self.jobs.submit(run)
        return job_id

    def cancel_job(self, job_id):
        with self._jobs_lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None
            if job["status"] in ("queued", "running"):
                job["status"] = "cancelled"
            return deepcopy(job)


    def job(self, job_id):
        with self._jobs_lock:
            return deepcopy(self._jobs[job_id]) if job_id in self._jobs else None

    def focus(self, center):
        density = stellar_density(math.hypot(*center[:2]) / 1000, center[2])
        radius = min(MAX_STAR_RADIUS_PC, 20 / max(1, density) ** (1 / 3))
        candidates = []
        for _, stars in nearby_sectors(center, radius, MILKY_WAY):
            candidates.extend((math.dist(center, (r.x_pc, r.y_pc, r.z_pc)), r) for _, r in stars)
        records = [r for _, r in sorted(candidates, key=lambda x: x[0])[:6]]
        with self._jobs_lock:
            self._focus_generation += 1
            generation = self._focus_generation
            self._focus_pending = (generation, records)
            if self._focus_running:
                return len(records)
            self._focus_running = True
        def warm_loop():
            try:
                while True:
                    with self._jobs_lock:
                        pending = self._focus_pending
                        self._focus_pending = None
                        if pending is None:
                            self._focus_running = False
                            return
                    generation, records = pending
                    for record in records:
                        with self._jobs_lock:
                            if generation != self._focus_generation:
                                break
                        with self._db_lock, self._atlas() as atlas:
                            if atlas.model(record.code) is None:
                                atlas.store_model(record, generate_system_for(record))
                                atlas.db.commit()
            except Exception:
                with self._jobs_lock:
                    self._focus_running = False
                raise
        self.focus_jobs.submit(warm_loop)
        return len(records)


def handler_for(server: GalaxyServer) -> type[SimpleHTTPRequestHandler]:
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(PROTOTYPES), **kwargs)

        def end_headers(self) -> None:
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def _point(self, values):
            sun = sun_position_pc(MILKY_WAY)
            def number(key, default, low, high):
                value = float(values.get(key, default))
                if not math.isfinite(value) or not low <= value <= high:
                    raise ValueError(f"{key} must be between {low} and {high}")
                return value
            return tuple(number(k, sun[i], -30000, 30000) for i, k in enumerate("xyz"))

        def do_GET(self) -> None:
            url = urlparse(self.path)
            if not url.path.startswith("/api/"):
                return super().do_GET()
            server.touch()
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                if url.path == "/api/galaxy":
                    body = server.galaxy()
                elif url.path == "/api/stars":
                    body = server.stars(self._point(q), float(q.get("r", 20)))
                elif url.path == "/api/discoveries":
                    body = server.discoveries(q.get("preset", "interesting"), self._point(q), float(q.get("r", 30)))
                elif url.path.startswith("/api/system/"):
                    body = server.system(unquote(url.path[len("/api/system/"):]), q.get("body"))
                elif url.path.startswith("/api/names/"):
                    body = server.names(unquote(url.path[len("/api/names/"):]))
                elif url.path == "/api/systems":
                    body = server.systems()
                elif url.path == "/api/star-names":
                    body = server.star_names()
                elif url.path == "/api/bodies":
                    gravity = q.get("gravity_g")
                    if gravity is None and "tolerance" in q:
                        raise ValueError("tolerance requires gravity_g")
                    body = server.bodies(gravity, q.get("tolerance", 0.15), q.get("atmosphere"), q.get("water"))
                elif url.path.startswith("/api/jobs/"):
                    body = server.job(unquote(url.path[len("/api/jobs/"):]))
                    if body is None:
                        return self._json({"error": "job not found"}, 404)
                elif url.path == "/api/find":
                    return self._json({"error": "search requires POST /api/discover"}, 405)
                else:
                    return self._json({"error": "unknown endpoint"}, 404)
            except (KeyError, ValueError, SystemExit) as error:
                return self._json({"error": str(error)}, 400)
            except Exception as error:
                return self._json({"error": str(error)}, 500)
            self._json(body)

        def do_DELETE(self) -> None:
            url = urlparse(self.path)
            server.touch()
            if not url.path.startswith("/api/jobs/"):
                return self._json({"error": "unknown endpoint"}, 404)
            body = server.cancel_job(unquote(url.path[len("/api/jobs/"):]))
            if body is None:
                return self._json({"error": "job not found"}, 404)
            self._json(body)

        def do_POST(self) -> None:
            url = urlparse(self.path)
            server.touch()
            if url.path not in ("/api/discover", "/api/focus") and not url.path.startswith("/api/names/"):
                return self._json({"error": "unknown endpoint"}, 404)
            try:
                length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(length) or b"{}")
                if not isinstance(payload, dict):
                    raise ValueError("JSON body must be an object")
                preset = payload.get("preset")
                if url.path == "/api/discover":
                    if preset not in PRESETS:
                        raise ValueError(f"unknown preset; one of {sorted(PRESETS)}")
                    radius = float(payload.get("r", 30))
                    if not 0.1 <= radius <= 100:
                        raise ValueError("r is out of range")
                    center = self._point(payload)
                    after = payload.get("after")
                    if after is not None and (
                        not isinstance(after, dict) or "distance_pc" not in after or "code" not in after
                        or not isinstance(after["code"], str)
                        or not isinstance(after["distance_pc"], (int, float))
                        or not math.isfinite(after["distance_pc"]) or after["distance_pc"] < 0
                    ):
                        raise ValueError("after must contain a finite nonnegative distance_pc and code")
                    body = {"id": server.submit_discover(preset, radius, center, after)}
                elif url.path.startswith("/api/names/"):
                    body = server.set_name(unquote(url.path[len("/api/names/"):]), payload)
                else:
                    body = {"queued": server.focus(self._point(payload))}
            except (KeyError, ValueError, TypeError, json.JSONDecodeError) as error:
                return self._json({"error": str(error)}, 400)
            except RuntimeError as error:
                return self._json({"error": str(error)}, 503)
            except Exception as error:
                return self._json({"error": str(error)}, 500)
            self._json(body, 202 if url.path == "/api/discover" else 200)

        def _json(self, body: dict, status: int = 200) -> None:
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, fmt: str, *args) -> None:  # quiet except errors
            if len(args) > 1 and str(args[1]).startswith(("4", "5")):
                super().log_message(fmt, *args)

    return Handler


class _ExclusiveServer(ThreadingHTTPServer):
    """On Windows, SO_REUSEADDR lets a second server bind a busy port and steal or share its traffic."""

    allow_reuse_address = os.name != "nt"


def _stop_with_supervisor(httpd: ThreadingHTTPServer, port: int) -> None:
    """A supervised server shuts down when its supervisor closes the control connection, or dies."""
    try:
        with socket.create_connection(("127.0.0.1", port)) as control:
            while control.recv(1):
                pass
    except OSError:
        pass
    httpd.shutdown()


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    parser = argparse.ArgumentParser(prog="galactic.serve")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--workers", type=int, default=min(4, max(1, (os.cpu_count() or 2) - 1)))
    parser.add_argument("--atlas", type=Path, default=None)
    parser.add_argument("--no-refresh", action="store_true",
                        help="serve directly: no generator watcher and no background rebuild")
    parser.add_argument("--serve-child", type=int, metavar="PORT", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if not args.no_refresh and args.serve_child is None:
        supervise.run(argv)
        return
    server = GalaxyServer(args.workers, args.atlas, args.no_refresh)
    httpd = _ExclusiveServer(("127.0.0.1", args.port), handler_for(server))
    if args.serve_child is not None:
        threading.Thread(target=_stop_with_supervisor, args=(httpd, args.serve_child), daemon=True).start()
    print(f"galactic: http://127.0.0.1:{args.port}/galaxy-view.html  (atlas {args.atlas or default_path()})", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
        server.stop()
        if server.pool:
            server.pool.shutdown(cancel_futures=True)
        server.jobs.shutdown(wait=False, cancel_futures=True)
        server.focus_jobs.shutdown(wait=False, cancel_futures=True)


if __name__ == "__main__":
    main()
