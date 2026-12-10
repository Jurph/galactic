"""Propagated names are stored names: they outlive later renames and can each be renamed."""

import pytest

from galactic.atlas import Atlas
from galactic.names import entries, legacy_codes, letters, migrate_names, move_names, name_body, normalize, state

STAR = "GX 1+2+3-4"


def _system(star=STAR, planets=None):
    """A star with a belt and four planets; the fourth has two moons. Bodies get the identifiers
    generation gives them (p0…, p4/m0…), so a generated name can change while its key stays."""
    planets = planets or [
        {"name": f"{star} b", "type_code": "TE", "moons": []},
        {"name": f"{star} c", "type_code": "AB", "moons": []},
        {"name": f"{star} d", "type_code": "SE", "moons": []},
        {"name": f"{star} e", "type_code": "GG", "moons": []},
        {"name": f"{star} f", "type_code": "IG", "moons": [
            {"name": f"{star} f I", "type_code": "O"}, {"name": f"{star} f II", "type_code": "I"}]},
    ]
    for index, planet in enumerate(planets):
        planet.setdefault("id", f"p{index}")
        planet.setdefault("host", "A")
        for moon_index, moon in enumerate(planet["moons"]):
            moon.setdefault("id", f"{planet['id']}/m{moon_index}")
    return {"name": star, "stars": [{"name": star, "component": "A"}], "planets": planets}


@pytest.fixture
def atlas(tmp_path):
    with Atlas(tmp_path / "names.sqlite") as a:
        yield a


def shown(payload):
    return {body: entry["name"] for body, entry in payload["names"].items()}


def test_naming_a_star_names_its_planets_and_moons(atlas):
    payload = name_body(atlas, STAR, _system(), STAR, "Huabian")
    names = shown(payload)
    assert (names[f"{STAR} b"], names[f"{STAR} c"], names[f"{STAR} f"], names[f"{STAR} f II"]) == (
        "Huabian I", "Huabian Belt", "Huabian IV", "Huabian IV b")
    assert payload["names"][f"{STAR} f II"]["source"] == "user"  # stored, like a typed name


def test_renaming_the_star_without_propagating_keeps_child_names(atlas):
    system = _system()
    name_body(atlas, STAR, system, STAR, "Huabian")
    names = shown(name_body(atlas, STAR, system, STAR, "Huabian's Star", set_children=False))
    assert (names[STAR], names[f"{STAR} b"], names[f"{STAR} f I"]) == ("Huabian's Star", "Huabian I", "Huabian IV a")
    names = shown(name_body(atlas, STAR, system, f"{STAR} f", "Phlogiston", set_children=False))
    assert (names[f"{STAR} f"], names[f"{STAR} f I"]) == ("Phlogiston", "Huabian IV a")


def test_propagation_fills_only_unnamed_children_unless_overwriting(atlas):
    system = _system()
    name_body(atlas, STAR, system, f"{STAR} f I", "Herbertus")
    names = shown(name_body(atlas, STAR, system, STAR, "Angeline"))
    assert (names[f"{STAR} f I"], names[f"{STAR} f II"]) == ("Herbertus", "Angeline IV b")
    names = shown(name_body(atlas, STAR, system, f"{STAR} f", "Phlogiston"))
    assert (names[f"{STAR} f I"], names[f"{STAR} f II"]) == ("Herbertus", "Angeline IV b")
    names = shown(name_body(atlas, STAR, system, f"{STAR} f", "Phlogiston", overwrite_children=True))
    assert (names[f"{STAR} f I"], names[f"{STAR} f II"]) == ("Phlogiston a", "Phlogiston b")
    assert names[f"{STAR} b"] == "Angeline I"  # a sibling, not below the renamed planet


def test_grandchildren_follow_a_child_that_kept_its_name(atlas):
    system = _system()
    name_body(atlas, STAR, system, f"{STAR} f", "Phlogiston", set_children=False)
    names = shown(name_body(atlas, STAR, system, STAR, "Angeline"))
    assert (names[f"{STAR} f"], names[f"{STAR} f I"]) == ("Phlogiston", "Phlogiston a")


def test_without_propagation_children_keep_their_designations(atlas):
    names = shown(name_body(atlas, STAR, _system(), STAR, "Huabian's Star", set_children=False))
    assert names[f"{STAR} b"] == f"{STAR} b"


def test_procedural_names_never_replace_user_names_unless_told(atlas):
    system = _system()
    name_body(atlas, STAR, system, f"{STAR} f I", "Herbertus")
    kept = name_body(atlas, STAR, system, f"{STAR} f I", "Engine-f-I", source="procedural")
    assert kept["kept"] and shown(kept)[f"{STAR} f I"] == "Herbertus"
    names = shown(name_body(atlas, STAR, system, STAR, "Angeline", source="procedural", overwrite_children=True))
    assert names[f"{STAR} f I"] == "Herbertus" and names[f"{STAR} f II"] == "Angeline IV b"
    forced = name_body(atlas, STAR, system, f"{STAR} f I", "Engine-f-I", source="procedural", override_user=True)
    assert not forced["kept"] and forced["names"][f"{STAR} f I"] == {"name": "Engine-f-I", "source": "procedural"}


