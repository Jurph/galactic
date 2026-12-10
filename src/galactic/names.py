"""Names for systems and bodies, layered over the permanent generated names.

A body's generated name (``GX 824+0+0-0 c I``, or ``Earth`` for catalog bodies) is its identity: seeds,
atlas keys and URLs use it, and it never changes. On top of it sit *given* names, stored in the atlas
``names`` table by system and generated name, with a source:

* ``user``: given by a person ("Name this body");
* ``procedural``: written by a naming engine.

An unnamed body shows its generated name. Naming a body can also name everything below it (on by
default): name a star Huabian and its planets become Huabian I, II, … in orbital order (belts: Huabian
Belt), their moons Huabian IV a, b, …. Those names are stored like any other, with the namer's source, so
they stay when the star is renamed later without propagating, and can each be renamed. Propagation
skips children that already have a name unless told to overwrite them, and only replaces designations
built from the parent's generated name, so catalog names (Earth, the Moon) stay. A procedural write never
replaces a user's name unless `override_user` is set.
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


@dataclass(frozen=True, slots=True)
class Entry:
    """One nameable body: its generated name, kind ('star', 'planet', 'belt', 'moon') and parent."""

    name: str
    kind: str
    parent: str | None


def entries(system: dict) -> list[Entry]:
    """Every nameable body of an asdict StarSystem payload, stars first, then bodies in orbital order."""
    stars = [star["name"] for star in system["stars"]]
    out = [Entry(star, "star", None) for star in stars]
    for planet in system.get("planets", []):
        out.append(Entry(planet["name"], "belt" if planet["type_code"] in BELT_TYPES else "planet", stars[0]))
        out.extend(Entry(moon["name"], "moon", planet["name"]) for moon in planet.get("moons", []))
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
    """(generated name, propagated name) for the direct children of `parent` that carry a designation
    built from its generated name: planets numbered in orbital order skipping belts (Huabian III),
    belts 'Belt' (numbered when there are several), moons lettered inward-out (Huabian III d)."""
    children = [e for e in entries(system) if e.parent == parent]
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
        if child.name.startswith(parent + " "):
            out.append((child.name, name))
    return out


def resolve(system: dict, given: dict[str, tuple[str, str]]) -> dict[str, dict[str, str]]:
    """Display name and source ('user', 'procedural' or 'default') for every body.

    `given` maps generated names to (name, source) rows from the atlas.
    """
    return {e.name: ({"name": given[e.name][0], "source": given[e.name][1]} if e.name in given
                     else {"name": e.name, "source": "default"}) for e in entries(system)}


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
              set_children: bool = True, overwrite_children: bool = False, override_user: bool = False) -> dict:
    """Give `body` a name (None or blank text clears it back to its generated name) and return the
    system's names payload with `kept` set when an existing user name won over a procedural write.

    set_children names everything below the body after it (Huabian → Huabian III → Huabian III d), stored
    with the same source; children that already have a name keep it unless overwrite_children. Their
    own children are named after whatever name they end up with. Clearing a name leaves children alone.
    A procedural caller needs override_user to replace any user name, on the body or below it.
    """
    if source not in SOURCES:
        raise ValueError(f"source must be one of {SOURCES}")
    if body not in {e.name for e in entries(system)}:
        raise ValueError(f"{body!r} is not a body of {key}")
    cleaned = normalize(name) if isinstance(name, str) and name.strip() else None
    given = atlas.given_names(key)

    def protected(target: str) -> bool:
        return given.get(target, ("", ""))[1] == "user" and source == "procedural" and not override_user

    def write(target: str, value: str) -> None:
        atlas.put_name(key, target, value, source)
        given[target] = (value, source)

    kept = protected(body)
    if not kept:
        if cleaned is None:
            atlas.clear_name(key, body)
            given.pop(body, None)
        else:
            write(body, cleaned)
    if cleaned is not None and set_children:
        def propagate(parent: str) -> None:
            for child, propagated in child_names(system, parent, given.get(parent, (parent, ""))[0]):
                if (child not in given or overwrite_children) and not protected(child):
                    write(child, propagated)
                propagate(child)
        propagate(body)
    atlas.db.commit()
    return {**state(atlas.given_names(key), system, key), "kept": kept}
