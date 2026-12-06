"""Names for systems and bodies, layered over the permanent generated names.

A body's generated name (``GX 824+0+0-0 c I``, or ``Earth`` for catalog bodies) is its identity: seeds,
atlas keys and URLs use it, and it never changes. On top of it sit *given* names, stored in the atlas
``names`` table by system and generated name, with a source:

* ``user``: typed by a person ("Name this body");
* ``procedural``: written by a naming engine.

Everything else is *derived* at read time, so it follows renames automatically: when a star is named
Angeline, its planets read Angeline I, II, … in orbital order (belts read Angeline Belt) and their moons
Angeline IV I, …; naming the fourth planet Phlogiston turns its moons into Phlogiston I, …. Derivation only
replaces a designation built from the parent's generated name, so catalog names (Earth, the Moon) stay.
A given name is never touched by renaming an ancestor, unless that rename deliberately resets its
descendants, and a procedural write never replaces a user's name unless told to overwrite.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

Source = Literal["user", "procedural"]
Reset = Literal["none", "procedural", "all"]
SOURCES = ("user", "procedural")
RESETS = ("none", "procedural", "all")
MAX_LENGTH = 64


@dataclass(frozen=True, slots=True)
class Entry:
    """One nameable body: its generated name, kind ('star', 'planet', 'belt', 'moon') and parent."""

    name: str
    kind: str
    parent: str | None


def entries(system: dict) -> list[Entry]:
    """Every nameable body of an asdict StarSystem payload, star first, in orbital order."""
    star = system["star"]["name"]
    out = [Entry(star, "star", None)]
    for planet in system.get("planets", []):
        out.append(Entry(planet["name"], "belt" if planet["type_code"] == "AB" else "planet", star))
        out.extend(Entry(moon["name"], "moon", planet["name"]) for moon in planet.get("moons", []))
    return out


def descendants(system: dict, body: str) -> list[str]:
    """Generated names of everything orbiting `body`, directly or through a planet."""
    children: dict[str, list[str]] = {}
    for entry in entries(system):
        if entry.parent is not None:
            children.setdefault(entry.parent, []).append(entry.name)
    out, stack = [], list(children.get(body, ()))
    while stack:
        name = stack.pop(0)
        out.append(name)
        stack.extend(children.get(name, ()))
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


def resolve(system: dict, given: dict[str, tuple[str, str]]) -> dict[str, dict[str, str]]:
    """Display name and source ('user', 'procedural', 'derived' or 'default') for every body.

    `given` maps generated names to (name, source) rows from the atlas.
    """
    out: dict[str, dict[str, str]] = {}

    def put(entry: Entry, derived: str | None) -> None:
        if entry.name in given:
            name, source = given[entry.name]
            out[entry.name] = {"name": name, "source": source}
        elif derived is not None:
            out[entry.name] = {"name": derived, "source": "derived"}
        else:
            out[entry.name] = {"name": entry.name, "source": "default"}

    listed = entries(system)
    belts = sum(e.kind == "belt" for e in listed)
    planet_number = belt_number = 0
    for entry in listed:
        derived = None
        if entry.kind == "star":
            put(entry, None)
            continue
        parent = out[entry.parent]
        renamed = parent["source"] != "default"
        designation = entry.name.startswith(entry.parent + " ")  # generated from the parent's name
        if entry.kind == "planet":
            planet_number += 1
            if renamed and designation:
                derived = f"{parent['name']} {roman(planet_number)}"
        elif entry.kind == "belt":
            belt_number += 1
            if renamed and designation:
                derived = f"{parent['name']} Belt" + (f" {belt_number}" if belts > 1 else "")
        elif renamed and designation:
            derived = f"{parent['name']} {entry.name[len(entry.parent) + 1:]}"
        put(entry, derived)
    return out


def state(given: dict[str, tuple[str, str]], system: dict, key: str) -> dict:
    """The names payload for one system: every body's display name, plus given names whose body is
    missing from the current model (kept in the atlas, e.g. after a physics change removed a moon)."""
    present = {e.name for e in entries(system)}
    return {
        "system": key,
        "names": resolve(system, given),
        "orphans": [{"body": body, "name": name, "source": source}
                    for body, (name, source) in sorted(given.items()) if body not in present],
    }


def name_body(atlas, key: str, system: dict, body: str, name: str | None, *, source: Source = "user",
              overwrite: bool = False, reset_descendants: Reset = "none") -> dict:
    """Give `body` a name (None or blank text clears it back to its derived or default name) and return the
    system's names payload with `kept` set when an existing user name won over a procedural write.

    reset_descendants clears given names below the body: 'procedural' clears only engine names,
    'all' also clears user names. A procedural caller needs `overwrite` to replace or reset user names.
    """
    if source not in SOURCES:
        raise ValueError(f"source must be one of {SOURCES}")
    if reset_descendants not in RESETS:
        raise ValueError(f"reset_descendants must be one of {RESETS}")
    if body not in {e.name for e in entries(system)}:
        raise ValueError(f"{body!r} is not a body of {key}")
    cleaned = normalize(name) if isinstance(name, str) and name.strip() else None
    given = atlas.given_names(key)

    def protected(target: str) -> bool:
        return given.get(target, ("", ""))[1] == "user" and source == "procedural" and not overwrite

    kept = protected(body)
    if not kept:
        if cleaned is None:
            atlas.clear_name(key, body)
        else:
            atlas.put_name(key, body, cleaned, source)
    if reset_descendants != "none":
        for target in descendants(system, body):
            if target in given and not protected(target) and (
                    reset_descendants == "all" or given[target][1] == "procedural"):
                atlas.clear_name(key, target)
    atlas.db.commit()
    return {**state(atlas.given_names(key), system, key), "kept": kept}