def test_catalog_names_are_not_propagated_over(atlas):
    sol = _system("Sol", [{"name": "Earth", "id": "Earth", "type_code": "TE",
                           "moons": [{"name": "Moon", "id": "Moon", "type_code": "R"}]}])
    names = shown(name_body(atlas, "Sol System", sol, "Sol", "Helios"))
    assert (names["Sol"], names["Earth"], names["Moon"]) == ("Helios", "Earth", "Moon")


def test_clearing_a_name_leaves_children_named(atlas):
    system = _system()
    name_body(atlas, STAR, system, STAR, "Huabian")
    names = shown(name_body(atlas, STAR, system, STAR, "  "))
    assert (names[STAR], names[f"{STAR} b"]) == (STAR, "Huabian I")


def test_moon_letters_run_past_z():
    assert [letters(n) for n in (1, 4, 26, 27, 52)] == ["a", "d", "z", "aa", "az"]


def test_names_survive_regeneration_and_report_missing_bodies(tmp_path):
    path = tmp_path / "names.sqlite"
    with Atlas(path) as atlas:
        name_body(atlas, STAR, _system(), f"{STAR} f II", "Herbertus")
        atlas.db.execute("DELETE FROM systems")  # a rebuild rewrites system rows, never names
        atlas.db.commit()
    with Atlas(path) as atlas:
        fewer_moons = _system()
        fewer_moons["planets"][-1]["moons"].pop()
        given = atlas.given_names(STAR)
        assert given == {"p4/m1": ("Herbertus", "user")}
        assert state(given, fewer_moons, STAR)["orphans"] == [{"body": "p4/m1", "name": "Herbertus", "source": "user"}]


@pytest.mark.parametrize("bad", ["", "   ", "x" * 65, "Bad\x07name"])
def test_unusable_names_are_rejected(bad):
    with pytest.raises(ValueError):
        normalize(bad)


def test_whitespace_is_tidied():
    assert normalize("  Angeline \t  Prime ") == "Angeline Prime"


def test_unknown_body_is_rejected(atlas):
    with pytest.raises(ValueError):
        name_body(atlas, STAR, _system(), "GX 9+9+9-9 b", "Nowhere")


def _legacy(atlas, rows):
    """An atlas as it was before body keys: names stored by generated name, no migration marker."""
    atlas.db.execute("DELETE FROM meta WHERE key = 'names_keyed_by'")
    for body, name in rows:
        atlas.put_name(STAR, body, name, "user")
    atlas.db.commit()


def test_legacy_names_move_to_body_keys_and_survive_relettering(atlas):
    _legacy(atlas, [(STAR, "Huabian"), (f"{STAR} f II", "Herbertus"), (f"{STAR} q", "Gone")])
    assert legacy_codes(atlas) == [STAR]
    migrate_names(atlas, {STAR: _system()})
    assert atlas.given_names(STAR) == {"star/A": ("Huabian", "user"), "p4/m1": ("Herbertus", "user"),
                                       f"{STAR} q": ("Gone", "user")}
    relettered = _system()
    relettered["planets"][4]["name"], relettered["planets"][4]["moons"][1]["name"] = f"{STAR} z", f"{STAR} z II"
    payload = state(atlas.given_names(STAR), relettered, STAR)
    assert payload["names"][f"{STAR} z II"]["name"] == "Herbertus"
    assert payload["orphans"] == [{"body": f"{STAR} q", "name": "Gone", "source": "user"}]  # kept, listed


def test_the_migration_runs_once_and_spares_unresolvable_systems(atlas):
    _legacy(atlas, [(f"{STAR} b", "Mira")])
    migrate_names(atlas, {STAR: None})  # e.g. the star was replaced: rows stay where they are
    assert legacy_codes(atlas) == [] and atlas.given_names(STAR) == {f"{STAR} b": ("Mira", "user")}


def test_a_fresh_atlas_needs_no_migration(atlas):
    name_body(atlas, STAR, _system(), f"{STAR} b", "Mira")
    assert legacy_codes(atlas) == []


def test_a_planet_circling_a_pair_has_no_star_parent():
    system = _system()
    system["stars"].append({"name": f"{STAR} B", "component": "B"})
    system["planets"][0]["host"] = "AB"
    parents = {e.key: e.parent for e in entries(system)}
    assert parents["p0"] is None and parents["p1"] == "star/A" and parents["star/B"] is None


def test_move_names_rekeys_and_keeps_colliding_names_as_orphans(atlas):
    companion = "GX 1+2+3-5"
    atlas.put_name(companion, "star/A", "Pup", "user")
    atlas.put_name(companion, "p0", "Ember", "user")
    atlas.put_name(STAR, "star/B", "Already named", "user")
    move_names(atlas, companion, STAR, {"star/A": "star/B", "p0": "B/p0"})
    assert atlas.given_names(companion) == {}
    assert atlas.given_names(STAR) == {"star/B": ("Already named", "user"), "B/p0": ("Ember", "user"),
                                       f"{companion}:star/A": ("Pup", "user")}
