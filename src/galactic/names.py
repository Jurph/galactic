"""Names for systems and bodies, layered over the permanent generated names.

Every body has a generated name (``GX 824+0+0-0 c I``, or ``Earth`` for catalog bodies) and a stable key:
its `Body.id` (``p3``, ``p3/m0``, ``known/Proxima Cen b``), or ``star/<component>`` for a star. *Given*
names are stored in the atlas ``names`` table by system and key, so relettering a generated planet or
merging star systems never moves them; the HTTP API speaks generated names and translates here. Each
given name has a source:

* ``user``: given by a person ("Name this body");
* ``procedural``: written by a naming engine.

An unnamed body shows its generated name. Naming a body can also name everything below it (on by
default): name a star Huabian and its planets become Huabian I, II, … in orbital order (belts: Huabian
Belt), their moons Huabian IV a, b, …. Those names are stored like any other, with the namer's source, so
they stay when the star is renamed later without propagating, and can each be renamed. Propagation
skips children that already have a name unless told to overwrite them, and only replaces designations
built from the parent's generated name, so catalog names (Earth, the Moon) stay. A procedural write never
replaces a user's name unless `override_user` is set. A given name whose body no longer exists stays in
the table as an orphan, listed with its system.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

from .model import BELT_TYPES

Source = Literal["user", "procedural"]
SOURCES = ("user", "procedural")
MAX_LENGTH = 64
PRIMARY_STAR_KEY = "star/A"  # the primary is always component A; its given name titles the system


@dataclass(frozen=True, slots=True)
class Entry:
    """One nameable body: its stable key, generated name, kind ('star', 'planet', 'belt', 'moon') and
    parent key."""

    key: str
    name: str
    kind: str
    parent: str | None


def entries(system: dict) -> list[Entry]:
    """Every nameable body of an asdict StarSystem payload, stars first, then bodies in orbital order. A
    planet's parent is its host star; a planet circling a pair has no single star to be named after."""
    stars = {star["component"]: star["name"] for star in system["stars"]}
    out = [Entry(f"star/{component}", name, "star", None) for component, name in stars.items()]
    for planet in system.get("planets", []):
        parent = f"star/{planet['host']}" if planet["host"] in stars else None
        kind = "belt" if planet["type_code"] in BELT_TYPES else "planet"
        out.append(Entry(planet["id"], planet["name"], kind, parent))
        out.extend(Entry(moon["id"], moon["name"], "moon", planet["id"]) for moon in planet.get("moons", []))
    return out


def normalize(name: str) -> str:
    """Trim and collapse whitespace; reject empty, over-long or control-character names."""
    if not isinstance(name, str):
        raise ValueError("name must be text")
    cleaned = re.sub(r"\s+", " ", name).strip()
    if not cleaned:
        raise ValueError("name is empty")
    if len(cleaned) > MAX_LENGTH:
        raise ValueError(f"name is longer than {MAX_LENGTH} characters")
    if any(unicodedata.category(c) in ("Cc", "Cf", "Cs") for c in cleaned):
        raise ValueError("name contains control characters")
    return cleaned


def roman(n: int) -> str:
    numerals = ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"),
                (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))
    out = ""
    for value, numeral in numerals:
        while n >= value:
            out += numeral
            n -= value
    return out


def letters(n: int) -> str:
    """1 → 'a', 26 → 'z', 27 → 'aa'."""
    out = ""
    while n > 0:
        n, rest = divmod(n - 1, 26)
        out = chr(ord("a") + rest) + out
    return out


def child_names(system: dict, parent: str, parent_name: str) -> list[tuple[str, str]]:
    """(key, propagated name) for the direct children of the body keyed `parent` that carry a designation
    built from its generated name: planets numbered in orbital order skipping belts (Huabian III), belts
    'Belt' (numbered when there are several), moons lettered inward-out (Huabian III d)."""
    all_entries = entries(system)
    children = [e for e in all_entries if e.parent == parent]
    parent_generated = next(e.name for e in all_entries if e.key == parent)
    belts = sum(e.kind == "belt" for e in children)
    out, planet_number, belt_number, moon_number = [], 0, 0, 0
    for child in children:
        if child.kind == "planet":
            planet_number += 1
            name = f"{parent_name} {roman(planet_number)}"
        elif child.kind == "belt":
            belt_number += 1
            name = f"{parent_name} Belt" + (f" {belt_number}" if belts > 1 else "")
        else:
            moon_number += 1
            name = f"{parent_name} {letters(moon_number)}"
        if child.name.startswith(parent_generated + " "):
            out.append((child.key, name))
    return out


def resolve(system: dict, given: dict[str, tuple[str, str]]) -> dict[str, dict[str, str]]:
    """Display name and source ('user', 'procedural' or 'default') for every body, by generated name.

    `given` maps keys to (name, source) rows from the atlas.
    """
    return {e.name: ({"name": given[e.key][0], "source": given[e.key][1]} if e.key in given
                     else {"name": e.name, "source": "default"}) for e in entries(system)}


