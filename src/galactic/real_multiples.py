"""Resolve CNS5 system membership, measured stellar components and pair orbits."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from functools import lru_cache

from .galaxy import MILKY_WAY, GalaxySpec
from .model import Star
from .procgen import SeededRandom
from .stars import (M_SUN_KG, REAL_STARS_CSV, R_SUN_KM, SUN_TEFF_K, RealStar, _number, _positive,
                    _table_rows, blackbody_rgb, main_sequence_star, real_stars, sun_position_pc)
from .stellar import Node, Pair, PairOrbit, StellarEnvironment

AU_PER_PC = 206264.806


@dataclass(frozen=True, slots=True)
class RealFamily:
    primary: RealStar
    environment: StellarEnvironment
    assignments: dict[str, str]  # former standalone code -> component
    records: tuple[RealStar, ...]


def _split(record: RealStar, rows: dict[str, dict[str, str]]) -> dict[str, Star]:
    """Resolve only aggregates with measured masses for every component."""
    if len(rows) < 2 or not all(_positive(row.get("mass_solar", "")) for row in rows.values()):
        return {record.component or "A": record.star()}
    stars = {}
    for component, row in rows.items():
        mass = float(row["mass_solar"])
        baseline = main_sequence_star(row["name"], mass)
        known_radius = _positive(row.get("radius_solar", ""))
        known_lum = _positive(row.get("luminosity_solar", ""))
        known_temp = _positive(row.get("temperature_k", ""))
        radius = known_radius or baseline.radius_km / R_SUN_KM
        temp = known_temp or (SUN_TEFF_K * (known_lum / radius**2) ** 0.25 if known_lum else baseline.temperature_k)
        lum = known_lum or radius**2 * (temp / SUN_TEFF_K) ** 4
        estimated = tuple(field for field, value in (("radius_solar", known_radius), ("temperature_k", known_temp),
                                                     ("luminosity_solar", known_lum)) if value is None)
        stars[component] = Star(row["name"], row.get("spectral_type", "")[:1] or baseline.spectral_class,
                                temp, mass * M_SUN_KG, radius * R_SUN_KM, lum, blackbody_rgb(temp),
                                source="catalog", estimated=estimated, provenance=(("mass_solar", row["source_doi"]),))
    return stars


def _separation(a: RealStar, b: RealStar, sun: tuple[float, float, float]) -> float:
    """Projected separation; catalogue parallax errors can swamp binary distances along the line of sight."""
    u = (a.x_pc - sun[0], a.y_pc - sun[1], a.z_pc - sun[2])
    v = (b.x_pc - sun[0], b.y_pc - sun[1], b.z_pc - sun[2])
    da, db = math.hypot(*u), math.hypot(*v)
    angle = math.dist(tuple(c / da for c in u), tuple(c / db for c in v))
    return angle * (da + db) * 0.5 * AU_PER_PC


def _ordered_orbit(left: Node, right: Node, row: dict[str, str], distance_pc: float,
                   rng: SeededRandom, proxy: float = 0.0) -> PairOrbit | None:
    period = _positive(row.get("period_yr", ""))
    axis = _positive(row.get("semi_major_axis_au", ""))
    angular = _positive(row.get("semi_major_axis_arcsec", ""))
    eccentricity = _number(row.get("eccentricity", ""))
    inclination = _number(row.get("inclination_deg", ""))
    if axis is None and angular is not None:
        axis = angular * distance_pc
    if axis is None and period is not None:
        axis = (period**2 * (left.mass_kg + right.mass_kg) / M_SUN_KG) ** (1 / 3)
    if axis is None:
        if proxy <= 0:
            return None
        clearance = max((5 * part.orbit.semi_major_axis_au * (1 + part.orbit.eccentricity)
                         for part in (left, right) if isinstance(part, Pair)), default=0.0)
        axis = max(proxy, clearance)
    return PairOrbit(axis, eccentricity or 0.0, inclination or 0.0, rng.uniform(0, 360),
                     period * 365.25 if period is not None else None,
                     row.get("source_doi") or "projected CNS5 separation")


def _family(records: list[RealStar], components: dict[str, dict[str, dict[str, str]]],
            orbits: list[dict[str, str]], sun: tuple[float, float, float]) -> RealFamily | None:
    # Match on the original row code. Keep blends whose published component values are incomplete.
    original_labels = {record.component for record in records}
    leaves: dict[str, tuple[RealStar, Star]] = {}
    hosted: dict[str, str] = {}
    for record in records:
        rows = components.get(record.code, {})
        if any(key != record.component and key in original_labels for key in rows):
            rows = {}
        stars = _split(record, rows)
        if len(stars) > 1 and record.known_planets:
            # The host must be identified before a blended row can be split.
            names = {planet.name.rpartition(" ")[0].casefold() for planet in record.known_planets}
            candidates = [key for key, star in stars.items() if names == {star.name.casefold()}]
            if not candidates:
                stars = _split(record, {})
            else:
                hosted[record.code] = candidates[0]
        if leaves.keys() & stars.keys():
            return None
        leaves.update((label, (record, star)) for label, star in stars.items())
    if len(leaves) < 2:
        return None
    ranked = sorted(leaves, key=lambda label: (-leaves[label][1].mass_kg, label))
    labels = {label: chr(ord("A") + i) for i, label in enumerate(ranked)}
    primary = leaves[ranked[0]][0]
    if primary.system == "GJ 194":  # extra Gaia rows are not cross-matched to the Aa/Ab orbit
        measured = [label for label in ranked if leaves[label][0].iau_name == "Capella"]
        if measured:
            primary = leaves[measured[0]][0]
            ranked = measured
            labels = {label: chr(ord("A") + i) for i, label in enumerate(ranked)}
    nodes: dict[frozenset[str], Node] = {}
    keys = {label: frozenset((label,)) for label in ranked}
    for label in ranked:
        # A still-unresolved blend can have a different catalogue label from its measured outer orbit.
        row_labels = tuple(components.get(leaves[label][0].code, {}))
        if len(label) > 1 and len(row_labels) > 1 and all(
            len(key) == 2 and key[0] == row_labels[0][0] for key in row_labels
        ):
            keys.setdefault(row_labels[0][0], keys[label])
    for label in ranked:
        nodes[keys[label]] = replace(leaves[label][1], component=labels[label])
    assignments = {record.code: labels[hosted.get(record.code, label)] for label in reversed(ranked)
                   for record in (leaves[label][0],)}
    if len(nodes) < 2:
        return None
    rng = SeededRandom(primary.seed, f"{primary.code}/catalog-orbits")
    distance = primary.distance_pc(sun)
    for row in orbits:
        left_labels, right_labels = keys.get(row["primary"]), keys.get(row["secondary"])
        if left_labels not in nodes or right_labels not in nodes or left_labels == right_labels:
            continue
        left, right = nodes[left_labels], nodes[right_labels]
        orbit = _ordered_orbit(left, right, row, distance, rng)
        if orbit is None:
            continue
        pair_labels = left_labels | right_labels
        nodes[pair_labels] = Pair(nodes.pop(left_labels), nodes.pop(right_labels), orbit)
        keys[row["primary"] + row["secondary"]] = pair_labels
        # Spectroscopic subcomponents Aa/Ab form A at the next level up.
        if len(row["primary"]) == 2 and row["primary"][0] == row["secondary"][0]:
            keys[row["primary"][0]] = pair_labels
    while len(nodes) > 1:
        left_labels, right_labels = min(
            ((left, right) for i, left in enumerate(nodes) for right in tuple(nodes)[i + 1:]),
            key=lambda pair: min(_separation(leaves[a][0], leaves[b][0], sun)
                                 for a in pair[0] for b in pair[1]),
        )
        separation = min(_separation(leaves[a][0], leaves[b][0], sun) for a in left_labels for b in right_labels)
        orbit = _ordered_orbit(nodes[left_labels], nodes[right_labels], {}, distance, rng, separation)
        if orbit is None:
            return None
        nodes[left_labels | right_labels] = Pair(nodes.pop(left_labels), nodes.pop(right_labels), orbit)
    return RealFamily(primary, StellarEnvironment(next(iter(nodes.values()))), assignments,
                      tuple(record for record in records if record.code in assignments))


@lru_cache(maxsize=4)
def real_families(spec: GalaxySpec = MILKY_WAY) -> dict[str, RealFamily]:
    groups: dict[str, list[RealStar]] = {}
    for record in real_stars(spec):
        if record.system:
            groups.setdefault(record.system, []).append(record)
    components: dict[str, dict[str, dict[str, str]]] = {}
    for row in _table_rows(REAL_STARS_CSV.with_name("real-star-components.csv")):
        values = components.setdefault(row["row_code"], {}).setdefault(row["star"], {})
        if _positive(row.get("mass_solar", "")) or not values:
            values.update({key: value for key, value in row.items() if value})
    orbits: dict[str, list[dict[str, str]]] = {}
    for row in _table_rows(REAL_STARS_CSV.with_name("real-star-orbits.csv")):
        orbits.setdefault(row["system"], []).append(row)
    result = {}
    sun = sun_position_pc(spec)
    for system, members in groups.items():
        if len(members) > 1 or any(record.code in components for record in members):
            family = _family(members, components, orbits.get(system, []), sun)
            if family is not None:
                result.update((code, family) for code in family.assignments)
    return result
