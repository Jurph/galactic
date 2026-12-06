"""Given names persist over derived ones; derived names follow every rename."""

import pytest

from galactic.atlas import Atlas
from galactic.names import name_body, normalize, resolve, state

STAR = "GX 1+2+3-4"


def _system(star=STAR, planets=None):
    """A star with a belt and four planets; the fourth has two moons."""
    planets = planets or [
        {"name": f"{star} b", "type_code": "TE", "moons": []},
        {"name": f"{star} c", "type_code": "AB", "moons": []},
        {"name": f"{star} d", "type_code": "SE", "moons": []},
        {"name": f"{star} e", "type_code": "GG", "moons": []},
        {"name": f"{star} f", "type_code": "IG", "moons": [
            {"name": f"{star} f I", "type_code": "O"}, {"name": f"{star} f II", "type_code": "I"}]},
    ]
    return {"name": star, "star": {"name": star}, "planets": planets}


@pytest.fixture
def atlas(tmp_path):
    with Atlas(tmp_path / "names.sqlite") as a:
        yield a


def shown(payload):
    return {body: entry["name"] for body, entry in payload["names"].items()}


def test_star_name_numbers_planets_in_orbit_order_skipping_belts(atlas):
    names = shown(name_body(atlas, STAR, _system(), STAR, "Angeline"))
    assert names[f"{STAR} b"] == "Angeline I"
    assert names[f"{STAR} c"] == "Angeline Belt"
    assert names[f"{STAR} f"] == "Angeline IV"
    assert names[f"{STAR} f II"] == "Angeline IV II"


def test_given_moon_name_survives_parent_and_star_renames(atlas):
    system = _system()
    name_body(atlas, STAR, system, f"{STAR} f I", "Herbertus")
    name_body(atlas, STAR, system, STAR, "Angeline")
    payload = name_body(atlas, STAR, system, f"{STAR} f", "Phlogiston")
    names = shown(payload)
    assert names[f"{STAR} f I"] == "Herbertus"
    assert names[f"{STAR} f II"] == "Phlogiston II"  # derived names follow the planet's new name
    names = shown(name_body(atlas, STAR, system, STAR, "Clementine"))
    assert (names[f"{STAR} f"], names[f"{STAR} f I"], names[f"{STAR} b"]) == ("Phlogiston", "Herbertus", "Clementine I")


def test_renaming_with_reset_clears_names_below_only(atlas):
    system = _system()
    name_body(atlas, STAR, system, f"{STAR} f I", "Herbertus")
    name_body(atlas, STAR, system, f"{STAR} f", "Phlogiston")
    name_body(atlas, STAR, system, f"{STAR} b", "Tellus")
    names = shown(name_body(atlas, STAR, system, f"{STAR} f", "Phlogiston", reset_descendants="all"))
    assert names[f"{STAR} f I"] == "Phlogiston I"
    assert names[f"{STAR} b"] == "Tellus"  # a sibling, not below the renamed planet


def test_procedural_names_never_replace_user_names_unless_told(atlas):
    system = _system()
    name_body(atlas, STAR, system, f"{STAR} f I", "Herbertus")
    name_body(atlas, STAR, system, f"{STAR} b", "Engine-b", source="procedural")
    kept = name_body(atlas, STAR, system, f"{STAR} f I", "Engine-f-I", source="procedural")
    assert kept["kept"] and shown(kept)[f"{STAR} f I"] == "Herbertus"
    reset = shown(name_body(atlas, STAR, system, STAR, "Angeline", source="procedural", reset_descendants="all"))
    assert reset[f"{STAR} f I"] == "Herbertus" and reset[f"{STAR} b"] == "Angeline I"
    forced = name_body(atlas, STAR, system, f"{STAR} f I", "Engine-f-I", source="procedural", overwrite=True)
    assert not forced["kept"] and forced["names"][f"{STAR} f I"] == {"name": "Engine-f-I", "source": "procedural"}


def test_catalog_names_are_not_derived_over(atlas):
    sol = _system("Sol", [{"name": "Earth", "type_code": "TE", "moons": [{"name": "Moon", "type_code": "R"}]}])
    names = shown(name_body(atlas, "Sol System", sol, "Sol", "Helios"))
    assert (names["Sol"], names["Earth"], names["Moon"]) == ("Helios", "Earth", "Moon")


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
        assert given == {f"{STAR} f II": ("Herbertus", "user")}
        assert resolve(fewer_moons, given)[f"{STAR} f I"]["source"] == "default"
        assert state(given, fewer_moons, STAR)["orphans"] == [
            {"body": f"{STAR} f II", "name": "Herbertus", "source": "user"}]


def test_clearing_restores_the_derived_name(atlas):
    system = _system()
    name_body(atlas, STAR, system, STAR, "Angeline")
    name_body(atlas, STAR, system, f"{STAR} b", "Tellus")
    assert shown(name_body(atlas, STAR, system, f"{STAR} b", "  "))[f"{STAR} b"] == "Angeline I"


@pytest.mark.parametrize("bad", ["", "   ", "x" * 65, "Bad\x07name"])
def test_unusable_names_are_rejected(bad):
    with pytest.raises(ValueError):
        normalize(bad)


def test_whitespace_is_tidied():
    assert normalize("  Angeline \t  Prime ") == "Angeline Prime"


def test_unknown_body_is_rejected(atlas):
    with pytest.raises(ValueError):
        name_body(atlas, STAR, _system(), "GX 9+9+9-9 b", "Nowhere")