def state(given: dict[str, tuple[str, str]], system: dict, key: str) -> dict:
    """The names payload for one system: every body's display name, plus given names whose body is
    missing from the current model (kept in the atlas, e.g. after a physics change removed a moon)."""
    present = {e.key for e in entries(system)}
    return {
        "system": key,
        "names": resolve(system, given),
        "orphans": [{"body": body, "name": name, "source": source}
                    for body, (name, source) in sorted(given.items()) if body not in present],
    }


def name_body(atlas, key: str, system: dict, body: str, name: str | None, *, source: Source = "user",
              set_children: bool = True, overwrite_children: bool = False, override_user: bool = False) -> dict:
    """Give the body whose generated name is `body` a name (None or blank text clears it back to its
    generated name) and return the system's names payload with `kept` set when an existing user name won
    over a procedural write.

    set_children names everything below the body after it (Huabian → Huabian III → Huabian III d), stored
    with the same source; children that already have a name keep it unless overwrite_children. Their
    own children are named after whatever name they end up with. Clearing a name leaves children alone.
    A procedural caller needs override_user to replace any user name, on the body or below it.
    """
    if source not in SOURCES:
        raise ValueError(f"source must be one of {SOURCES}")
    by_name = {e.name: e for e in entries(system)}
    if body not in by_name:
        raise ValueError(f"{body!r} is not a body of {key}")
    body_key = by_name[body].key
    cleaned = normalize(name) if isinstance(name, str) and name.strip() else None
    given = atlas.given_names(key)

    def protected(target: str) -> bool:
        return given.get(target, ("", ""))[1] == "user" and source == "procedural" and not override_user

    def write(target: str, value: str) -> None:
        atlas.put_name(key, target, value, source)
        given[target] = (value, source)

    kept = protected(body_key)
    if not kept:
        if cleaned is None:
            atlas.clear_name(key, body_key)
            given.pop(body_key, None)
        else:
            write(body_key, cleaned)
    if cleaned is not None and set_children:
        def propagate(parent: str) -> None:
            parent_value = given.get(parent, (next(e.name for e in entries(system) if e.key == parent), ""))[0]
            for child, propagated in child_names(system, parent, parent_value):
                if (child not in given or overwrite_children) and not protected(child):
                    write(child, propagated)
                propagate(child)
        propagate(body_key)
    atlas.db.commit()
    return {**state(atlas.given_names(key), system, key), "kept": kept}


def legacy_codes(atlas) -> list[str]:
    """Systems whose names may still be keyed by generated name (stored before body keys existed)."""
    if atlas.db.execute("SELECT 1 FROM meta WHERE key = 'names_keyed_by' AND value = 'key'").fetchone():
        return []
    return [code for (code,) in atlas.db.execute("SELECT DISTINCT system_code FROM names ORDER BY system_code")]


def migrate_names(atlas, payloads: dict[str, dict | None]) -> None:
    """Re-key names stored by generated name to body keys, once. `payloads` holds each `legacy_codes`
    system as it generates now (None when it no longer can, e.g. its star was replaced). A row already
    holding a key stays; a row whose body is gone stays as an orphan."""
    for code, system in payloads.items():
        keys = {e.name: e.key for e in entries(system)} if system is not None else {}
        current = set(keys.values())
        for (body,) in atlas.db.execute("SELECT body FROM names WHERE system_code = ?", (code,)).fetchall():
            if body not in current and body in keys:
                atlas.db.execute("UPDATE names SET body = ? WHERE system_code = ? AND body = ?",
                                 (keys[body], code, body))
    atlas.db.execute("INSERT OR REPLACE INTO meta VALUES ('names_keyed_by', 'key')")
    atlas.db.commit()


def component_key(component: str, key: str) -> str:
    if key == PRIMARY_STAR_KEY:
        return f"star/{component}"
    return key if component == "A" else f"{component}/{key}"


def move_names(atlas, from_code: str, to_code: str, mapping: dict[str, str]) -> None:
    """Move the given names of `from_code` to `to_code`, re-keyed by `mapping` (old key -> new key; keys
    it lacks keep theirs). A name whose new key is already named in `to_code` stays an orphan of
    `to_code` under ``<from_code>:<old key>``, so no name is lost."""
    rows = atlas.db.execute("SELECT body, name, source, updated_at FROM names WHERE system_code = ?",
                            (from_code,)).fetchall()
    taken = set(atlas.given_names(to_code))
    for body, name, source, updated_at in rows:
        target = mapping.get(body, body)
        if target in taken:
            target = f"{from_code}:{body}"
        taken.add(target)
        atlas.db.execute("DELETE FROM names WHERE system_code = ? AND body = ?", (from_code, body))
        atlas.db.execute("INSERT INTO names VALUES (?, ?, ?, ?, ?)", (to_code, target, name, source, updated_at))
    atlas.db.commit()
